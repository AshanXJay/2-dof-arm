"""Webcam access for the Logitech C270."""
import sys

import cv2


class Camera:
    def __init__(self, index=0, width=640, height=480, exposure=None):
        # DirectShow on Windows opens the C270 quickly and allows manual exposure
        backend = cv2.CAP_DSHOW if sys.platform.startswith("win") else cv2.CAP_ANY
        self.cap = cv2.VideoCapture(index, backend)
        if not self.cap.isOpened():
            raise RuntimeError("cannot open camera %d" % index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if exposure is not None:
            # A darker image makes the laser dot stand out. On Windows the value is a
            # power of two in seconds, e.g. -7 is about 1/128 s.
            self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
            self.cap.set(cv2.CAP_PROP_EXPOSURE, exposure)

    def read(self, fresh=False):
        """Returns the next frame. fresh=True drops buffered frames first, so the image is
        taken after the arm has stopped moving."""
        if fresh:
            for _ in range(2):
                self.cap.grab()
        ok, frame = self.cap.read()
        if not ok:
            raise RuntimeError("camera read failed")
        return frame

    def close(self):
        self.cap.release()
