// ECEN 4013 - LoRa receiver. Prints each received CSV line to USB serial.
// Defaults are Teensy 4.1 pins; for an Adafruit Feather M0 RFM9x use CS=8, RST=4, INT=3.
#include <SPI.h>
#include <RH_RF95.h>

#define PIN_CS   10
#define PIN_INT  8
#define PIN_RST  9
#define RF_FREQ  915.0   // must match transmitter

RH_RF95 rf95(PIN_CS, PIN_INT);

void setup() {
  Serial.begin(115200);
  pinMode(PIN_RST, OUTPUT);
  digitalWrite(PIN_RST, HIGH); delay(10);
  digitalWrite(PIN_RST, LOW);  delay(10);
  digitalWrite(PIN_RST, HIGH); delay(10);
  if (!rf95.init()) { while (1) { Serial.println("# Radio init failed"); delay(1000); } }
  rf95.setFrequency(RF_FREQ);
  rf95.setModemConfig(RH_RF95::Bw500Cr45Sf128);   // must match transmitter
}

void loop() {
  if (rf95.available()) {
    uint8_t buf[RH_RF95_MAX_MESSAGE_LEN];
    uint8_t len = sizeof(buf) - 1;
    if (rf95.recv(buf, &len)) {
      buf[len] = 0;
      Serial.println((char *)buf);   // pure CSV, so it can be saved to a file
    }
  }
}
