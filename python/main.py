from arduino.app_utils import App, Bridge
from motion_classifier import MotionClassifier

motion_classifier = MotionClassifier()


def record_sensor_movement(
    x: float,
    y: float,
    z: float,
    roll: float,
    pitch: float,
    yaw: float,
):
    movement = motion_classifier.update(x, y, z, roll, pitch, yaw)
    if movement is not None:
        print(f"Movement detected: {movement}")
        Bridge.notify("movement", movement)


Bridge.provide("record_sensor_movement", record_sensor_movement)

App.run()
