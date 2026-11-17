#include <Arduino.h>
#include "usb_module.h"
#include "csv_format.h"

static bool wasUp = false;
static char status[64] = "";

void usbBegin() { Serial.begin(115200); }   // never block waiting for a PC

void usbSetStatus(const char *s) { strncpy(status, s, sizeof status - 1); }

void usbWriteLine(const char *line) {
  bool up = (bool)Serial;
  if (up && !wasUp) {
    if (status[0]) Serial.println(status);   // '#' line: ignored by the GUI
    Serial.println(csvHeader());
  }
  wasUp = up;
  if (up) Serial.println(line);
}
