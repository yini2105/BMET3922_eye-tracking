import tkinter as tk
from tkinter import ttk
from datetime import datetime
import csv
import os


# ---------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------

TOLERANCE_MM = 1.0
UPDATE_INTERVAL_MS = 100

LOG_FILE = "alarm_log.csv"


# ---------------------------------------------------------
# LOGGING
# ---------------------------------------------------------

def log_event(event, eye, head, tracking, beam):
    new_file = not os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as file:
        writer = csv.writer(file)

        if new_file:
            writer.writerow([
                "Timestamp",
                "Event",
                "Eye displacement (mm)",
                "Head displacement (mm)",
                "Tracking valid",
                "Beam command"
            ])

        writer.writerow([
            datetime.now().isoformat(timespec="milliseconds"),
            event,
            round(eye, 2),
            round(head, 2),
            tracking,
            beam
        ])


# ---------------------------------------------------------
# APP SETUP
# ---------------------------------------------------------

root = tk.Tk()
root.title("EyeOnTarget - Alarm POC")
root.geometry("620x620")

eye_displacement = tk.DoubleVar(value=0.0)
head_displacement = tk.DoubleVar(value=0.0)
tracking_valid = tk.BooleanVar(value=True)

hold_latched = False
previous_state = None


# ---------------------------------------------------------
# DISPLAY
# ---------------------------------------------------------

title = tk.Label(
    root,
    text="EyeOnTarget",
    font=("Arial", 24, "bold")
)
title.pack(pady=(20, 5))


subtitle = tk.Label(
    root,
    text="Real-Time Monitoring & Simulated Beam Interlock",
    font=("Arial", 13)
)
subtitle.pack(pady=(0, 20))


status_label = tk.Label(
    root,
    text="INITIALISING",
    font=("Arial", 20, "bold"),
    width=35,
    height=2
)
status_label.pack(pady=10)


beam_label = tk.Label(
    root,
    text="SIMULATED BEAM: OFF",
    font=("Arial", 18, "bold")
)
beam_label.pack(pady=10)


# ---------------------------------------------------------
# EYE MOVEMENT
# ---------------------------------------------------------

tk.Label(
    root,
    text="Simulated eye displacement (mm)"
).pack()

eye_slider = ttk.Scale(
    root,
    from_=0,
    to=2.0,
    variable=eye_displacement,
    orient="horizontal",
    length=400
)
eye_slider.pack(pady=5)


eye_value = tk.Label(root, text="0.00 mm")
eye_value.pack(pady=(0, 15))


# ---------------------------------------------------------
# HEAD MOVEMENT
# ---------------------------------------------------------

tk.Label(
    root,
    text="Simulated head displacement (mm)"
).pack()

head_slider = ttk.Scale(
    root,
    from_=0,
    to=2.0,
    variable=head_displacement,
    orient="horizontal",
    length=400
)
head_slider.pack(pady=5)


head_value = tk.Label(root, text="0.00 mm")
head_value.pack(pady=(0, 15))


# ---------------------------------------------------------
# TRACKING
# ---------------------------------------------------------

tracking_checkbox = ttk.Checkbutton(
    root,
    text="Tracking valid",
    variable=tracking_valid
)
tracking_checkbox.pack(pady=10)


# ---------------------------------------------------------
# RESET
# ---------------------------------------------------------

def clinician_reset():
    global hold_latched

    eye = eye_displacement.get()
    head = head_displacement.get()

    if (
        tracking_valid.get()
        and eye <= TOLERANCE_MM
        and head <= TOLERANCE_MM
    ):
        hold_latched = False

        log_event(
            "Clinician reset",
            eye,
            head,
            True,
            "ALLOW"
        )


reset_button = ttk.Button(
    root,
    text="Clinician Reset",
    command=clinician_reset
)

reset_button.pack(pady=10)


# ---------------------------------------------------------
# SIMULATE BLINK
# ---------------------------------------------------------

def restore_tracking():
    tracking_valid.set(True)


def simulate_blink():
    tracking_valid.set(False)

    # Eye becomes trackable again after 0.7 seconds,
    # but beam remains latched OFF until clinician reset.
    root.after(700, restore_tracking)


blink_button = ttk.Button(
    root,
    text="Simulate Blink / Tracking Loss",
    command=simulate_blink
)

blink_button.pack(pady=5)


# ---------------------------------------------------------
# DECISION LOGIC
# ---------------------------------------------------------

def evaluate_system():

    global hold_latched
    global previous_state

    eye = eye_displacement.get()
    head = head_displacement.get()
    tracking = tracking_valid.get()

    eye_value.config(text=f"{eye:.2f} mm")
    head_value.config(text=f"{head:.2f} mm")


    # -----------------------------------------------------
    # TRACKING LOST
    # -----------------------------------------------------

    if not tracking:

        state = "TRACKING LOST"
        beam = "HOLD"

        hold_latched = True

        status_label.config(
            text="TRACKING LOST",
            bg="#f4b183"
        )

        beam_label.config(
            text="SIMULATED BEAM: OFF"
        )


    # -----------------------------------------------------
    # OUT OF POSITION
    # -----------------------------------------------------

    elif eye > TOLERANCE_MM or head > TOLERANCE_MM:

        state = "OUT OF POSITION"
        beam = "HOLD"

        hold_latched = True

        status_label.config(
            text="OUT OF POSITION",
            bg="#e06666"
        )

        beam_label.config(
            text="SIMULATED BEAM: OFF"
        )


    # -----------------------------------------------------
    # POSITION SAFE BUT BEAM STILL LATCHED OFF
    # -----------------------------------------------------

    elif hold_latched:

        state = "RESET REQUIRED"
        beam = "HOLD"

        status_label.config(
            text="POSITION RESTORED\nCLINICIAN RESET REQUIRED",
            bg="#ffd966"
        )

        beam_label.config(
            text="SIMULATED BEAM: OFF"
        )


    # -----------------------------------------------------
    # SAFE
    # -----------------------------------------------------

    else:

        state = "IN POSITION"
        beam = "ALLOW"

        status_label.config(
            text="IN POSITION",
            bg="#93c47d"
        )

        beam_label.config(
            text="SIMULATED BEAM: ON"
        )


    # -----------------------------------------------------
    # ALARM + EVENT LOGGING
    # -----------------------------------------------------

    if state != previous_state:

        log_event(
            state,
            eye,
            head,
            tracking,
            beam
        )

        # Audible alarm when entering unsafe state
        if state in ["TRACKING LOST", "OUT OF POSITION"]:
            root.bell()

        previous_state = state


    root.after(
        UPDATE_INTERVAL_MS,
        evaluate_system
    )


# ---------------------------------------------------------
# START
# ---------------------------------------------------------

evaluate_system()

root.mainloop()