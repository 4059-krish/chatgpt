/*
  KYREINOS GAMING OS - ESP32 DevKit V1 USB serial controller
  Wire each momentary button between its GPIO pin and GND.
  The sketch uses INPUT_PULLUP: pressed = LOW.
  Serial format: UP=1,DOWN=0,LEFT=0,... followed by newline.
*/

const int PIN_UP = 13;
const int PIN_DOWN = 14;
const int PIN_LEFT = 16;
const int PIN_RIGHT = 17;
const int PIN_A = 18;
const int PIN_B = 19;
const int PIN_X = 21;
const int PIN_Y = 22;
const int PIN_START = 23;
const int PIN_SELECT = 25;

struct Button {
  const char* name;
  int pin;
};

Button buttons[] = {
  {"UP", PIN_UP}, {"DOWN", PIN_DOWN},
  {"LEFT", PIN_LEFT}, {"RIGHT", PIN_RIGHT},
  {"A", PIN_A}, {"B", PIN_B}, {"X", PIN_X}, {"Y", PIN_Y},
  {"START", PIN_START}, {"SELECT", PIN_SELECT}
};

const int BUTTON_COUNT = sizeof(buttons) / sizeof(buttons[0]);

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < BUTTON_COUNT; i++) {
    pinMode(buttons[i].pin, INPUT_PULLUP);
  }
}

void loop() {
  for (int i = 0; i < BUTTON_COUNT; i++) {
    if (i > 0) Serial.print(",");
    Serial.print(buttons[i].name);
    Serial.print("=");
    Serial.print(digitalRead(buttons[i].pin) == LOW ? 1 : 0);
  }
  Serial.println();
  delay(20);
}
