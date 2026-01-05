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

def heartbeat_and_move(duration, forward_speed=0, steering=0):
    """
    This function is the 'Engine'. 
    It sends GPS pulses AND movement commands simultaneously.
    """
    start_time = time.time()
    
    while time.time() - start_time < duration:
        # 1. ALWAYS pulse the GPS (The Life Support)
        send_fake_gps(target_lat, target_lon, 10)
        print(forward_speed)
        
        # 2. Command the wheels based on the inputs
        master.mav.manual_control_send(
            master.target_system,
            1000, 
            0,      
            0, # Neutral Z
            0, 0
        )
        
        time.sleep(0.1) # 10Hz frequency

def move_rover_smooth(duration, target_speed=0, steering=0):
    # 1. CONSTANT SPEED PHASE
    start_time = time.time()
    while time.time() - start_time < duration:
        send_fake_gps(target_lat, target_lon, 10)
        master.mav.manual_control_send(master.target_system, target_speed, steering, 500, 0, 0)
        time.sleep(0.1)

    # 2. RAMP DOWN PHASE (The "Soft Stop")
    print("Ramping down speed...")
    steps = 10  # Number of steps to reach zero
    ramp_duration = 0.5  # Total time to slow down (0.5 seconds)
    
    for i in range(steps, -1, -1): # Counts down from 10 to 0
        # Calculate current step speed
        # If target was 400, it goes: 360, 320, 280... 0
        current_speed = int((i / steps) * target_speed)
        current_steering = int((i / steps) * steering)
        
        send_fake_gps(target_lat, target_lon, 10)
        master.mav.manual_control_send(
            master.target_system, 
            current_speed, 
            0, 
            500, current_steering, 0
        )
        time.sleep(ramp_duration / steps)

# TURN RIGHT
print("Arming Rover...")
arm_rover()
print("Turning Right...")
move_rover_smooth(duration=1.5, steering=200)
