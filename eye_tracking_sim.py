import tkinter as tk
from tkinter import ttk
from datetime import datetime
import csv
import os
import math


# =========================================================
# SETTINGS
# =========================================================

TOLERANCE_MM = 1.0

# SIMULATION ONLY:
# This converts movement on screen into "mm".
# It is NOT a clinical calibration.
MM_PER_PIXEL = 0.05

MOVE_STEP = 3
UPDATE_INTERVAL_MS = 50

SCRIPT_FOLDER = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(SCRIPT_FOLDER, "eye_tracking_sim_log.csv")


# =========================================================
# SIMULATION STATE
# =========================================================

# Initial simulated head position
head_x = 350
head_y = 170

# Eye movement relative to the head
gaze_x = 0
gaze_y = 0

# Reference values
reference_head_x = None
reference_head_y = None
reference_gaze_x = None
reference_gaze_y = None

tracking_valid = True
hold_latched = True
previous_state = None


# =========================================================
# LOGGING
# =========================================================

def log_event(event, eye_mm, head_mm, tracking, beam):
    new_file = not os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as file:
        writer = csv.writer(file)

        if new_file:
            writer.writerow([
                "Timestamp",
                "Event",
                "Eye displacement (mm simulated)",
                "Head displacement (mm simulated)",
                "Tracking valid",
                "Beam command"
            ])

        writer.writerow([
            datetime.now().isoformat(timespec="milliseconds"),
            event,
            round(eye_mm, 3),
            round(head_mm, 3),
            tracking,
            beam
        ])


# =========================================================
# WINDOW
# =========================================================

root = tk.Tk()
root.title("EyeOnTarget - Eye Tracking Simulation")
root.geometry("800x760")


title = tk.Label(
    root,
    text="EyeOnTarget",
    font=("Arial", 24, "bold")
)
title.pack(pady=(15, 2))


subtitle = tk.Label(
    root,
    text="Eye Tracking + Automatic Beam Interlock POC",
    font=("Arial", 13)
)
subtitle.pack(pady=(0, 10))


# =========================================================
# SIMULATED CAMERA VIEW
# =========================================================

canvas = tk.Canvas(
    root,
    width=700,
    height=320,
    bg="white",
    highlightthickness=1,
    highlightbackground="grey"
)
canvas.pack(pady=10)


# =========================================================
# STATUS DISPLAY
# =========================================================

status_label = tk.Label(
    root,
    text="SET REFERENCE TO BEGIN",
    font=("Arial", 18, "bold"),
    width=42,
    height=2
)
status_label.pack(pady=5)


beam_label = tk.Label(
    root,
    text="SIMULATED BEAM: OFF",
    font=("Arial", 17, "bold")
)
beam_label.pack(pady=5)


measurement_label = tk.Label(
    root,
    text="Eye displacement: --    Head displacement: --",
    font=("Arial", 12)
)
measurement_label.pack(pady=5)


tracking_label = tk.Label(
    root,
    text="Tracking: VALID",
    font=("Arial", 11)
)
tracking_label.pack(pady=4)


# =========================================================
# DRAW SIMULATION
# =========================================================

