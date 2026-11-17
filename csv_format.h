#pragma once
#include <stddef.h>
#include "types.h"
const char* csvHeader();
void csvBuildLine(const GpsData &g, const ImuData &i, char *buf, size_t n);
