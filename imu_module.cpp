#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BNO055.h>
#include "imu_module.h"
#include "config.h"

static Adafruit_BNO055 bno(55, IMU_I2C_ADDR, &Wire);
static bool ok = false;

bool imuBegin() {
  ok = bno.begin();                 // NDOF fusion mode
  if (ok) bno.setExtCrystalUse(true);
  return ok;
}

ImuData imuGet() {
  ImuData d = {};
  if (!ok) return d;
  imu::Vector<3> a = bno.getVector(Adafruit_BNO055::VECTOR_ACCELEROMETER);
  imu::Vector<3> m = bno.getVector(Adafruit_BNO055::VECTOR_MAGNETOMETER);
  imu::Vector<3> g = bno.getVector(Adafruit_BNO055::VECTOR_GYROSCOPE);
  float k = GYRO_IS_DPS ? DEG_TO_RAD : 1.0f;
  for (int i = 0; i < 3; i++) { d.accel[i] = a[i]; d.mag[i] = m[i]; d.gyro[i] = g[i] * k; }
  d.valid = true;
  return d;
}
