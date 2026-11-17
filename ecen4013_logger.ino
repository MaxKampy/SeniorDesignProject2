// ECEN 4013 Project 2 - main sketch. All hardware lives in the *_module files.
//
//   gps_module ─┐                  ┌─> sd_module    (SD card)
//               ├─> csv_format ────┼─> usb_module   (USB serial stream)
//   imu_module ─┘                  └─> radio_module (RFM9x LoRa)
//   status_led <- GPS fix
#include <Wire.h>
#include "config.h"
#include "types.h"
#include "csv_format.h"
#include "gps_module.h"
#include "imu_module.h"
#include "sd_module.h"
#include "usb_module.h"
#include "radio_module.h"
#include "status_led.h"

static char line[256] = "";
static uint32_t tLog = 0;

void setup() {
  statusBegin();
  usbBegin();
  Wire.begin();
  Wire.setClock(400000);

  bool gpsOk = gpsBegin();
  bool imuOk = imuBegin();
  bool sdOk  = sdBegin();
  bool rfOk  = radioBegin();

  // Boot report: stored and printed whenever a PC connects.
  // Lines starting with '#' are ignored by the GUI.
  char st[48];
  snprintf(st, sizeof st, "# GPS:%d IMU:%d SD:%d RADIO:%d", gpsOk, imuOk, sdOk, rfOk);
  usbSetStatus(st);
}

void loop() {
  gpsPoll();                         // must run as often as possible

  GpsData g = gpsGet();
  statusUpdate(g.fix);

  if (millis() - tLog >= LOG_MS) {
    tLog = millis();
    ImuData i = imuGet();
    csvBuildLine(g, i, line, sizeof line);
    usbWriteLine(line);
    sdWriteLine(line);
  }

  sdService();
  radioSend(line);                   // sends latest line at RADIO_MS
}
