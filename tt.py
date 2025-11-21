#!/usr/bin/env python3
# human_readable_c4001.py
# Requires: DFRobot_C4001.py present in PYTHONPATH (from DFRobot repo python/raspberrypi)
import time
from DFRobot_C4001 import DFRobot_C4001  # driver from the repo
import sys

def fmt_status(sta):
    # sta is expected to be a struct/dict-like returned by get_status()
    # adapt field names if the driver returns a different structure
    try:
        ws = "Running" if sta.workStatus else "Stopped"
        wm = "Speed/Ranging" if sta.workMode else "Presence"
        init = "Init OK" if sta.initStatus else "Not initialized"
        return f"{ws}, Mode: {wm}, Init: {init}"
    except Exception:
        # fallback to raw
        return repr(sta)

def main():
    try:
        sensor = DFRobot_C4001()   # driver constructor (uses /dev/serial0 by default)
    except Exception as e:
        print("Failed to create sensor object:", e)
        sys.exit(1)

    # open / initialize
    if not sensor.begin():
        print("Sensor begin() failed — check wiring & serial port.")
        sys.exit(1)
    print("C4001 driver started. Press Ctrl+C to quit.\n")

    try:
        while True:
            # high-level status
            try:
                status = sensor.get_status()    # returns sensor status struct
            except Exception as e:
                status = None

            # presence / motion
            try:
                exist = sensor.motion_detection()  # 0 / 1
            except Exception:
                exist = None

            # speed mode values (if supported)
            try:
                target_num = sensor.get_target_number()
                target_speed = sensor.get_target_speed()    # m/s
                target_range = sensor.get_target_range()    # cm or m (driver returns float)
                target_energy = sensor.get_target_energy()
            except Exception:
                target_num = target_speed = target_range = target_energy = None

            # print neatly
            t = time.strftime("%Y-%m-%d %H:%M:%S")
            print("="*60)
            print(f"[{t}] Human presence: ", "YES" if exist else "NO" if exist == 0 else "UNKNOWN")
            if status is not None:
                print("Sensor status:", fmt_status(status))
            if target_num is not None:
                print(f"Targets: {target_num}")
                # if multiple targets, some drivers return the strongest only
                print(f"Distance (range): {target_range} (units per driver)")
                print(f"Speed: {target_speed} m/s")
                print(f"Energy (signal quality): {target_energy}")
            print("="*60)
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nExiting.")
    finally:
        # if driver has a setSensor/stop method, stop collection
        try:
            sensor.set_sensor_mode(sensor.eExitMode)  # optional cleanup; ignore errors
        except Exception:
            pass

if __name__ == "__main__":
    main()
