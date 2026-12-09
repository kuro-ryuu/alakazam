#include <Arduino_Modulino.h>
#include <Arduino_RouterBridge.h>
#include <Arduino_LED_Matrix.h>

ModulinoMovement movement;
Arduino_LED_Matrix matrix;

// Your designs for the 8x13 LED matrix: 8 rows of 13 pixels each.
// Each number is the brightness of one pixel: 0 = off ... 7 = full brightness.
// TODO: draw your own picture for each movement!
uint8_t lunge_design[104] = {
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

uint8_t circle_design[104] = {
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

uint8_t diagonal_design[104] = {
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
  if (name == "lunge") {
    matrix.draw(lunge_design);
  } else if (name == "circle") {
    matrix.draw(circle_design);
  } else if (name == "diagonal") {
    matrix.draw(diagonal_design);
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
  // Send accelerometer and gyroscope samples to Python at about 62.5 Hz.
  if (movement.update()) {
    Bridge.notify(
      "record_sensor_movement",
      movement.getX(), movement.getY(), movement.getZ(),
      movement.getRoll(), movement.getPitch(), movement.getYaw()
    );
  }

  // Turn the design off after a few seconds
  if (showing && millis() - shownAt > SHOW_TIME) {
    matrix.clear();
    showing = false;
  }

  delay(16);
}