def draw_scene():

    canvas.delete("all")

    # -----------------------------------------------------
    # Reference head position
    # -----------------------------------------------------

    if reference_head_x is not None:

        canvas.create_oval(
            reference_head_x - 100,
            reference_head_y - 120,
            reference_head_x + 100,
            reference_head_y + 120,
            outline="light grey",
            dash=(5, 5),
            width=2
        )

        canvas.create_text(
            reference_head_x,
            20,
            text="Reference head position",
            fill="grey"
        )


    # -----------------------------------------------------
    # Simulated head
    # -----------------------------------------------------

    canvas.create_oval(
        head_x - 100,
        head_y - 120,
        head_x + 100,
        head_y + 120,
        outline="black",
        width=2
    )


    # -----------------------------------------------------
    # Eye
    # -----------------------------------------------------

    eye_center_x = head_x
    eye_center_y = head_y - 20

    canvas.create_oval(
        eye_center_x - 65,
        eye_center_y - 30,
        eye_center_x + 65,
        eye_center_y + 30,
        outline="black",
        width=2
    )


    # -----------------------------------------------------
    # Pupil
    # -----------------------------------------------------

    pupil_x = eye_center_x + gaze_x
    pupil_y = eye_center_y + gaze_y

    if tracking_valid:

        canvas.create_oval(
            pupil_x - 12,
            pupil_y - 12,
            pupil_x + 12,
            pupil_y + 12,
            fill="black"
        )

    else:

        # Closed eye / blink
        canvas.create_line(
            eye_center_x - 60,
            eye_center_y,
            eye_center_x + 60,
            eye_center_y,
            width=4
        )


    # -----------------------------------------------------
    # Head reference marker
    # -----------------------------------------------------

    canvas.create_rectangle(
        head_x - 5,
        head_y - 110,
        head_x + 5,
        head_y - 100,
        fill="blue"
    )


    # Instructions
    canvas.create_text(
        350,
        300,
        text="Arrow keys = gaze   |   W A S D = head   |   B = blink",
        font=("Arial", 11)
    )


# =========================================================
# REFERENCE CALIBRATION
# =========================================================

def set_reference():

    global reference_head_x
    global reference_head_y
    global reference_gaze_x
    global reference_gaze_y
    global hold_latched

    if not tracking_valid:
        return

    reference_head_x = head_x
    reference_head_y = head_y

    reference_gaze_x = gaze_x
    reference_gaze_y = gaze_y

    hold_latched = False

    print("Reference position set.")


# =========================================================
# CALCULATE MOVEMENT
# =========================================================

def calculate_displacements():

    if reference_head_x is None:
        return 0, 0


    # Eye movement RELATIVE TO HEAD
    gaze_dx = gaze_x - reference_gaze_x
    gaze_dy = gaze_y - reference_gaze_y

    gaze_pixels = math.sqrt(
        gaze_dx ** 2 + gaze_dy ** 2
    )

    eye_mm = gaze_pixels * MM_PER_PIXEL


    # Head movement
    head_dx = head_x - reference_head_x
    head_dy = head_y - reference_head_y

    head_pixels = math.sqrt(
        head_dx ** 2 + head_dy ** 2
    )

    head_mm = head_pixels * MM_PER_PIXEL


    return eye_mm, head_mm


# =========================================================
# CLINICIAN RESET
# =========================================================

def clinician_reset():

    global hold_latched

    if reference_head_x is None:
        return

    eye_mm, head_mm = calculate_displacements()

    if (
        tracking_valid
        and eye_mm <= TOLERANCE_MM
        and head_mm <= TOLERANCE_MM
    ):

        hold_latched = False

        log_event(
            "Clinician reset",
            eye_mm,
            head_mm,
            True,
            "ALLOW"
        )


# =========================================================
# BLINK SIMULATION
# =========================================================

def restore_tracking():

    global tracking_valid

    tracking_valid = True


def simulate_blink():

    global tracking_valid

    tracking_valid = False

    # Blink lasts 0.7 seconds
    root.after(
        700,
        restore_tracking
    )


# =========================================================
# KEYBOARD MOVEMENT
# =========================================================

def key_pressed(event):

    global gaze_x
    global gaze_y
    global head_x
    global head_y


    # -----------------------------------------------------
    # EYE / GAZE MOVEMENT
    # -----------------------------------------------------

    if event.keysym == "Left":
        gaze_x -= MOVE_STEP

    elif event.keysym == "Right":
        gaze_x += MOVE_STEP

    elif event.keysym == "Up":
        gaze_y -= MOVE_STEP

    elif event.keysym == "Down":
        gaze_y += MOVE_STEP


    # Keep pupil inside approximate eye region
    gaze_x = max(-50, min(50, gaze_x))
    gaze_y = max(-20, min(20, gaze_y))


    # -----------------------------------------------------
    # HEAD MOVEMENT
    # -----------------------------------------------------

    if event.keysym.lower() == "a":
        head_x -= MOVE_STEP

    elif event.keysym.lower() == "d":
        head_x += MOVE_STEP

    elif event.keysym.lower() == "w":
        head_y -= MOVE_STEP

    elif event.keysym.lower() == "s":
        head_y += MOVE_STEP


    # -----------------------------------------------------
    # BLINK
    # -----------------------------------------------------

    elif event.keysym.lower() == "b":
        simulate_blink()


