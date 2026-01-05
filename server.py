from flask import Flask, request, jsonify
from flask_cors import CORS
from pymavlink import mavutil
import threading
import time

app = Flask(__name__)
CORS(app)

# Target coordinates (e.g., Luneta Park, Manila)
target_lat = 14.5826
target_lon = 120.9787

# 1. SHARED STATE
master = mavutil.mavlink_connection('/dev/ttyUSB0', baud=57600)
stop_event = threading.Event()  # The "Kill Switch"
current_thread = None

# 1. Arming Command
def arm_rover(timeout=10):
    print("Sending Arm Command...")
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0, 1, 0, 0, 0, 0, 0, 0
    )
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        # Check if heartbeat shows vehicle is now armed
        master.wait_heartbeat()
        if master.motors_armed():
            print("Successfully ARMED!")
            return True
        
        # Keep pulsing GPS during the wait so it doesn't lose fix!
        send_fake_gps(target_lat, target_lon, 10) 
        time.sleep(0.5)
        
    print("ERROR: Arming timed out. Check QGroundControl for Pre-Arm errors.")
    return False

# 2. Disarming Command
def disarm_rover():
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0, 0, 0, 0, 0, 0, 0, 0
    )
    master.motors_disarmed_wait()
    print("DISARMED!")
# 2. UPDATED MOVEMENT FUNCTION
def move_rover_timed(throttle_pwm, steering_pwm, duration):
    """Now checks the stop_event during the loop."""
    print(f"Starting Move: {throttle_pwm} PWM for {duration}s")
    start_time = time.time()
    
    while time.time() - start_time < duration:
        # CHECK: Did the user hit STOP?
        if stop_event.is_set():
            print("!!! STOP EVENT DETECTED - BREAKING LOOP !!!")
            break
            
        master.mav.rc_channels_override_send(
            master.target_system, master.target_component,
            int(steering_pwm), 65535, int(throttle_pwm), 
            65535, 65535, 65535, 65535, 65535
        )
        time.sleep(0.1)
    
    # ALWAYS SEND NEUTRAL AT THE END
    master.mav.rc_channels_override_send(
        master.target_system, master.target_component,
        1500, 65535, 1500, 65535, 65535, 65535, 65535, 65535
    )
    print("Motors Neutral.")


def send_fake_gps(lat, lon, alt):
    # Ensure these are absolutely integers
    lat_int = int(lat * 1e7)
    lon_int = int(lon * 1e7)
    
    master.mav.gps_input_send(
        int(time.time() * 1e6), # time_usec
        0,                      # gps_id
        65528,                  # IGNORE FLAGS: 65528 ignores everything except lat/lon/alt
        0,                      # time_week_ms
        0,                      # time_week
        3,                      # fix_type (3 = 3D Fix)
        lat_int,                # lat (e.g., 145826000)
        lon_int,                # lon (e.g., 1209787000)
        float(alt),             # alt
        1.0, 1.0,               # hdop/vdop
        0.0, 0.0, 0.0,          # velocities
        1.0, 1.0, 1.0,          # accuracies
        10,                     # satellites
        force_mavlink1=False
    )

# --- THREAD 1: THE SYSTEM KEEPALIVE ---
def gps_keepalive():
    """This runs in the background to keep the Pixhawk from failsafing."""
    while True:
        # 1. Send Fake GPS
        send_fake_gps(target_lat, target_lon, 10)
        # 2. Send Heartbeat (Optional but good practice)
        master.mav.heartbeat_send(mavutil.mavlink.MAV_TYPE_GCS, 
                                  mavutil.mavlink.MAV_AUTOPILOT_INVALID, 0, 0, 0)
        time.sleep(0.2) # 5Hz is plenty

# Start the thread before you do anything else
daemon_thread = threading.Thread(target=gps_keepalive, daemon=True)
daemon_thread.start()
# 3. RUN ENDPOINT (Starts the Thread)
@app.route('/run_code', methods=['POST'])
def run_code():
    global current_thread
    data = request.get_json()
    code_string = data.get('code', '')

    # Reset the stop flag for a new run
    stop_event.clear()

    def execution_wrapper():
        exec_globals = {
            'arm_rover': arm_rover,        # <--- ADD THIS
            'disarm_rover': disarm_rover,  # <--- ALSO GOOD TO ADD
            'move_rover_timed': move_rover_timed,
            'master': master,
            'time': time
        }
        try:
            exec(code_string, exec_globals)
        except Exception as e:
            print(f"Exec Error: {e}")

    current_thread = threading.Thread(target=execution_wrapper)
    current_thread.start()
    
    return jsonify({"status": "started"})

# 4. STOP ENDPOINT (The Emergency Button)
@app.route('/stop', methods=['POST'])
def stop_rover():
    print("Emergency Stop Signal Received!")
    stop_event.set() # This triggers the 'break' in the move_rover_timed loop
    
    # Forced backup neutral command just in case
    master.mav.rc_channels_override_send(
        master.target_system, master.target_component,
        1500, 65535, 1500, 65535, 65535, 65535, 65535, 65535
    )
    return jsonify({"status": "stopped"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)
