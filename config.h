#pragma once
// ---------- Pins ----------
#define PIN_RFM_CS    10
#define PIN_RFM_INT   8     // RFM9x G0
#define PIN_RFM_RST   9
#define PIN_LED_LOCK  2     // green: GPS locked
#define PIN_LED_SRCH  3     // amber: searching

// ---------- I2C addresses ----------
#define GPS_I2C_ADDR  0x10
#define IMU_I2C_ADDR  0x28

// ---------- Timing (ms) ----------
#define LOG_MS        200   // sample + SD + USB rate (5 Hz)
#define RADIO_MS      1000  // radio rate (1 Hz)
#define SD_FLUSH_MS   1000

// ---------- Radio (receiver must match) ----------
#define RF_FREQ_MHZ   915.0
#define RF_TX_POWER   13
#define RF_HEADER_EVERY 20  // resend CSV header every N packets

// ---------- IMU ----------
#define GYRO_IS_DPS   false // true if BNO055 gyro reads deg/s
