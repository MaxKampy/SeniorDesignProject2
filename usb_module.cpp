#include <Arduino.h>
#include "usb_module.h"
#include "csv_format.h"

static bool wasUp = false;

void usbBegin() { Serial.begin(115200); }   // never block waiting for a PC

void usbWriteLine(const char *line) {
  bool up = (bool)Serial;
  if (up && !wasUp) Serial.println(csvHeader());
  wasUp = up;
  if (up) Serial.println(line);
}
