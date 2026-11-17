// HC-05 Bluetooth version of radio_module.cpp (drop-in replacement).
// Replace firmware/ecen4013_logger/radio_module.cpp with this file.
// Wiring: HC-05 TXD -> Teensy pin 0 (RX1), HC-05 RXD -> pin 1 (TX1),
//         VCC -> VIN (5V), GND -> GND.
// The RadioHead library is no longer needed.
#include <Arduino.h>
#include "radio_module.h"
#include "csv_format.h"
#include "config.h"

#define BT_BAUD 9600            // HC-05 default data-mode baud rate

static uint8_t  txbuf[512];     // extra TX buffer so Serial1 never stalls the loop
static uint32_t tSend = 0;
static uint16_t count = 0;

bool radioBegin() {
  Serial1.addMemoryForWrite(txbuf, sizeof txbuf);
  Serial1.begin(BT_BAUD);
  return true;                  // HC-05 can't report presence without its STATE pin
}

void radioSend(const char *line) {
  if (millis() - tSend < RADIO_MS) return;
  tSend = millis();
  if (count++ % RF_HEADER_EVERY == 0) Serial1.println(csvHeader());
  Serial1.println(line);
}

bool radioIsOk() { return true; }
