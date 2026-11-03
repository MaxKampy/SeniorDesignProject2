import tkinter as tk

# Create window
root = tk.Tk()
root.title("GPS & IMU Display")
root.geometry("600x650")

# Main menu
def main_menu():
    for widget in root.winfo_children():
        widget.destroy()

    tk.Label(root, text="GPS & IMU Localization System",
             font=("Arial", 18)).pack(pady=30)

    tk.Button(root, text="Start Display",
              command=start_display).pack(pady=10)

    tk.Button(root, text="Exit",
              command=root.destroy).pack(pady=10)


# Display screen
def start_display():
    for widget in root.winfo_children():
        widget.destroy()

    tk.Label(root, text="Live Sensor Data",
             font=("Arial", 18)).pack(pady=20)

    # GPS Section
    tk.Label(root, text="GPS Data",
             font=("Arial", 15, "bold")).pack(pady=10)

    gps = [
        "Latitude (°)",
        "Longitude (°)",
        "Elevation (m)",
        "Locked Satellites"
    ]

    for item in gps:
        tk.Label(root, text=item + ": XXX").pack(pady=3)

    # IMU Section
    tk.Label(root, text="IMU Data",
             font=("Arial", 15, "bold")).pack(pady=15)

    imu = [
        "Angular Velocity X (rad/s)",
        "Angular Velocity Y (rad/s)",
        "Angular Velocity Z (rad/s)",
        "Acceleration X (m/s²)",
        "Acceleration Y (m/s²)",
        "Acceleration Z (m/s²)",
        "Magnetic Field X (µT)",
        "Magnetic Field Y (µT)",
        "Magnetic Field Z (µT)"
    ]

    for item in imu:
        tk.Label(root, text=item + ": XXX").pack(pady=3)

    # Buttons
    tk.Button(root, text="End Display",
              command=main_menu).pack(pady=15)

    tk.Button(root, text="Exit",
              command=root.destroy).pack(pady=5)


# Run GUI
main_menu()
root.mainloop()