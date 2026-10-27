#pragma once
#include <stdint.h>
// Shared data passed between modules. Sensors fill these; outputs consume them.
struct GpsData {
  bool    fix;
  uint8_t satellites;
  uint8_t day, month, year;           // year is 2-digit
  uint8_t hour, minute, seconds;      // UTC
  float   lat, lon, alt_msl;          // degrees, degrees, meters (MSL)
};
struct ImuData {
  bool  valid;
  float accel[3];  // m/s^2
  float mag[3];    // uT
  float gyro[3];   // rad/s
};
