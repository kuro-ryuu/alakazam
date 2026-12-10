import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from arduino.app_utils import App, Bridge
from arduino.app_bricks.motion_detection import MotionDetection

# The AI brick that recognises movements
motion_detection = MotionDetection(confidence=0.7)
movement_lock = threading.Lock()
movement_event = {"id": 0, "movement": None}


class DuelRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path == "/movement":
            query = parse_qs(request.query)
            try:
                after = int(query.get("after", ["0"])[0])
            except ValueError:
                self.send_error(400, "Invalid movement event ID")
                return

            with movement_lock:
                event = movement_event.copy()
            if event["id"] <= after:
                self.send_response(204)
                self.end_headers()
                return

            body = json.dumps(event).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if request.path in ("/", "/Example%20Wand%20Duel.html"):
            page = Path(__file__).resolve().parents[1] / "Example Wand Duel.html"
            body = page.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if request.path in ("/assets/player.png", "/assets/enemy.png"):
            image_name = request.path.rsplit("/", 1)[1]
            image = Path(__file__).resolve().parents[1] / "assets" / image_name
            body = image.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_error(404)

    def log_message(self, format, *args):
        if (
            urlsplit(self.path).path == "/movement"
            and len(args) > 1
            and args[1] in {"200", "204"}
        ):
            return
        print(f"Duel server: {format % args}")


def publish_movement(name: str):
    with movement_lock:
        movement_event["id"] += 1
        movement_event["movement"] = name


def get_network_ip() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            import fcntl
        except ImportError:
            fcntl = None

        if fcntl is not None:
            for _, interface in socket.if_nameindex():
                try:
                    request = interface.encode("utf-8")[:15].ljust(256, b"\0")
                    response = fcntl.ioctl(probe.fileno(), 0x8915, request)
                except OSError:
                    continue
                address = socket.inet_ntoa(response[20:24])
                if address.startswith("10."):
                    return address

        probe.connect(("8.8.8.8", 80))
        return probe.getsockname()[0]


# 1) The sketch sends us accelerometer samples (in g)...
def record_sensor_movement(x: float, y: float, z: float):
    # ...the model wants m/s^2, so convert and feed it
    motion_detection.accumulate_samples((x * 9.81, y * 9.81, z * 9.81))


Bridge.provide("record_sensor_movement", record_sensor_movement)


# 2) When a movement is recognised, tell the sketch which one
def on_updown(classification: dict):
    print("Movement detected: updown")
    Bridge.notify("movement", "updown")
    publish_movement("updown")


def on_wave(classification: dict):
    print("Movement detected: wave")
    Bridge.notify("movement", "wave")
    publish_movement("wave")


def on_snake(classification: dict):
    print("Movement detected: snake")
    Bridge.notify("movement", "snake")
    publish_movement("snake")


motion_detection.on_movement_detection("updown", on_updown)
motion_detection.on_movement_detection("wave", on_wave)
motion_detection.on_movement_detection("snake", on_snake)

duel_server = ThreadingHTTPServer(("0.0.0.0", 8000), DuelRequestHandler)
threading.Thread(target=duel_server.serve_forever, daemon=True).start()
print("Wand Duel ready at http://localhost:8000/")
try:
    network_ip = get_network_ip()
except OSError as error:
    print(f"Could not determine the network IP for remote access: {error}")
else:
    print(f"Detected IP address: {network_ip}")
    if not network_ip.startswith("127."):
        print(f"Access Wand Duel from another device at http://{network_ip}:8000/")
    else:
        print("Remote access is unavailable because the detected address is loopback.")

App.run()
