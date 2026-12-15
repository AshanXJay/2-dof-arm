"""Measures how far the laser dot moves in the image for one step of each servo."""
import json
import time

import numpy as np

from laser import find_laser


def measure_dot(camera, settings, samples=5):
    """Median laser position over a few fresh frames, or None if the dot is not seen."""
    points = []
    for i in range(samples):
        p = find_laser(camera.read(fresh=(i == 0)), settings)
        if p is not None:
            points.append(p)
    if len(points) < (samples + 1) // 2:
        return None
    return np.median(np.array(points), axis=0)


def jacobian_from_moves(moves):
    """moves: list of (d_pan, d_tilt, dx, dy) - servo steps and the dot movement they caused.
    Returns the 2 x 2 matrix J of pixels per step, fitted by least squares."""
    steps = np.array([[m[0], m[1]] for m in moves], dtype=float)
    pixels = np.array([[m[2], m[3]] for m in moves], dtype=float)
    solution, *_ = np.linalg.lstsq(steps, pixels, rcond=None)
    return solution.T  # rows: dx, dy; columns: pan, tilt


def calibrate(link, camera, settings, step=60, settle=0.3, log=print):
    """Jogs each servo both ways by `step` steps from home and measures the dot each time."""
    link.home()
    time.sleep(settle)
    moves = []
    for d_pan, d_tilt in ((step, 0), (-step, 0), (0, step), (0, -step)):
        start = measure_dot(camera, settings)
        link.jog(d_pan, d_tilt)
        time.sleep(settle)
        end = measure_dot(camera, settings)
        link.jog(-d_pan, -d_tilt)
        time.sleep(settle)
        if start is None or end is None:
            raise RuntimeError("laser dot not found while moving pan %+d, tilt %+d steps; "
                               "check it is on, in view, and found by the laser-test mode"
                               % (d_pan, d_tilt))
        dx, dy = end - start
        log("  pan %+4d, tilt %+4d steps -> dot moved %+6.1f px, %+6.1f px" % (d_pan, d_tilt, dx, dy))
        moves.append((d_pan, d_tilt, dx, dy))
    j = jacobian_from_moves(moves)
    if abs(np.linalg.det(j)) < 1e-6:
        raise RuntimeError("pan and tilt move the dot along the same line; check the servos")
    return j


def describe(j, mm_per_px=None):
    lines = []
    for name, col in (("pan", 0), ("tilt", 1)):
        dx, dy = j[0][col], j[1][col]
        size = float(np.hypot(dx, dy))
        text = "1 %s step moves the dot %.3f px (x %+.3f, y %+.3f)" % (name, size, dx, dy)
        if mm_per_px:
            text += ", about %.2f mm" % (size * mm_per_px)
        lines.append(text)
    return "\n".join(lines)


def save(j, path):
    with open(path, "w") as f:
        json.dump({"pixels_per_step": [[float(v) for v in row] for row in j]}, f, indent=2)


def load(path):
    with open(path) as f:
        return np.array(json.load(f)["pixels_per_step"])
