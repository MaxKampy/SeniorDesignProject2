#include <Arduino.h>
#include "csv_format.h"

static const char HEADER[] =
  "Date,Time,Satellites,Latitude,Longitude,Elevation MSL (m),"
  "X Accel (m/s^2),Y Accel (m/s^2),Z Accel (m/s^2),"
  "X Mag (uT),Y Mag (uT),Z Mag (uT),"
  "X Gyro (rps),Y Gyro (rps),Z Gyro (rps)";

const char* csvHeader() { return HEADER; }

void csvBuildLine(const GpsData &g, const ImuData &i, char *buf, size_t n) {
  snprintf(buf, n,
    "%02d/%02d/20%02d,%02d:%02d:%02d,%d,%.6f,%.6f,%.2f,"
    "%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f",
    g.month, g.day, g.year, g.hour, g.minute, g.seconds, g.satellites,
    g.lat, g.lon, g.alt_msl,
    i.accel[0], i.accel[1], i.accel[2],
    i.mag[0], i.mag[1], i.mag[2],
    i.gyro[0], i.gyro[1], i.gyro[2]);
}
