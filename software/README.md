# Software

Two parts:

| Part | Runs on | Does |
|---|---|---|
| `laptop/` | Laptop, Python | Finds the object (YOLO) and the laser dot in the webcam image, and sends the pixel error between them to the Arduino |
| `arduino/arm_controller/` | Arduino Uno or Nano | Turns the pixel error into servo steps, using the calibration, and moves the two SG90s smoothly within safe limits |

The loop repeats until the dot is within a few pixels of the object's centre. Because the camera
sees the result of every move, small calibration errors only slow it down slightly.

## Wiring

| SG90 wire | Connect to |
|---|---|
| Pan servo signal (orange) | Arduino pin 9 |
| Tilt servo signal (orange) | Arduino pin 10 |
| Both red wires | 5 V supply, at least 1 A |
| Both brown wires | Supply ground **and** Arduino GND |

Do not power two SG90s from the Arduino's 5 V pin: their current spikes reset the Arduino.

## Setup

1. **Arduino:** open `arduino/arm_controller/arm_controller.ino` in the Arduino IDE and upload it. With the arm assembled at the home pose (servos centred), the servos should hold still at power-up.
2. **Laptop:** Python 3.10 or newer.

   ```bash
   cd software/laptop
   pip install -r requirements.txt
   ```

   The first run downloads the YOLO model (`yolo11n.pt`, about 6 MB). It runs on a normal laptop CPU at about 10-20 frames per second.

## Use

Run these from `software/laptop`. Replace `COM5` with your Arduino's port (Arduino IDE > Tools > Port). In the windows, `q` quits.

1. **Laser test.** `python laser_arm.py laser-test`

   A red circle should follow the dot and nothing else. If the dot is missed, darken the image with `--exposure -7` (try -5 to -9) or lower `--min-brightness`. If lamps or red objects are picked up, raise `--min-red` or darken the image.

2. **Object test.** `python laser_arm.py detect-test --target bottle`

   Any of the 80 COCO classes works, such as `bottle`, `cup`, `cell phone`, `sports ball`, `person`. A wrong name lists the valid ones.

3. **Calibrate.** `python laser_arm.py calibrate --port COM5`

   Point the laser at a flat surface in view, with the arm at home. The arm moves each servo 60 steps each way and measures how far the dot moves, for example:

   ```
   1 pan step moves the dot 0.523 px (x -0.520, y +0.050)
   1 tilt step moves the dot 0.474 px (x +0.060, y +0.470)
   ```

   One step is 1 microsecond of servo pulse, about 0.1 degree on an SG90. The result is stored on the Arduino (EEPROM) and in `calibration.json`. Add `--mm-per-px 0.8` (measure a ruler in the image) to also see millimetres per step.

   Recalibrate if you move the camera or the arm, or change the distance to the table a lot.

4. **Track.** `python laser_arm.py track --port COM5 --target bottle`

   The laser moves to the centre of the object's box and follows it. Space pauses.

## Settings

In `arm_controller.ino`:

| Setting | Default | Meaning |
|---|---|---|
| `PAN_MIN_US`, `PAN_MAX_US` | 600, 2400 | Pan travel, about -90 to +90 degrees |
| `TILT_MIN_US`, `TILT_MAX_US` | 1220, 1780 | Tilt travel, about +/-25 degrees, so the laser never reaches the webcam. Widen the upward side once you know which direction is up |
| `GAIN` | 0.6 | Part of the error corrected per move. Lower if it overshoots, higher if it is slow |
| `MAX_STEP_US` | 80 | Largest move per command, about 8 degrees |
| `SLEW_US_PER_TICK` | 6 | Speed, about 55 degrees per second |

In `laser_arm.py track`: `--tolerance` (default 6 px) is how close counts as on target.

## Serial commands

115200 baud, one command per line; useful for testing from the Arduino Serial Monitor.

| Command | Does |
|---|---|
| `E ex ey` | Move to reduce a pixel error (target minus laser); needs calibration |
| `M dpan dtilt` | Move by a number of steps |
| `A pan tilt` | Move to pulse widths in microseconds |
| `H` | Home, both servos to 1500 |
| `K j11 j12 j21 j22` | Store the calibration (pixels per step) |
| `Q` | Report position and calibration |

Every command gets one reply starting with `OK` or `ERR`. Movement replies come after the servos arrive: `OK <pan> <tilt>`, plus `LIMIT` if a travel limit stopped the move.
