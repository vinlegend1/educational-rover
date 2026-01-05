import threading
import time

from pymavlink import mavutil

# Target coordinates (e.g., Luneta Park, Manila)
target_lat = 14.5826
target_lon = 120.9787

# Connect via Telemetry Radio
master = mavutil.mavlink_connection('/dev/ttyUSB0', baud=57600)

print("Waiting for heartbeat...")
master.wait_heartbeat()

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

def move_rover_timed(throttle_pwm, steering_pwm, duration_seconds):
    """
    Sends RC override commands for a specific duration and then resets to neutral.
    
    throttle_pwm: 1100 (full reverse) to 1900 (full forward). 1500 is neutral.
    steering_pwm: 1100 (full left) to 1900 (full right). 1500 is neutral.
    duration_seconds: How long to move (e.g., 2.5)
    """
    
    start_time = time.time()
    
    print(f"Moving: Throttle={throttle_pwm}, Steering={steering_pwm} for {duration_seconds}s")
    
    # Loop to keep sending the command so it doesn't time out
    while time.time() - start_time < duration_seconds:
        master.mav.rc_channels_override_send(
            master.target_system,
            master.target_component,
            steering_pwm,   # Ch1: Steering
            65535,          # Ch2: Ignore
            throttle_pwm,   # Ch3: Throttle
            65535, 65535, 65535, 65535, 65535 # Ch4-8: Ignore
        )
        # Send at 10Hz (every 0.1s). High enough to prevent timeout, low enough for CPU.
        time.sleep(0.1)
    
    # RESET TO NEUTRAL
    print("Duration complete. Resetting to neutral.")
    master.mav.rc_channels_override_send(
        master.target_system,
        master.target_component,
        1500, 65535, 2000, 65535, 65535, 65535, 65535, 65535
    )

move_rover_timed(1933, 1600, 5)
