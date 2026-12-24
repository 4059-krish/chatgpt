#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define OLED_WIDTH 128
#define OLED_HEIGHT 64
#define OLED_ADDR 0x3C
#define JOY_X 34
#define JOY_Y 35
#define JOY_SW 32
#define BTN_A 25
#define BTN_B 26
#define BTN_START 27
#define BTN_SELECT 14

Adafruit_SSD1306 display(OLED_WIDTH, OLED_HEIGHT, &Wire, -1);

void setup() {
  Serial.begin(115200);
  pinMode(JOY_SW, INPUT_PULLUP);
  pinMode(BTN_A, INPUT_PULLUP);
  pinMode(BTN_B, INPUT_PULLUP);
  pinMode(BTN_START, INPUT_PULLUP);
  pinMode(BTN_SELECT, INPUT_PULLUP);
  Wire.begin(21, 22);
  if (display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("KEYRINOS X");
    display.println("Controller online");
    display.display();
  }
}

void loop() {
  int x = analogRead(JOY_X);
  int y = analogRead(JOY_Y);
  int joy = digitalRead(JOY_SW) == LOW;
  int a = digitalRead(BTN_A) == LOW;
  int b = digitalRead(BTN_B) == LOW;
  int start = digitalRead(BTN_START) == LOW;
  int select = digitalRead(BTN_SELECT) == LOW;

  // CSV format consumed by main.py:
  // x,y,joystick,A,B,START,SELECT
  Serial.printf("%d,%d,%d,%d,%d,%d,%d\n", x, y, joy, a, b, start, select);

  static unsigned long lastDisplay = 0;
  if (millis() - lastDisplay > 200) {
    lastDisplay = millis();
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("KEYRINOS X");
    display.print("X: "); display.println(x);
    display.print("Y: "); display.println(y);
    display.print("A: "); display.print(a);
    display.print(" B: "); display.println(b);
    display.print("START: "); display.println(start);
    display.display();
  }
  delay(20);
}
