from collections import deque
from math import atan2, pi, sqrt
from typing import Deque, List, Optional, Sequence, Tuple


SAMPLE_WINDOW = 64
SAMPLE_HOP = 16
SAMPLE_RATE_HZ = 62.5
REFRACTORY_SAMPLES = int(SAMPLE_RATE_HZ * 0.8)
GRAVITY_FILTER_ALPHA = 0.04
ACCEL_ACTIVITY = 0.8
GYRO_ACTIVITY = 25.0
# Flip this if positive X points backward on the mounted sensor.
X_FORWARD_SIGN = 1
NEUTRAL_WINDOWS_TO_REARM = 3

Vector3 = Tuple[float, float, float]


def _rms(values: Sequence[float]) -> float:
    return sqrt(sum(value * value for value in values) / len(values))


def _correlation(left: Sequence[float], right: Sequence[float]) -> float:
    left_mean = sum(left) / len(left)
    right_mean = sum(right) / len(right)
    covariance = sum(
        (left_value - left_mean) * (right_value - right_mean)
        for left_value, right_value in zip(left, right)
    )
    left_variance = sum((value - left_mean) ** 2 for value in left)
    right_variance = sum((value - right_mean) ** 2 for value in right)
    denominator = sqrt(left_variance * right_variance)
    return covariance / denominator if denominator else 0.0


def _looks_circular(
    horizontal: Sequence[float],
    vertical: Sequence[float],
    activity_threshold: float,
) -> bool:
    horizontal_mean = sum(horizontal) / len(horizontal)
    vertical_mean = sum(vertical) / len(vertical)
    horizontal = [value - horizontal_mean for value in horizontal]
    vertical = [value - vertical_mean for value in vertical]
    horizontal_rms = _rms(horizontal)
    vertical_rms = _rms(vertical)
    smaller = min(horizontal_rms, vertical_rms)
    larger = max(horizontal_rms, vertical_rms)
    if smaller < activity_threshold or smaller / larger < 0.5:
        return False

    angles = [
        atan2(y, x)
        for x, y in zip(horizontal, vertical)
        if sqrt(x * x + y * y) >= activity_threshold * 0.25
    ]
    if len(angles) < 8:
        return False

    total_turn = 0.0
    total_travel = 0.0
    for previous, current in zip(angles, angles[1:]):
        turn = (current - previous + pi) % (2 * pi) - pi
        total_turn += turn
        total_travel += abs(turn)

    return (
        abs(_correlation(horizontal, vertical)) < 0.45
        and abs(total_turn) >= 0.85 * 2 * pi
        and total_travel > 0
        and abs(total_turn) / total_travel >= 0.8
    )


def classify_window(
    acceleration: Sequence[Vector3],
    gyroscope: Sequence[Vector3],
) -> Optional[str]:
    """Classify one window of gravity-removed acceleration and gyro rates."""
    x = [sample[0] for sample in acceleration]
    y = [sample[1] for sample in acceleration]
    x_rms = _rms(x)
    y_rms = _rms(y)

    if _looks_circular(x, y, ACCEL_ACTIVITY):
        return "circle"
    if _looks_circular(
        [sample[0] for sample in gyroscope],
        [sample[1] for sample in gyroscope],
        GYRO_ACTIVITY,
    ):
        return "circle"

    smaller = min(x_rms, y_rms)
    larger = max(x_rms, y_rms)
    if (
        smaller >= ACCEL_ACTIVITY
        and smaller / larger >= 0.3
        and abs(_correlation(x, y)) >= 0.55
    ):
        return "diagonal"

    if x_rms >= ACCEL_ACTIVITY and y_rms < min(1.0, x_rms * 0.7):
        backward_peak = min(enumerate(x), key=lambda point: point[1])
        forward_peak = max(enumerate(x), key=lambda point: point[1])
        if X_FORWARD_SIGN < 0:
            backward_peak, forward_peak = forward_peak, backward_peak
        if (
            backward_peak[1] <= -1.2
            and forward_peak[1] >= 1.2
            and backward_peak[0] < forward_peak[0]
        ):
            return "lunge"
    return None


class MotionClassifier:
    def __init__(self) -> None:
        self._gravity: Optional[List[float]] = None
        self._acceleration: Deque[Vector3] = deque(maxlen=SAMPLE_WINDOW)
        self._gyroscope: Deque[Vector3] = deque(maxlen=SAMPLE_WINDOW)
        self._samples_seen = 0
        self._last_detection = -REFRACTORY_SAMPLES
        self._last_classification: Optional[str] = None
        self._neutral_windows = 0

    def update(
        self,
        x: float,
        y: float,
        z: float,
        roll: float,
        pitch: float,
        yaw: float,
    ) -> Optional[str]:
        acceleration = [x * 9.81, y * 9.81, z * 9.81]
        if self._gravity is None:
            self._gravity = acceleration
            return None

        linear_acceleration = []
        for axis, value in enumerate(acceleration):
            self._gravity[axis] += GRAVITY_FILTER_ALPHA * (
                value - self._gravity[axis]
            )
            linear_acceleration.append(value - self._gravity[axis])

        self._acceleration.append(tuple(linear_acceleration))
        self._gyroscope.append((roll, pitch, yaw))
        self._samples_seen += 1

        if len(self._acceleration) < SAMPLE_WINDOW or self._samples_seen % SAMPLE_HOP != 0:
            return None

        movement = classify_window(self._acceleration, self._gyroscope)
        if movement is None:
            self._neutral_windows += 1
            if self._neutral_windows >= NEUTRAL_WINDOWS_TO_REARM:
                self._last_classification = None
            return None
        self._neutral_windows = 0
        if (
            movement == self._last_classification
            or self._samples_seen - self._last_detection < REFRACTORY_SAMPLES
        ):
            return None

        self._last_detection = self._samples_seen
        self._last_classification = movement
        return movement
