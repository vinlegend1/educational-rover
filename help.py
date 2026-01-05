from pymavlink import mavutil

# To see documentation for the connection method
# Connect via Telemetry Radio
master = mavutil.mavlink_connection('/dev/ttyUSB0', baud=57600)

print("Waiting for heartbeat...")
master.wait_heartbeat()

help(master.mav.manual_control_send)
