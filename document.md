# Alakazam Project Documentation

## Overview

Alakazam is a workshop-style interactive project that combines motion recognition, an Arduino LED matrix, and visual and speech experiments.

The repository contains four main parts:

- **Movement recognition app**: samples accelerometer and gyroscope data from a Modulino Movement sensor and identifies `lunge`, `circle`, and `diagonal` gestures.
- **LED matrix display**: shows a gesture-specific 8-by-13 design after movement recognition.
- **Night mage scene**: a standalone, pixel-art browser scene rendered with HTML Canvas.
- **Speech recognition test**: a small Vosk microphone demo that transcribes English speech.

## Repository Layout

| Path | Purpose |
| --- | --- |
| `python/main.py` | Motion detection Python service; receives sensor samples through the Arduino bridge. |
| `sketch/sketch.ino` | Arduino sketch; reads accelerometer and gyroscope samples and controls the LED matrix. |
| `sketch/sketch.yaml` | Arduino sketch profile and library dependencies. |
| `duel-test.html` | Browser duel; drawn portals appear at the circle’s center, and arrows cast the ice spear. |
| `app.yaml` | Metadata for the Arduino app. |
| `index.html` | Standalone browser-based night mage scene. |
| `test_vosk.py` | Microphone speech-recognition test using Vosk. |
| `vosk-model-small-en-us-0.15/` | Bundled offline English Vosk speech model. |
| `requirements.txt` | Python packages used by the speech test. |

## Movement Recognition

The movement application uses a small custom Python classifier instead of the pretrained Motion Detection brick.

### Data flow

1. `ModulinoMovement.update()` reads accelerometer and gyroscope data.
2. The sketch sends acceleration on X/Y/Z and rotation rates around X/Y/Z to Python with `Bridge.notify()`.
3. `MotionClassifier` removes the slowly changing gravity component, then checks a rolling one-second window for each custom gesture.
4. When a gesture is recognized, Python sends `lunge`, `circle`, or `diagonal` back to the sketch.
5. The sketch draws the corresponding design on the LED matrix for three seconds.

The custom recognizer uses simple motion signatures:

- **Lunge**: acceleration mainly along X, with a backward peak followed by a forward peak. The classifier assumes positive X is forward; change `X_FORWARD_SIGN` if the sensor is mounted oppositely.
- **Circle**: a complete, coherent turn across X and Y, or across the corresponding gyro axes. Partial arcs are not circles.
- **Diagonal**: acceleration on both X and Y with a shared direction pattern. Positive and negative diagonals map to the same gesture.

The feature thresholds and one-second window are starting values, not a trained model. Sensor placement, movement speed, and strength affect detection; tune the constants in `python/motion_classifier.py` against real samples.

### LED matrix designs

The diagonal design uses a `104`-element array in `sketch/sketch.ino`, representing an 8-row by 13-column matrix. Pixel values range from `0` (off) to `7` (full brightness). Lunge and circle are drawn as sequences of animation frames.

The matrices to customize are:

- `diagonal_design`

When a gesture is detected, `movement_detected()` selects the matching display. Lunge animates two portals and a spear flying through them toward the enemy; circle animates an incoming attack entering one portal and exiting a second above the enemy, redirecting it back; diagonal displays a healing cross. These animations do not block sensor updates. The display is cleared after `SHOW_TIME`, currently 3000 milliseconds. In the duel page, vertical strokes cast fireballs, diagonal strokes heal up to 25 health for 20 mana, and snake-like strokes cast lightning. Diagonal movement also heals. A drawn circle opens its portal at the center of the stroke; a rightward stroke or arrow casts the ice spear directly without opening portals, and a hit slows the enemy's attacks for two seconds.

## Arduino Setup

### Requirements

- Arduino board supported by the Arduino Zephyr platform
- Modulino Movement sensor
- Arduino LED matrix
- Arduino app development environment
- Required sketch libraries listed in `sketch/sketch.yaml`

### Run the sketch

1. Open the repository in the Arduino development environment.
2. Select the Arduino board and an appropriate serial port.
3. Install the libraries from `sketch/sketch.yaml`.
4. Upload `sketch/sketch.ino`.
5. Run the Python app with `python/main.py` through the Arduino app runtime.

The sketch sends samples every 16 milliseconds, targeting a 62.5 Hz update rate.

### Python app setup

The movement application uses these Python imports:

- `arduino.app_utils`
- `motion_classifier` (project-local custom gesture classifier)

These packages are provided by the Arduino app runtime and are not declared in `requirements.txt`, which is intended for the separate Vosk speech demo.

## Night Mage Browser Scene

`index.html` is a responsive, self-contained browser scene. It draws a mage beneath a moon using Canvas 2D pixel-style shapes and redraws the scene through `requestAnimationFrame()`.

No build step or third-party package is required.

### Run locally

From the project directory:

```powershell
python -m http.server 8000
```

Then open `http://localhost:8000/`.

The page uses a 320-by-180 virtual canvas. CSS scales it to fit the viewport while preserving a 16:9 aspect ratio.

## Speech Recognition Test

`test_vosk.py` opens the default microphone and performs offline speech recognition with Vosk.

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

The dependencies are:

- `vosk`
- `pyaudio`

The Vosk model is loaded from:

```text
vosk-model-small-en-us-0.15
```

### Run the speech test

```powershell
python test_vosk.py
```

Speak into the default microphone. Final recognized phrases are printed in the terminal.

Microphone access and `PyAudio` installation may require operating-system-specific permissions or audio setup.

## Development Notes

- Accelerometer readings arrive in g and are converted to m/s^2 for motion features; gyroscope readings are angular rates in degrees per second.
- The accelerometer's Z axis is acceleration (and includes gravity); rotation around Z is the gyroscope's yaw reading.
- The LED matrix designs are placeholders and can be replaced with custom 8-by-13 patterns.
- The browser scene is independent from the Arduino movement app.
- The speech test is a separate experiment and does not currently connect to the Arduino bridge or browser page.

## Troubleshooting

- **No movement detected:** verify that the sensor is connected and that `ModulinoMovement.update()` receives changes.
- **No LED image:** confirm that the gesture name matches `lunge`, `circle`, or `diagonal` exactly.
- **Python import errors:** run the movement app in the Arduino app runtime; run the speech test with a normal Python environment.
- **No microphone input:** select the correct default input device and grant microphone permissions.
- **Model not found:** keep `vosk-model-small-en-us-0.15` at the repository root.