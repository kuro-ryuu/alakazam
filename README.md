# Alakazam

Alakazam is an interactive magic project that combines Arduino motion sensing, gesture recognition, an LED matrix, and browser-based scenes. Recognized Modulino Movement gestures trigger spells in the Wand Duel game and matching designs on the matrix.

## What’s included

- **Wand Duel** — a browser game with Fireball, Ward, and Lightning spells, gesture or mouse-drawn controls, health bars, and a regenerating mana system.
- **Movement app** — a Python service that recognizes `updown`, `wave`, and `snake` gestures and serves the duel on port 8000.
- **Arduino sketch** — reads Modulino Movement sensor data and displays gesture-specific patterns on the LED matrix.
- **Night Mage scene** — a standalone Canvas scene in `index.html`.
- **Speech recognition demo** — an offline Vosk microphone test in `test_vosk.py`.

## Play Wand Duel

### With the Arduino movement sensor

You’ll need an Arduino board supported by the Arduino Zephyr platform, a Modulino Movement sensor, an Arduino LED matrix, and the Arduino app development environment.

1. Open this project in the Arduino development environment and select your board and serial port.
2. Install the sketch libraries listed in `sketch/sketch.yaml` and upload `sketch/sketch.ino`.
3. Run the project through the Arduino app runtime using `app.yaml` and `python/main.py`.
4. Open [http://localhost:8000/](http://localhost:8000/) to play. The app prints a network URL if you want to open the game on another device on the same network.

Move the Modulino to cast:

| Gesture | Spell | Mana cost | Effect |
| --- | --- | ---: | --- |
| `updown` | Fireball | 30 | Heavy projectile attack |
| `wave` | Ward | 20 | Blocks attacks for 4 seconds |
| `snake` | Lightning | 15 | Instant attack |

Mouse-drawn gestures are also supported. Mana regenerates over time; if it reaches zero, spells remain unavailable until the mana bar is full.

### Without the sensor

Open `Example Wand Duel.html` in a browser to play with mouse-drawn gestures. Modulino controls require the movement app to be running, since it provides the game’s `/movement` endpoint.

## Other demos

### Night Mage scene

Open `index.html` in a browser to view the standalone Canvas scene. It has no build step or external dependencies.

### Speech recognition

The speech demo uses the default microphone and the bundled `vosk-model-small-en-us-0.15` English model. Install its Python dependencies and start the demo:

```powershell
python -m pip install -r requirements.txt
python test_vosk.py
```

Microphone permissions and PyAudio installation may require additional operating-system-specific setup.

## Project layout

| Path | Description |
| --- | --- |
| `app.yaml` | Arduino app metadata and motion-detection model configuration |
| `python/main.py` | Motion recognition callbacks and the Wand Duel web server |
| `sketch/sketch.ino` | Sensor sampling and LED matrix gesture patterns |
| `sketch/sketch.yaml` | Arduino platform and library profile |
| `Example Wand Duel.html` | Gesture-controlled browser game |
| `index.html` | Standalone Night Mage Canvas scene |
| `test_vosk.py` | Offline microphone speech-recognition demo |
| `requirements.txt` | Python dependencies for the speech demo |
| `document.md` | Detailed project, setup, and troubleshooting documentation |

The Arduino app runtime provides the `arduino.app_utils` and `arduino.app_bricks.motion_detection` packages used by the movement service; these are separate from the speech demo dependencies in `requirements.txt`.
