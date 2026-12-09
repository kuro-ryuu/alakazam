#include <Arduino_Modulino.h>
#include <Arduino_RouterBridge.h>
#include <Arduino_LED_Matrix.h>

ModulinoMovement movement;
Arduino_LED_Matrix matrix;

// Designs for the 8x13 LED matrix: 8 rows of 13 pixels each.
// Each number is the brightness of one pixel: 0 = off ... 7 = full brightness.
uint8_t diagonal_design[104] = {
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 3, 5, 7, 5, 3, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
};

const unsigned long SHOW_TIME = 3000;  // how long a design stays on (ms)
const unsigned long PORTAL_FRAME_TIME = 220;
const uint8_t PORTAL_FRAME_COUNT = 9;
const uint8_t SPEAR_FRAME_COUNT = 6;
unsigned long shownAt = 0;
unsigned long portalFrameAt = 0;
uint8_t portalFrame = 0;
bool showing = false;
bool portalAnimationActive = false;
bool spearAnimationActive = false;

void setPixel(uint8_t *design, int x, int y, uint8_t brightness) {
  if (x >= 0 && x < 13 && y >= 0 && y < 8) {
    design[y * 13 + x] = brightness;
  }
}

void drawPortal(uint8_t *design, int x, int y) {
  setPixel(design, x, y - 1, 7);
  setPixel(design, x - 1, y, 7);
  setPixel(design, x + 1, y, 7);
  setPixel(design, x, y + 1, 7);
  setPixel(design, x - 1, y - 1, 3);
  setPixel(design, x + 1, y - 1, 3);
  setPixel(design, x - 1, y + 1, 3);
  setPixel(design, x + 1, y + 1, 3);
}

void drawPortalFrame(uint8_t frame) {
  uint8_t design[104] = {0};
  drawPortal(design, 3, 4);

  // A small figure marks the enemy beneath the second portal.
  setPixel(design, 11, 4, 5);
  setPixel(design, 10, 5, 3);
  setPixel(design, 11, 5, 7);
  setPixel(design, 12, 5, 3);
  setPixel(design, 11, 6, 5);

  if (frame < 6) {
    const int attackX = 8 - frame;
    setPixel(design, attackX, 4, 7);
    setPixel(design, attackX + 1, 4, 3);
  } else {
    drawPortal(design, 10, 1);
    const int attackY = frame - 4;
    setPixel(design, 10, attackY, 7);
    if (attackY > 2) {
      setPixel(design, 10, attackY - 1, 3);
    }
  }

  matrix.draw(design);
}

void drawSpearFrame(uint8_t frame) {
  uint8_t design[104] = {0};
  drawPortal(design, 3, 4);
  drawPortal(design, 10, 1);

  setPixel(design, 11, 4, frame >= 4 ? 7 : 5);
  setPixel(design, 10, 5, 3);
  setPixel(design, 11, 5, frame >= 4 ? 7 : 5);
  setPixel(design, 12, 5, 3);
  setPixel(design, 11, 6, frame >= 4 ? 7 : 5);

  if (frame < 4) {
    const int spearX = frame < 2 ? 10 : 11;
    const int spearY = frame + 2;
    setPixel(design, spearX, spearY, 7);
    if (frame > 0) {
      setPixel(design, spearX, spearY - 1, 3);
    }
  }

  matrix.draw(design);
}

// Called by Python with the name of the detected movement
void movement_detected(String name) {
  if (name == "lunge") {
    portalAnimationActive = false;
    portalFrame = 0;
    portalFrameAt = millis();
    spearAnimationActive = true;
    drawSpearFrame(portalFrame);
  } else if (name == "circle") {
    spearAnimationActive = false;
    portalFrame = 0;
    portalFrameAt = millis();
    portalAnimationActive = true;
    drawPortalFrame(portalFrame);
  } else if (name == "diagonal") {
    portalAnimationActive = false;
    spearAnimationActive = false;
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

  if ((portalAnimationActive || spearAnimationActive) &&
      millis() - portalFrameAt >= PORTAL_FRAME_TIME) {
    portalFrameAt = millis();
    const uint8_t frameCount = spearAnimationActive ? SPEAR_FRAME_COUNT : PORTAL_FRAME_COUNT;
    if (portalFrame + 1 < frameCount) {
      portalFrame++;
      if (spearAnimationActive) {
        drawSpearFrame(portalFrame);
      } else {
        drawPortalFrame(portalFrame);
      }
    } else {
      portalAnimationActive = false;
      spearAnimationActive = false;
    }
  }

  // Turn the design off after a few seconds
  if (showing && millis() - shownAt > SHOW_TIME) {
    portalAnimationActive = false;
    spearAnimationActive = false;
    matrix.clear();
    showing = false;
  }

  delay(16);
}
