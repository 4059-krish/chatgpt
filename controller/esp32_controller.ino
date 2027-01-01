/*
  KEYRINOS X - ESP32 DevKit V1 (30-pin) USB controller
  Serial protocol: x,y,joy,a,b,start,select,aux at 115200 baud.
  Arduino libraries: Adafruit GFX Library and Adafruit SSD1306.
*/
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define OLED_WIDTH 128
#define OLED_HEIGHT 64
#define OLED_ADDR 0x3C

const int JOY_X = 34;
const int JOY_Y = 35;
const int JOY_SW = 32;
const int BTN_A = 25;
const int BTN_B = 26;
const int BTN_START = 27;
const int BTN_SELECT = 14;
const int BTN_AUX = 13;

Adafruit_SSD1306 display(OLED_WIDTH, OLED_HEIGHT, &Wire, -1);

int buttonPressed(int pin) {
  return digitalRead(pin) == LOW ? 1 : 0;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  pinMode(JOY_SW, INPUT_PULLUP);
  pinMode(BTN_A, INPUT_PULLUP);
  pinMode(BTN_B, INPUT_PULLUP);
  pinMode(BTN_START, INPUT_PULLUP);
  pinMode(BTN_SELECT, INPUT_PULLUP);
  pinMode(BTN_AUX, INPUT_PULLUP);

  Wire.begin(21, 22);
  if (display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("KEYRINOS X");
    display.println("USB CONTROLLER");
    display.println("Starting...");
    display.display();
  }
}

void loop() {
  int x = analogRead(JOY_X);
  int y = analogRead(JOY_Y);
  int joy = buttonPressed(JOY_SW);
  int a = buttonPressed(BTN_A);
  int b = buttonPressed(BTN_B);
  int start = buttonPressed(BTN_START);
  int select = buttonPressed(BTN_SELECT);
  int aux = buttonPressed(BTN_AUX);

  // Keep this eight-column order in sync with main.py.
  Serial.printf("%d,%d,%d,%d,%d,%d,%d,%d\n",
                x, y, joy, a, b, start, select, aux);

  static unsigned long lastDisplay = 0;
  if (millis() - lastDisplay >= 150) {
    lastDisplay = millis();
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("KEYRINOS X");
    display.println("USB SERIAL 115200");
    display.setCursor(0, 26);
    display.print("X:");
    display.print(x);
    display.print(" Y:");
    display.println(y);
    display.setCursor(0, 40);
    display.print("A:");
    display.print(a);
    display.print(" B:");
    display.print(b);
    display.print(" ST:");
    display.println(start);
    display.setCursor(0, 52);
    display.print("SEL:");
    display.print(select);
    display.print(" AUX:");
    display.println(aux);
    display.display();
  }
  delay(20);
}
