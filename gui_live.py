"""
GPS & IMU Display - reads Teensy's CSV stream
wirelessly through an HC-05 Bluetooth module.

Requires:
    pip install pyserial tzdata

    (tzdata is needed on Windows so Python knows the Central time zone.
     If it is missing, the program falls back to a fixed CST offset, UTC-6.)

Bluetooth:
    COM5, 9600 baud, 8N1

CSV columns:
    0 Date
    1 Time
    2 Sats
    3 Lat
    4 Lon
    5 Elev MSL
    6-8 Accel XYZ
    9-11 Mag XYZ
    12-14 Gyro XYZ

Date/Time display:
    GPS date/time (UTC) is converted to Central time and shown when valid.
    If the GPS has no valid time (no fix, zeroed fields, no data at all),
    the PC clock is shown instead, also in Central time, and the source
    is labeled on screen.
"""

import queue
import threading
import time
import tkinter as tk
from datetime import datetime, timedelta, timezone

import serial

# Central time zone (CST in winter, CDT in summer). Falls back to fixed CST.
try:
    from zoneinfo import ZoneInfo
    LOCAL_TZ = ZoneInfo("America/Chicago")
except Exception:
    LOCAL_TZ = timezone(timedelta(hours=-6), "CST")


# Bluetooth configuration
BLUETOOTH_PORT = "COM5"
BAUD = 9600

# Accepted GPS date/time string formats (add more if your Teensy differs)
DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%m/%d/%y")
TIME_FORMATS = ("%H:%M:%S", "%H:%M:%S.%f")

# (label text, unit, CSV column index)
GPS_TILES = [
    ("LATITUDE", "°", 3),
    ("LONGITUDE", "°", 4),
    ("ELEVATION MSL", "m", 5),
    ("SATELLITES LOCKED", "", 2),
]
SATS_IDX = 2

# (row title, unit, [X column, Y column, Z column])
IMU_ROWS = [
    ("Angular Velocity", "rad/s", [12, 13, 14]),
    ("Acceleration", "m/s²", [6, 7, 8]),
    ("Magnetic Field", "µT", [9, 10, 11]),
]

# Theme
BG = "#0f172a"
CARD = "#1e293b"
BORDER = "#334155"
TEXT = "#e2e8f0"
MUTED = "#94a3b8"
ACCENT = "#38bdf8"
GREEN = "#4ade80"
AMBER = "#fbbf24"
RED = "#f87171"

FONT = "Segoe UI"
MONO = "Consolas"


root = tk.Tk()
root.title("GPS & IMU Display - Bluetooth")
root.geometry("700x800")
root.minsize(640, 740)
root.configure(bg=BG)

# One StringVar per CSV column we display
values = {
    idx: tk.StringVar(value="---")
    for idx in (
        [i for _, _, i in GPS_TILES]
        + [i for _, _, cols in IMU_ROWS for i in cols]
    )
}

# Date/time display variables
date_var = tk.StringVar(value="---")
time_var = tk.StringVar(value="---")
time_src_var = tk.StringVar(value="")

status_label = None
time_src_label = None
sats_label = None
data_q = queue.Queue()
reader = None
poll_job = None
last_rx = 0.0

gps_dt = None        # last valid GPS datetime (UTC, timezone-aware)
last_gps_dt = 0.0    # PC time when gps_dt was last updated


class Reader(threading.Thread):
    """Reads CSV data from the HC-05 Bluetooth serial port."""

    def __init__(self, port):
        super().__init__(daemon=True)
        self.port = port
        self.stop_flag = threading.Event()

    def run(self):
        try:
            with serial.Serial(
                port=self.port,
                baudrate=BAUD,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1,
                xonxoff=False,
                rtscts=False,
                dsrdtr=False
            ) as ser:

                while not self.stop_flag.is_set():

                    raw = ser.readline().decode(
                        "utf-8", errors="ignore"
                    ).strip()

                    if not raw:
                        continue

                    # Skip headers and status messages
                    if raw.startswith(("#", "Date")):
                        continue

                    parts = raw.split(",")

                    # Accept only valid 15-column CSV rows
                    if len(parts) == 15:
                        data_q.put(("data", parts))

        except (serial.SerialException, OSError) as e:
            if not self.stop_flag.is_set():
                data_q.put(("error", str(e)))

    def stop(self):
        self.stop_flag.set()


