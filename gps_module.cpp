#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GPS.h>
#include "gps_module.h"
#include "config.h"

static Adafruit_GPS GPS(&Wire);

bool gpsBegin() {
  bool ok = GPS.begin(GPS_I2C_ADDR);
  GPS.sendCommand(PMTK_SET_NMEA_OUTPUT_RMCGGA);
  GPS.sendCommand(PMTK_SET_NMEA_UPDATE_1HZ);
  return ok;
}

void gpsPoll() {
  GPS.read();
  if (GPS.newNMEAreceived()) GPS.parse(GPS.lastNMEA());
}

GpsData gpsGet() {
  GpsData d = {};
  d.fix = GPS.fix;
  d.satellites = GPS.satellites;
  d.day = GPS.day; d.month = GPS.month; d.year = GPS.year;
  d.hour = GPS.hour; d.minute = GPS.minute; d.seconds = GPS.seconds;
  if (GPS.fix) {
    d.lat = GPS.latitudeDegrees;
    d.lon = GPS.longitudeDegrees;
    d.alt_msl = GPS.altitude;
  }
  return d;
}
