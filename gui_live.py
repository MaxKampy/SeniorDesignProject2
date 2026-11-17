"""GPS & IMU Display - reads the Teensy's CSV stream over USB serial.
Requires:  pip install pyserial
CSV columns: 0 Date, 1 Time, 2 Sats, 3 Lat, 4 Lon, 5 Elev MSL,
             6-8 Accel XYZ, 9-11 Mag XYZ, 12-14 Gyro XYZ
"""
import queue
import threading
import time
import tkinter as tk

import serial
from serial.tools import list_ports

BAUD = 115200
TEENSY_VID = 0x16C0

# (label text, CSV column index)
GPS_FIELDS = [
    ("Latitude (°)", 3),
    ("Longitude (°)", 4),
    ("Elevation MSL (m)", 5),
    ("Locked Satellites", 2),
]
IMU_FIELDS = [
    ("Angular Velocity X (rad/s)", 12),
    ("Angular Velocity Y (rad/s)", 13),
    ("Angular Velocity Z (rad/s)", 14),
    ("Acceleration X (m/s²)", 6),
    ("Acceleration Y (m/s²)", 7),
    ("Acceleration Z (m/s²)", 8),
    ("Magnetic Field X (µT)", 9),
    ("Magnetic Field Y (µT)", 10),
    ("Magnetic Field Z (µT)", 11),
]

root = tk.Tk()
root.title("GPS & IMU Display")
root.geometry("600x700")

values = {idx: tk.StringVar(value="---") for _, idx in GPS_FIELDS + IMU_FIELDS}
status_var = tk.StringVar(value="")
status_label = None
data_q = queue.Queue()
reader = None
poll_job = None
last_rx = 0.0


class Reader(threading.Thread):
    """Reads lines from the serial port and queues valid 15-field CSV rows."""

    def __init__(self, port):
        super().__init__(daemon=True)
        self.port = port
        self.stop_flag = threading.Event()

    def run(self):
        try:
            with serial.Serial(self.port, BAUD, timeout=1) as ser:
                while not self.stop_flag.is_set():
                    raw = ser.readline().decode("utf-8", errors="ignore").strip()
                    if not raw or raw.startswith(("#", "Date")):
                        continue                      # skip status line, header, timeouts
                    parts = raw.split(",")
                    if len(parts) == 15:
                        data_q.put(("data", parts))
        except (serial.SerialException, OSError) as e:
            data_q.put(("error", str(e)))

    def stop(self):
        self.stop_flag.set()


def find_port():
    for p in list_ports.comports():
        if p.vid == TEENSY_VID:
            return p.device
    return None


def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


# Main menu
def main_menu(message=""):
    clear_screen()

    tk.Label(root, text="GPS & IMU Localization System",
             font=("Arial", 18)).pack(pady=30)

    tk.Button(root, text="Start Display",
              command=start_display).pack(pady=10)

    tk.Button(root, text="Exit",
              command=quit_app).pack(pady=10)

    tk.Label(root, text=message, fg="red", wraplength=450).pack(pady=20)


# Display screen
def start_display():
    global reader, last_rx, status_label, data_q

    port = find_port()
    if port is None:                                  # fail gracefully, stay on main menu
        main_menu("No USB stream found. Plug in the device and try again.")
        return

    for v in values.values():
        v.set("---")
    data_q = queue.Queue()
    reader = Reader(port)
    reader.start()
    last_rx = time.time()

    clear_screen()
    tk.Label(root, text="Live Sensor Data",
             font=("Arial", 18)).pack(pady=10)
    status_label = tk.Label(root, text=f"Connected: {port} (waiting for data...)",
                            fg="gray")
    status_label.pack()

    tk.Label(root, text="GPS Data",
             font=("Arial", 15, "bold")).pack(pady=10)
    for text, idx in GPS_FIELDS:
        add_row(text, idx)

    tk.Label(root, text="IMU Data",
             font=("Arial", 15, "bold")).pack(pady=15)
    for text, idx in IMU_FIELDS:
        add_row(text, idx)

    tk.Button(root, text="End Display",
              command=end_display).pack(pady=15)
    tk.Button(root, text="Exit",
              command=quit_app).pack(pady=5)

    poll()


def add_row(text, idx):
    row = tk.Frame(root)
    row.pack(pady=2)
    tk.Label(row, text=text + ":", width=28, anchor="e").pack(side="left")
    tk.Label(row, textvariable=values[idx], width=14, anchor="w",
             font=("Courier", 11)).pack(side="left")


def poll():
    """Runs every 50 ms: moves queued rows into the labels (one value per field)."""
    global poll_job
    if reader is None:
        return
    try:
        while True:
            kind, payload = data_q.get_nowait()
            if kind == "data":
                global last_rx
                last_rx = time.time()
                for idx, var in values.items():
                    var.set(payload[idx])
                status_label.config(text="Receiving data", fg="green")
            else:
                end_display(f"Connection lost: {payload}")
                return
    except queue.Empty:
        pass
    if time.time() - last_rx > 3:
        status_label.config(text="No data received for 3 seconds", fg="red")
    poll_job = root.after(50, poll)


def end_display(message=""):
    global reader, poll_job
    if poll_job is not None:
        root.after_cancel(poll_job)
        poll_job = None
    if reader is not None:
        reader.stop()
        reader.join(1.5)          # let the port close before it can be reopened
        reader = None
    main_menu(message)


def quit_app():
    global reader
    if reader is not None:
        reader.stop()
        reader = None
    root.destroy()


root.protocol("WM_DELETE_WINDOW", quit_app)
root.bind("<Escape>", lambda e: quit_app())

# Run GUI
main_menu()
root.mainloop()
