# botlib/adb_utils.py
import subprocess
import time
import numpy as np
import cv2

def get_connected_devices():
    result = subprocess.run(["adb", "devices"], capture_output=True, text=True)
    lines = result.stdout.strip().splitlines()
    devices = []
    for line in lines[1:]:
        parts = line.split('\t')
        if len(parts) == 2 and parts[1] == "device":
            devices.append(parts[0])
    return devices

def tap(device_serial: str, x: int, y: int, delay=0.1):
    cmd = f'adb -s {device_serial} shell input tap {x} {y}'
    subprocess.check_output(cmd, shell=True)
    time.sleep(delay)

def swipe(device_serial: str, x1, y1, x2, y2, duration_ms=800, delay=0.1):
    cmd = f'adb -s {device_serial} shell input swipe {x1} {y1} {x2} {y2} {duration_ms}'
    subprocess.check_output(cmd, shell=True)
    time.sleep(delay)

def screenshot(device_serial: str):
    result = subprocess.run(
        ["adb", "-s", device_serial, "exec-out", "screencap", "-p"],
        capture_output=True,
        check=True
    )
    img = cv2.imdecode(np.frombuffer(result.stdout, np.uint8), cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    return img, w, h
