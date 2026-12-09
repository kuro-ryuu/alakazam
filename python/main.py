from arduino.app_utils import App, Bridge
from arduino.app_bricks.motion_detection import MotionDetection

# The AI brick that recognises movements
motion_detection = MotionDetection(confidence=0.7)


# 1) The sketch sends us accelerometer samples (in g)...
def record_sensor_movement(x: float, y: float, z: float):
    # ...the model wants m/s^2, so convert and feed it
    motion_detection.accumulate_samples((x * 9.81, y * 9.81, z * 9.81))


Bridge.provide("record_sensor_movement", record_sensor_movement)


# 2) When a movement is recognised, tell the sketch which one
def on_updown(classification: dict):
    print("Movement detected: updown")
    Bridge.notify("movement", "updown")


def on_wave(classification: dict):
    print("Movement detected: wave")
    Bridge.notify("movement", "wave")


def on_snake(classification: dict):
    print("Movement detected: snake")
    Bridge.notify("movement", "snake")


motion_detection.on_movement_detection("updown", on_updown)
motion_detection.on_movement_detection("wave", on_wave)
motion_detection.on_movement_detection("snake", on_snake)

App.run()