root.bind("<KeyPress>", key_pressed)


# =========================================================
# BUTTONS
# =========================================================

button_frame = tk.Frame(root)
button_frame.pack(pady=10)


set_reference_button = ttk.Button(
    button_frame,
    text="Set Reference Position",
    command=set_reference
)
set_reference_button.grid(
    row=0,
    column=0,
    padx=8
)


reset_button = ttk.Button(
    button_frame,
    text="Clinician Reset",
    command=clinician_reset
)
reset_button.grid(
    row=0,
    column=1,
    padx=8
)


blink_button = ttk.Button(
    button_frame,
    text="Simulate Blink",
    command=simulate_blink
)
blink_button.grid(
    row=0,
    column=2,
    padx=8
)


# =========================================================
# DECISION LOGIC
# =========================================================

def evaluate_system():

    global hold_latched
    global previous_state


    draw_scene()


    # -----------------------------------------------------
    # NO REFERENCE
    # -----------------------------------------------------

    if reference_head_x is None:

        state = "REFERENCE NOT SET"
        beam = "HOLD"

        status_label.config(
            text="SET REFERENCE TO BEGIN",
            bg="light grey"
        )

        beam_label.config(
            text="SIMULATED BEAM: OFF"
        )

        measurement_label.config(
            text="Eye displacement: --    Head displacement: --"
        )


    else:

        eye_mm, head_mm = calculate_displacements()

        measurement_label.config(
            text=(
                f"Eye displacement: {eye_mm:.2f} mm   "
                f"Head displacement: {head_mm:.2f} mm"
            )
        )


        # -------------------------------------------------
        # TRACKING LOST
        # -------------------------------------------------

        if not tracking_valid:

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


        # -------------------------------------------------
        # OUT OF POSITION
        # -------------------------------------------------

        elif (
            eye_mm > TOLERANCE_MM
            or head_mm > TOLERANCE_MM
        ):

            hold_latched = True

            if (
                eye_mm > TOLERANCE_MM
                and head_mm > TOLERANCE_MM
            ):
                state = "EYE + HEAD OUT OF POSITION"

            elif eye_mm > TOLERANCE_MM:
                state = "EYE OUT OF POSITION"

            else:
                state = "HEAD OUT OF POSITION"


            beam = "HOLD"

            status_label.config(
                text=state,
                bg="#e06666"
            )

            beam_label.config(
                text="SIMULATED BEAM: OFF"
            )


        # -------------------------------------------------
        # POSITION RESTORED BUT RESET REQUIRED
        # -------------------------------------------------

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


        # -------------------------------------------------
        # SAFE
        # -------------------------------------------------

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
    # TRACKING DISPLAY
    # -----------------------------------------------------

    if tracking_valid:

        tracking_label.config(
            text="Tracking: VALID"
        )

    else:

        tracking_label.config(
            text="Tracking: INVALID"
        )


    # -----------------------------------------------------
    # LOG STATE CHANGES
    # -----------------------------------------------------

    if state != previous_state:

        if reference_head_x is not None:
            eye_mm, head_mm = calculate_displacements()
        else:
            eye_mm = 0
            head_mm = 0

        log_event(
            state,
            eye_mm,
            head_mm,
            tracking_valid,
            beam
        )

        if state in [
            "TRACKING LOST",
            "EYE OUT OF POSITION",
            "HEAD OUT OF POSITION",
            "EYE + HEAD OUT OF POSITION"
        ]:
            root.bell()

        previous_state = state


    root.after(
        UPDATE_INTERVAL_MS,
        evaluate_system
    )


# =========================================================
# START PROGRAM
# =========================================================

evaluate_system()

root.mainloop()