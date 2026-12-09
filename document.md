# Alakazam Project Documentation

## Overview

Alakazam is a workshop-style interactive project that combines motion recognition, an Arduino LED matrix, and visual and speech experiments.

The repository contains four main parts:

- **Movement recognition app**: samples data from a Modulino Movement sensor and identifies `updown`, `wave`, and `snake` gestures.
- **LED matrix display**: shows a gesture-specific 8-by-13 design after movement recognition.
- **Night mage scene**: a standalone, pixel-art browser scene rendered with HTML Canvas.
- **Speech recognition test**: a small Vosk microphone demo that transcribes English speech.

## Repository Layout

| Path | Purpose |
| --- | --- |
| `python/main.py` | Motion detection Python service; receives sensor samples through the Arduino bridge. |
| `sketch/sketch.ino` | Arduino sketch; reads accelerometer samples and controls the LED matrix. |
| `sketch/sketch.yaml` | Arduino sketch profile and library dependencies. |
| `app.yaml` | Metadata for the Arduino app and motion-detection brick. |
| `index.html` | Standalone browser-based night mage scene. |
| `test_vosk.py` | Microphone speech-recognition test using Vosk. |
| `vosk-model-small-en-us-0.15/` | Bundled offline English Vosk speech model. |
| `requirements.txt` | Python packages used by the speech test. |

## Movement Recognition

The movement application uses the Arduino app framework and the Motion Detection brick.

### Data flow

1. `ModulinoMovement.update()` detects new accelerometer data.
2. The sketch sends X, Y, and Z values to Python with `Bridge.notify()`.
3. `record_sensor_movement()` converts values from g to m/s^2.
4. The Python service accumulates samples in the Motion Detection brick.
5. When a gesture is recognized, Python sends `updown`, `wave`, or `snake` back to the sketch.
6. The sketch draws the corresponding design on the LED matrix for three seconds.
7. Python also publishes each recognized movement to the Wand Duel page served on port 8000.

The duel maps `updown` to Fireball, `wave` to Ward, and `snake` to Lightning. Start the Arduino app and open `http://localhost:8000/` to play; mouse-drawn spell gestures remain available as an alternative. The app also prints a network URL at startup for access from another device on the same network.

The sketch also names the model's expected classes in `app.yaml`:

- `updown`
- `wave`
- `snake`

### LED matrix designs

Each gesture has a `104`-element array in `sketch/sketch.ino`, which represents an 8-row by 13-column matrix. Pixel values range from `0` (off) to `7` (full brightness).

The matrices to customize are:

- `updown_design`
- `wave_design`
- `snake_design`

When a gesture is detected, `movement_detected()` selects the matching array and calls `matrix.draw()`. The image is cleared after `SHOW_TIME`, currently 3000 milliseconds.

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
- `arduino.app_bricks.motion_detection`

These packages are provided by the Arduino app runtime and are not declared in `requirements.txt`, which is intended for the separate Vosk speech demo.

## Night Mage Browser Scene

`index.html` is a responsive, self-contained browser scene. It draws a mage beneath a moon using Canvas 2D pixel-style shapes and redraws the scene through `requestAnimationFrame()`.

`Example Wand Duel.html` is served by the movement app on port 8000. The page polls its same-origin movement endpoint and casts the corresponding spell when Python reports a recognized Modulino gesture.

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

- Motion detection confidence is currently set to `0.7`.
- Sensor readings are converted from g to m/s^2 before model input.
- The LED matrix designs are placeholders and can be replaced with custom 8-by-13 patterns.
- `Example Wand Duel.html` requires the movement app to be running at `http://localhost:8000/` for Modulino input; mouse-drawn spells work when opened separately.
- The speech test is a separate experiment and does not currently connect to the Arduino bridge or browser page.

## Troubleshooting

- **No movement detected:** verify that the sensor is connected and that `ModulinoMovement.update()` receives changes.
- **No LED image:** confirm that the gesture name matches `updown`, `wave`, or `snake` exactly.
- **Python import errors:** run the movement app in the Arduino app runtime; run the speech test with a normal Python environment.
- **No microphone input:** select the correct default input device and grant microphone permissions.
- **Model not found:** keep `vosk-model-small-en-us-0.15` at the repository root.