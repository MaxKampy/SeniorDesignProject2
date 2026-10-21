import tkinter as tk

# Create window
root = tk.Tk()
root.title("GPS & IMU Display")
root.geometry("600x500")

# Functions
def start_display():
    print("Start Display")

def end_display():
    print("End Display")

# Title
tk.Label(root, text="GPS & IMU Localization System",
         font=("Arial", 18)).pack(pady=20)

# Buttons
tk.Button(root, text="Start Display",
          command=start_display).pack(pady=10)

tk.Button(root, text="End Display",
          command=end_display).pack(pady=10)

tk.Button(root, text="Exit",
          command=root.destroy).pack(pady=10)

# Run GUI
root.mainloop()