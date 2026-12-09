import math
import unittest

from motion_classifier import MotionClassifier, classify_window


def make_samples(x_function, y_function):
    return [
        (x_function(index), y_function(index), 0.0)
        for index in range(64)
    ]


class MotionClassifierTests(unittest.TestCase):
    def test_circle_uses_two_axis_cyclic_acceleration(self):
        acceleration = make_samples(
            lambda index: 3.0 * math.sin(2 * math.pi * index / 64),
            lambda index: 3.0 * math.cos(2 * math.pi * index / 64),
        )

        self.assertEqual(classify_window(acceleration, [(0, 0, 0)] * 64), "circle")

    def test_complete_circle_emits_once_for_sustained_motion(self):
        classifier = MotionClassifier()
        detections = []
        for index in range(256):
            phase = 2 * math.pi * index / 64
            movement = classifier.update(
                3.0 * math.sin(phase) / 9.81,
                3.0 * math.cos(phase) / 9.81,
                1.0,
                0.0,
                0.0,
                0.0,
            )
            if movement:
                detections.append(movement)

        self.assertEqual(detections, ["circle"])

    def test_circle_can_use_two_axis_gyro_rotation(self):
        gyroscope = make_samples(
            lambda index: 50.0 * math.sin(2 * math.pi * index / 64),
            lambda index: 50.0 * math.cos(2 * math.pi * index / 64),
        )

        self.assertEqual(classify_window([(0, 0, 0)] * 64, gyroscope), "circle")

    def test_partial_arc_is_not_a_circle(self):
        acceleration = make_samples(
            lambda index: 3.0 * math.sin(math.pi * index / 63),
            lambda index: 3.0 * math.cos(math.pi * index / 63),
        )

        self.assertNotEqual(classify_window(acceleration, [(0, 0, 0)] * 64), "circle")

    def test_diagonal_accepts_both_diagonal_slopes(self):
        for slope in (1.0, -1.0):
            with self.subTest(slope=slope):
                acceleration = make_samples(
                    lambda index: 2.5 * math.sin(2 * math.pi * index / 64),
                    lambda index: slope * 2.0 * math.sin(2 * math.pi * index / 64),
                )

                self.assertEqual(
                    classify_window(acceleration, [(0, 0, 0)] * 64),
                    "diagonal",
                )

    def test_diagonal_does_not_trigger_circle_during_repeated_motion(self):
        classifier = MotionClassifier()
        detections = []
        for index in range(256):
            phase = 2 * math.pi * index / 64
            movement = classifier.update(
                2.5 * math.sin(phase) / 9.81,
                -2.0 * math.sin(phase) / 9.81,
                1.0,
                0.0,
                0.0,
                0.0,
            )
            if movement:
                detections.append(movement)

        self.assertNotIn("circle", detections)

    def test_lunge_requires_back_then_forward_on_x_axis(self):
        acceleration = make_samples(
            lambda index: -2.5 * math.cos(2 * math.pi * index / 64),
            lambda index: 0.0,
        )

        self.assertEqual(classify_window(acceleration, [(0, 0, 0)] * 64), "lunge")

    def test_forward_then_back_does_not_count_as_lunge(self):
        acceleration = make_samples(
            lambda index: 2.5 * math.cos(2 * math.pi * index / 64),
            lambda index: 0.0,
        )

        self.assertNotEqual(classify_window(acceleration, [(0, 0, 0)] * 64), "lunge")

    def test_continuous_lunge_does_not_emit_repeated_events(self):
        classifier = MotionClassifier()
        detections = []
        for index in range(256):
            phase = 2 * math.pi * index / 64
            movement = classifier.update(
                -2.5 * math.cos(phase) / 9.81,
                0.0,
                1.0,
                0.0,
                0.0,
                0.0,
            )
            if movement:
                detections.append(movement)

        self.assertEqual(detections, ["lunge"])

    def test_no_motion_returns_no_classification(self):
        stationary = [(0.0, 0.0, 0.0)] * 64

        self.assertIsNone(classify_window(stationary, stationary))


if __name__ == "__main__":
    unittest.main()
