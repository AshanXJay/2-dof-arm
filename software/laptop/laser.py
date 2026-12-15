"""Finds the red laser dot in a camera frame.

A red laser dot usually looks like an over-exposed, nearly white core with a red halo. Plain
"bright and red" thresholds also pick up red objects and lamps, so each bright blob is scored
by how red the ring around it is, and the best blob wins.
"""
from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class LaserSettings:
    min_brightness: int = 200   # 0-255, brightness of the dot's core
    min_red_excess: int = 30    # red minus max(green, blue) needed in the halo
    min_area: int = 2           # pixels
    max_area: int = 600         # pixels; bigger bright patches are lamps or reflections
    ring: int = 4               # halo width in pixels


def find_laser(frame_bgr, settings=None, previous=None):
    """Returns (x, y) of the laser dot in pixels, or None."""
    s = settings or LaserSettings()
    frame = frame_bgr.astype(np.int16)
    b, g, r = frame[:, :, 0], frame[:, :, 1], frame[:, :, 2]
    brightness = frame.max(axis=2)
    red_excess = r - np.maximum(g, b)

    core = (brightness >= s.min_brightness).astype(np.uint8)
    count, labels, stats, centroids = cv2.connectedComponentsWithStats(core, connectivity=8)
    kernel = np.ones((2 * s.ring + 1, 2 * s.ring + 1), np.uint8)
    best, best_score = None, 0.0
    for i in range(1, count):
        area = stats[i, cv2.CC_STAT_AREA]
        if area < s.min_area or area > s.max_area:
            continue
        x, y, w, h = stats[i, :4]
        pad = s.ring + 1
        y0, y1 = max(y - pad, 0), min(y + h + pad, core.shape[0])
        x0, x1 = max(x - pad, 0), min(x + w + pad, core.shape[1])
        blob = (labels[y0:y1, x0:x1] == i).astype(np.uint8)
        ring = cv2.dilate(blob, kernel) - blob
        if not ring.any():
            continue
        halo = red_excess[y0:y1, x0:x1][ring > 0]
        core_red = red_excess[y0:y1, x0:x1][blob > 0]
        # The halo or the core (if not saturated to white) must be clearly red
        redness = max(float(np.percentile(halo, 75)), float(np.median(core_red)))
        if redness < s.min_red_excess:
            continue
        score = redness * np.sqrt(area)
        if previous is not None:
            dist = np.hypot(centroids[i][0] - previous[0], centroids[i][1] - previous[1])
            score /= 1.0 + dist / 100.0  # prefer the blob near where the dot was
        if score > best_score:
            best, best_score = (float(centroids[i][0]), float(centroids[i][1])), score
    return best
