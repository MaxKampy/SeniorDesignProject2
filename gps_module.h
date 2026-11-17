#pragma once
#include "types.h"
bool    gpsBegin();
void    gpsPoll();      // call every loop(): drains I2C bytes, parses NMEA
GpsData gpsGet();       // snapshot of latest parsed data
