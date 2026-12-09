#include <Arduino_Modulino.h>
#include <Arduino_RouterBridge.h>
#include <Arduino_LED_Matrix.h>

ModulinoMovement movement;
Arduino_LED_Matrix matrix;

// Your designs for the 8x13 LED matrix: 8 rows of 13 pixels each.
// Each number is the brightness of one pixel: 0 = off ... 7 = full brightness.
// TODO: draw your own picture for each movement!
uint8_t updown_design[104] = {
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

uint8_t wave_design[104] = {
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

uint8_t snake_design[104] = {
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

const unsigned long SHOW_TIME = 3000;  // how long a design stays on (ms)
unsigned long shownAt = 0;
bool showing = false;

// Called by Python with the name of the detected movement
void movement_detected(String name) {
  if (name == "updown") {
    matrix.draw(updown_design);
  } else if (name == "wave") {
    matrix.draw(wave_design);
  } else if (name == "snake") {
    matrix.draw(snake_design);
  }
  shownAt = millis();
  showing = true;
}

void setup() {
  Bridge.begin();
  Bridge.provide_safe("movement", movement_detected);

  matrix.begin();
  matrix.setGrayscaleBits(3);
  matrix.clear();

  Modulino.begin(Wire1);
  movement.begin();
}

void loop() {
  // Send an accelerometer sample to Python every 16 ms (62.5 Hz, what the model expects)
  if (movement.update()) {
    Bridge.notify("record_sensor_movement", movement.getX(), movement.getY(), movement.getZ());
  }

  // Turn the design off after a few seconds
  if (showing && millis() - shownAt > SHOW_TIME) {
    matrix.clear();
    showing = false;
  }

  delay(16);
}
