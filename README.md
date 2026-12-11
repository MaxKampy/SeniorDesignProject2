================================================================================
GPS & IMU LOCALIZATION & TELEMETRY SYSTEM
================================================================================

A real-time localization and telemetry system built around a Teensy 4.1
microcontroller, a PA1010D I2C GNSS module, an I2C IMU, and an HC-05
Bluetooth wireless link feeding a Python Tkinter desktop display.

--------------------------------------------------------------------------------
SYSTEM OVERVIEW
--------------------------------------------------------------------------------
The Teensy 4.1 acts as the central data acquisition and telemetry hub. It polls
navigation and motion data over a shared I2C bus (SDA and SCL), formats
measurements into 15-column CSV records, and dispatches output across multiple
destinations: an HC-05 Bluetooth wireless telemetry link, onboard storage/host
debug paths, and a desktop GUI.

--------------------------------------------------------------------------------
HARDWARE & WIRING
--------------------------------------------------------------------------------
HC-05 Bluetooth Telemetry Link:
  * HC-05 TXD    -> Teensy Pin 0 (RX1)
  * HC-05 RXD    -> Teensy Pin 1 (TX1)
  * HC-05 VCC    -> Teensy VIN (5 V)
  * HC-05 GND    -> Teensy GND
  * HC-05 EN/KEY -> Leave floating for normal data/pairing mode

Sensors & Buses:
  * I2C Bus (SDA / SCL): Shared by the PA1010D GPS module and the IMU. Exact
    SDA/SCL pin assignments and IMU-specific pins depend on your board wiring
    and initialization code and are not specified in the provided snippets.
  * Serial Parameters: HC-05 communicates over Serial1 at 9600 baud (8N1, no
    hardware/software flow control) with a 512-byte static transmit ring
    buffer (txbuf[512]) added via Serial1.addMemoryForWrite().

--------------------------------------------------------------------------------
15-COLUMN CSV SCHEMA
--------------------------------------------------------------------------------
Telemetry packets are transmitted as ASCII CSV lines (Serial1.println(...)),
with periodic schema header injection (csvHeader()) every RF_HEADER_EVERY
packets and rate limiting gated by RADIO_MS.

  Col  Field               Units / Notes
  ---  ------------------  ---------------------------------------------------
  0    Date                UTC date (%Y-%m-%d, %Y/%m/%d, %m/%d/%Y, %m/%d/%y)
  1    Time                UTC time (%H:%M:%S or %H:%M:%S.%f)
  2    Satellites Locked   Integer count (color-coded: green >= 4, amber 1-3,
                           red 0)
  3    Latitude            Degrees (deg)
  4    Longitude           Degrees (deg)
  5    Elevation MSL       Meters (m)
  6-8  Acceleration (X,Y,Z) m/s^2
  9-11 Magnetic Field (X,Y,Z) uT
  12-14 Angular Velocity (X,Y,Z) rad/s

--------------------------------------------------------------------------------
DESKTOP GUI (PYTHON / TKINTER)
--------------------------------------------------------------------------------
Dependencies:
  pip install pyserial tzdata

  (On Windows, tzdata provides America/Chicago time zone support; if
   unavailable, the program falls back to a fixed UTC-6 CST offset.)

Configuration & Running:
  Update BLUETOOTH_PORT (default "COM5") and BAUD (default 9600) in the
  script if needed, then run:

  python display.py

Key GUI Features:
  * Threaded Serial Reader: Reads lines from the Bluetooth COM port in a
    background daemon thread (Reader) and passes validated 15-column rows to
    the Tkinter main thread via queue.Queue (polled every 50 ms).
  * Live Cards & Status: Displays Central Time (CST/CDT), a 2x2 GPS grid, and
    a 3-axis (X, Y, Z) IMU table, along with connection/staleness status
    ("No data received for 3 seconds" when idle).
  * Automatic Clock Fallback: Uses valid, recent GPS UTC timestamps converted
    to Central time when available, and automatically switches to the host PC
    clock (with an on-screen source indicator) when GPS time is missing or
    stale.
