
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// =================================
// OLED
// =================================

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1

Adafruit_SSD1306 display(
  SCREEN_WIDTH, SCREEN_HEIGHT,
  &Wire, OLED_RESET
);

// =================================
// JOYSTICK
// =================================

#define JOY_X 34
#define JOY_Y 35
#define JOY_SW 32

int centerX = 2048;
int centerY = 2048;

const float DEAD_ZONE = 0.08;

// =================================
// BUTTONS
// =================================

// A, B, START, SELECT, AUX
#define BUTTON_COUNT 5

const int buttonPins[BUTTON_COUNT] = {
  25, 26, 27, 14, 13
};

bool buttonState[BUTTON_COUNT];
bool lastButtonReading[BUTTON_COUNT];

unsigned long debounceTimer[BUTTON_COUNT];

const unsigned long DEBOUNCE_TIME = 25;

// =================================
// JOYSTICK CALIBRATION
// =================================

void calibrateJoystick() {
  long totalX = 0;
  long totalY = 0;

  display.clearDisplay();
  display.setCursor(10, 20);
  display.println("CALIBRATING...");
  display.display();

  for (int i = 0; i < 60; i++) {
    totalX += analogRead(JOY_X);
    totalY += analogRead(JOY_Y);
    delay(10);
  }

  centerX = totalX / 60;
  centerY = totalY / 60;
}

// =================================
// JOYSTICK MAPPING
// =================================

int getAxis(int raw, int center, bool invert) {
  float value = (raw - center) / 2048.0;

  value = constrain(value, -1.0, 1.0);

  if (abs(value) < DEAD_ZONE) {
    value = 0;
  } else if (value > 0) {
    value = (value - DEAD_ZONE) / (1.0 - DEAD_ZONE);
  } else {
    value = (value + DEAD_ZONE) / (1.0 - DEAD_ZONE);
  }

  if (invert) value = -value;

  value = constrain(value, -1.0, 1.0);

  return (int)((value + 1.0) * 2047.5);
}

// =================================
// BUTTON HANDLING
// =================================

void updateButtons() {
  for (int i = 0; i < BUTTON_COUNT; i++) {
    bool reading = digitalRead(buttonPins[i]);

    if (reading != lastButtonReading[i]) {
      debounceTimer[i] = millis();
    }

    if (millis() - debounceTimer[i] > DEBOUNCE_TIME) {
      buttonState[i] = reading;
    }

    lastButtonReading[i] = reading;
  }
}

// =================================
// SERIAL CONTROLLER OUTPUT
// Format:
// x,y,joy,a,b,start,select
// =================================

void sendControllerData(int x, int y) {
  int joy = digitalRead(JOY_SW) == LOW ? 1 : 0;

  int a = buttonState[0] == LOW ? 1 : 0;
  int b = buttonState[1] == LOW ? 1 : 0;
  int start = buttonState[2] == LOW ? 1 : 0;
  int select = buttonState[3] == LOW ? 1 : 0;

  Serial.print(x);
  Serial.print(",");
  Serial.print(y);
  Serial.print(",");
  Serial.print(joy);
  Serial.print(",");
  Serial.print(a);
  Serial.print(",");
  Serial.print(b);
  Serial.print(",");
  Serial.print(start);
  Serial.print(",");
  Serial.println(select);
}

// =================================
// OLED DISPLAY
// =================================

void showOLED(int x, int y) {
  static unsigned long lastUpdate = 0;

  if (millis() - lastUpdate < 100) return;
  lastUpdate = millis();

  display.clearDisplay();

  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  display.setCursor(0, 0);
  display.println("KEYRINOS X");

  display.drawLine(0, 11, 127, 11, SSD1306_WHITE);

  display.setCursor(0, 15);
  display.println("USB: CONNECTED");

  display.setCursor(0, 27);
  display.print("X: ");
  display.println(x);

  display.print("Y: ");
  display.println(y);

  display.setCursor(0, 48);
  display.print("A B S SEL AUX");

  display.setCursor(0, 57);

  for (int i = 0; i < BUTTON_COUNT; i++) {
    display.print(buttonState[i] == LOW ? "1 " : "0 ");
  }

  display.display();
}

// =================================
// SETUP
// =================================

void setup() {
  Serial.begin(115200);

  Wire.begin(21, 22);

  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(100);
  }

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  display.setCursor(15, 20);
  display.println("KEYRINOS X");

  display.setCursor(25, 35);
  display.println("STARTING...");

  display.display();

  analogReadResolution(12);

  pinMode(JOY_X, INPUT);
  pinMode(JOY_Y, INPUT);
  pinMode(JOY_SW, INPUT_PULLUP);

  for (int i = 0; i < BUTTON_COUNT; i++) {
    pinMode(buttonPins[i], INPUT_PULLUP);

    buttonState[i] = HIGH;
    lastButtonReading[i] = HIGH;
    debounceTimer[i] = 0;
  }

  delay(500);

  calibrateJoystick();

  Serial.println("ESP32 CONTROLLER READY");
}

// =================================
// MAIN LOOP
// =================================

void loop() {
  int rawX = analogRead(JOY_X);
  int rawY = analogRead(JOY_Y);

  int x = getAxis(rawX, centerX, false);
  int y = getAxis(rawY, centerY, true);

  updateButtons();

  sendControllerData(x, y);
  showOLED(x, y);

  delay(10);
}