def parse_gps_datetime(date_str, time_str):
    """
    Convert GPS date/time strings (UTC) to a timezone-aware datetime.
    Returns None if the fields are blank, zeroed, or unparseable.
    """
    date_str = date_str.strip()
    time_str = time_str.strip()

    d = None
    for fmt in DATE_FORMATS:
        try:
            d = datetime.strptime(date_str, fmt)
            break
        except ValueError:
            continue

    t = None
    for fmt in TIME_FORMATS:
        try:
            t = datetime.strptime(time_str, fmt)
            break
        except ValueError:
            continue

    if d is None or t is None:
        return None

    # Zeroed/garbage dates (no fix) have an implausible year
    if d.year < 2000:
        return None

    return datetime(
        d.year, d.month, d.day,
        t.hour, t.minute, t.second,
        tzinfo=timezone.utc
    )


def update_clock():
    """Show GPS date/time (in Central) if fresh, else the PC clock (Central)."""
    if gps_dt is not None and time.time() - last_gps_dt < 3:
        local = gps_dt.astimezone(LOCAL_TZ)
        source = "●  GPS time (UTC converted to Central)"
        color = GREEN
    else:
        local = datetime.now(LOCAL_TZ)
        source = "●  PC clock (no valid GPS time)"
        color = AMBER

    date_var.set(local.strftime("%A, %B %d, %Y"))
    time_var.set(local.strftime("%H:%M:%S ") + local.strftime("%Z"))
    time_src_var.set(source)

    if time_src_label is not None:
        time_src_label.config(fg=color)


def update_sats_color(text):
    """Color the satellite count: red = none, amber = few, green = good."""
    if sats_label is None:
        return
    try:
        n = int(float(text))
    except ValueError:
        sats_label.config(fg=MUTED)
        return

    if n >= 4:
        sats_label.config(fg=GREEN)
    elif n > 0:
        sats_label.config(fg=AMBER)
    else:
        sats_label.config(fg=RED)


# ---------- UI helpers ----------

def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


def make_button(parent, text, command, bg=ACCENT, fg=BG, width=16):
    """Flat button with a hover effect."""
    hover = {
        ACCENT: "#7dd3fc",
        CARD: BORDER,
        RED: "#fca5a5",
    }.get(bg, bg)

    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=hover,
        activeforeground=fg,
        font=(FONT, 11, "bold"),
        relief="flat",
        bd=0,
        padx=18,
        pady=8,
        width=width,
        cursor="hand2",
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def make_card(parent, title):
    """Bordered card with an accent title. Returns the inner body frame."""
    outer = tk.Frame(
        parent,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1,
    )
    outer.pack(fill="x", padx=24, pady=8)

    tk.Label(
        outer,
        text=title,
        bg=CARD,
        fg=ACCENT,
        font=(FONT, 10, "bold"),
        anchor="w",
    ).pack(fill="x", padx=16, pady=(12, 4))

    body = tk.Frame(outer, bg=CARD)
    body.pack(fill="x", padx=16, pady=(0, 14))
    return body


# ---------- Main menu ----------

def main_menu(message=""):
    clear_screen()

    center = tk.Frame(root, bg=BG)
    center.place(relx=0.5, rely=0.45, anchor="center")

    tk.Label(
        center,
        text="◉",
        bg=BG,
        fg=ACCENT,
        font=(FONT, 48),
    ).pack()

    tk.Label(
        center,
        text="GPS & IMU Localization System",
        bg=BG,
        fg=TEXT,
        font=(FONT, 24, "bold"),
    ).pack(pady=(4, 6))

    tk.Label(
        center,
        text=f"Bluetooth port  {BLUETOOTH_PORT}   ·   {BAUD} baud",
        bg=BG,
        fg=MUTED,
        font=(FONT, 11),
    ).pack(pady=(0, 28))

    make_button(center, "Start Display", start_display).pack(pady=6)
    make_button(center, "Exit", quit_app, bg=CARD, fg=TEXT).pack(pady=6)

    tk.Label(
        center,
        text=message,
        bg=BG,
        fg=RED,
        font=(FONT, 10),
        wraplength=450,
    ).pack(pady=20)


# ---------- Display screen ----------

