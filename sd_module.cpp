#include <Arduino.h>
#include <SD.h>
#include "sd_module.h"
#include "csv_format.h"
#include "config.h"

static File f;
static bool ok = false;
static uint32_t tFlush = 0;

bool sdBegin() {
  if (!SD.begin(BUILTIN_SDCARD)) return false;
  char name[16];
  for (int i = 0; i < 1000; i++) {
    snprintf(name, sizeof name, "LOG%03d.CSV", i);
    if (!SD.exists(name)) break;
  }
  f = SD.open(name, FILE_WRITE);
  if (!f) return false;
  f.println(csvHeader());
  f.flush();
  ok = true;
  return true;
}

void sdWriteLine(const char *line) { if (ok) f.println(line); }

void sdService() {
  if (ok && millis() - tFlush >= SD_FLUSH_MS) { tFlush = millis(); f.flush(); }
}

bool sdIsOk() { return ok; }
