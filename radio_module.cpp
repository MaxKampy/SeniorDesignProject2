#include <Arduino.h>
#include <SPI.h>
#include <RH_RF95.h>
#include "radio_module.h"
#include "csv_format.h"
#include "config.h"

static RH_RF95 rf95(PIN_RFM_CS, PIN_RFM_INT);
static bool ok = false;
static uint32_t tSend = 0;
static uint16_t count = 0;

bool radioBegin() {
  pinMode(PIN_RFM_RST, OUTPUT);
  digitalWrite(PIN_RFM_RST, HIGH); delay(10);
  digitalWrite(PIN_RFM_RST, LOW);  delay(10);
  digitalWrite(PIN_RFM_RST, HIGH); delay(10);
  if (!rf95.init()) return false;
  rf95.setFrequency(RF_FREQ_MHZ);
  rf95.setTxPower(RF_TX_POWER, false);
  rf95.setModemConfig(RH_RF95::Bw500Cr45Sf128);
  ok = true;
  return true;
}

void radioSend(const char *line) {
  if (!ok || millis() - tSend < RADIO_MS || rf95.mode() == RH_RF95::RHModeTx) return;
  tSend = millis();
  const char *msg = (count++ % RF_HEADER_EVERY == 0) ? csvHeader() : line;
  rf95.send((const uint8_t *)msg, strlen(msg));
}

bool radioIsOk() { return ok; }
