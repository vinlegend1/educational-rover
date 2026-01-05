import os
os.environ['MAVLINK20'] = '1' # Force MAVLink 2.0 before importing pymavlink

import time
from pymavlink import mavutil

# Connect via Telemetry Radio
master = mavutil.mavlink_connection('/dev/ttyUSB0', baud=57600)

print("Waiting for heartbeat...")
master.wait_heartbeat()
print(f"Target System: {master.target_system}, Target Component: {master.target_component}")

def send_fake_gps(lat, lon, alt):
    # Ensure these are absolutely integers
    lat_int = int(lat * 1e7)
    lon_int = int(lon * 1e7)
    print(f"Injecting: Lat={lat_int}, Lon={lon_int}")
    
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

print("Starting GPS Injection... Check your Ground Station map!")

# Target coordinates (e.g., Luneta Park, Manila)
target_lat = 14.5826
target_lon = 120.9787

try:
    while True:
        # Send update at 5Hz (standard for GPS)
        send_fake_gps(target_lat, target_lon, 10.0)
        
        # Simulate very slow movement North for testing
        
        time.sleep(0.2) 
except KeyboardInterrupt:
    print("Stopping.")