def start_display():
    global reader, last_rx, status_label, time_src_label, sats_label
    global data_q, gps_dt, last_gps_dt

    # Reset display values
    for v in values.values():
        v.set("---")

    gps_dt = None
    last_gps_dt = 0.0

    data_q = queue.Queue()

    # Connect to HC-05 Bluetooth COM port
    reader = Reader(BLUETOOTH_PORT)
    reader.start()

    last_rx = time.time()

    clear_screen()

    # Header: title on the left, connection status on the right
    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=24, pady=(20, 6))

    tk.Label(
        header,
        text="Live Sensor Data",
        bg=BG,
        fg=TEXT,
        font=(FONT, 20, "bold"),
    ).pack(side="left")

    status_label = tk.Label(
        header,
        text=f"●  Connecting to HC-05 on {BLUETOOTH_PORT}...",
        bg=BG,
        fg=MUTED,
        font=(FONT, 10),
    )
    status_label.pack(side="right")

    # Clock card
    clock_body = make_card(root, "DATE & TIME  (CENTRAL)")

    tk.Label(
        clock_body,
        textvariable=time_var,
        bg=CARD,
        fg=TEXT,
        font=(MONO, 34, "bold"),
    ).pack()

    tk.Label(
        clock_body,
        textvariable=date_var,
        bg=CARD,
        fg=MUTED,
        font=(FONT, 12),
    ).pack()

    time_src_label = tk.Label(
        clock_body,
        textvariable=time_src_var,
        bg=CARD,
        fg=AMBER,
        font=(FONT, 9),
    )
    time_src_label.pack(pady=(6, 0))

    # GPS card: 2 x 2 grid of tiles
    gps_body = make_card(root, "GPS")
    gps_body.columnconfigure((0, 1), weight=1, uniform="gps")

    for i, (label, unit, idx) in enumerate(GPS_TILES):
        build_gps_tile(gps_body, label, unit, idx, i // 2, i % 2)

    # IMU card: rows = sensor, columns = X / Y / Z
    imu_body = make_card(root, "IMU")
    imu_body.columnconfigure(0, weight=2)
    imu_body.columnconfigure((1, 2, 3), weight=1, uniform="imu")

    for col, axis in enumerate(("X", "Y", "Z"), start=1):
        tk.Label(
            imu_body,
            text=axis,
            bg=CARD,
            fg=MUTED,
            font=(FONT, 10, "bold"),
        ).grid(row=0, column=col, pady=(0, 4))

    for r, (title, unit, cols) in enumerate(IMU_ROWS, start=1):
        tk.Label(
            imu_body,
            text=f"{title}  ({unit})",
            bg=CARD,
            fg=TEXT,
            font=(FONT, 10),
            anchor="w",
        ).grid(row=r, column=0, sticky="w", pady=6)

        for c, idx in enumerate(cols, start=1):
            tk.Label(
                imu_body,
                textvariable=values[idx],
                bg=BG,
                fg=ACCENT,
                font=(MONO, 12, "bold"),
                width=10,
                pady=5,
            ).grid(row=r, column=c, padx=4, pady=4)

    # Buttons
    buttons = tk.Frame(root, bg=BG)
    buttons.pack(pady=18)

    make_button(buttons, "End Display", end_display, width=14).pack(
        side="left", padx=8
    )
    make_button(buttons, "Exit", quit_app, bg=CARD, fg=TEXT, width=14).pack(
        side="left", padx=8
    )

    poll()


def build_gps_tile(parent, label, unit, idx, row, col):
    """One GPS value tile: small caption on top, large value below."""
    global sats_label

    tile = tk.Frame(parent, bg=BG)
    tile.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

    tk.Label(
        tile,
        text=label,
        bg=BG,
        fg=MUTED,
        font=(FONT, 8, "bold"),
        anchor="w",
    ).pack(fill="x", padx=12, pady=(8, 0))

    line = tk.Frame(tile, bg=BG)
    line.pack(fill="x", padx=12, pady=(0, 8))

    value_label = tk.Label(
        line,
        textvariable=values[idx],
        bg=BG,
        fg=TEXT,
        font=(MONO, 16, "bold"),
        anchor="w",
    )
    value_label.pack(side="left")

    if unit:
        tk.Label(
            line,
            text=" " + unit,
            bg=BG,
            fg=MUTED,
            font=(FONT, 10),
        ).pack(side="left", pady=(4, 0))

    if idx == SATS_IDX:
        sats_label = value_label


def set_status(text, color):
    status_label.config(text="●  " + text, fg=color)


def poll():
    """Updates GUI labels from incoming Bluetooth CSV data."""

    global poll_job, last_rx, gps_dt, last_gps_dt

    if reader is None:
        return

    # Runs every cycle, so the clock keeps ticking even with no data
    update_clock()

    try:
        while True:

            kind, payload = data_q.get_nowait()

            if kind == "data":

                last_rx = time.time()

                for idx, var in values.items():
                    var.set(payload[idx])

                update_sats_color(payload[SATS_IDX])

                parsed = parse_gps_datetime(payload[0], payload[1])
                if parsed is not None:
                    gps_dt = parsed
                    last_gps_dt = time.time()

                set_status(
                    f"Receiving Bluetooth data ({BLUETOOTH_PORT})", GREEN
                )

            else:
                end_display(f"Connection lost: {payload}")
                return

    except queue.Empty:
        pass

    if time.time() - last_rx > 3:
        set_status("No data received for 3 seconds", RED)

    poll_job = root.after(50, poll)


def end_display(message=""):
    global reader, poll_job

    if poll_job is not None:
        root.after_cancel(poll_job)
        poll_job = None

    if reader is not None:
        old_reader = reader
        old_reader.stop()
        old_reader.join(1.5)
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