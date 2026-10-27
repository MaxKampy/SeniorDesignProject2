#include <Arduino.h>
#include "status_led.h"
#include "config.h"

static uint32_t tBlink = 0;
static bool st = false;

void statusBegin() {
  pinMode(PIN_LED_LOCK, OUTPUT);
  pinMode(PIN_LED_SRCH, OUTPUT);
}

void statusUpdate(bool fix) {
  if (fix) {
    digitalWrite(PIN_LED_LOCK, HIGH);
    digitalWrite(PIN_LED_SRCH, LOW);
    return;
  }
  digitalWrite(PIN_LED_LOCK, LOW);
  if (millis() - tBlink > 300) { tBlink = millis(); st = !st; digitalWrite(PIN_LED_SRCH, st); }
}
