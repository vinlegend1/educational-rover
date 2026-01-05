import os
# Force MAVLink 2.0 for better fake GPS support
os.environ['MAVLINK20'] = '1'

from pymavlink import mavutil

# 1. Establish the connection
# Replace '/dev/ttyUSB0' with your port
# Telemetry radios almost always use 57600
connection = mavutil.mavlink_connection('/dev/ttyUSB0', baud=57600)

print("Searching for Telemetry Link...")

# 2. Wait for heartbeat
# This might take a few seconds as the radios sync (Green light should be solid)
connection.wait_heartbeat()

print(f"Connected! System ID: {connection.target_system}, Component ID: {connection.target_component}")
