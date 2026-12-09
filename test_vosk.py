import json
import pyaudio
from vosk import Model, KaldiRecognizer

# Load the model (ensure the folder name matches)
model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(model, 16000)

# Setup microphone
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8192)
stream.start_stream()

print("Listening... (speak into the mic)")

while True:
    data = stream.read(4096, exception_on_overflow=False)
    if recognizer.AcceptWaveform(data):
        # Prints the final text for the phrase just spoken
        result = json.loads(recognizer.Result())
        print("You said:", result.get("text", ""))