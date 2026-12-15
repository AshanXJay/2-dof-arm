"""Points the laser at the centre of a detected object.

  python laser_arm.py laser-test                      check the laser dot is found
  python laser_arm.py detect-test --target bottle     check the object is found
  python laser_arm.py calibrate --port COM5           measure pixels per servo step
  python laser_arm.py track --port COM5 --target bottle

In the windows: q quits, space pauses tracking.
"""
import argparse
import time

import cv2
import numpy as np

import calibration
from camera import Camera
from laser import LaserSettings, find_laser

GREEN, RED, YELLOW, WHITE = (0, 200, 0), (0, 0, 255), (0, 220, 220), (255, 255, 255)


def draw_laser(frame, dot):
    if dot is not None:
        x, y = int(dot[0]), int(dot[1])
        cv2.circle(frame, (x, y), 10, RED, 2)
        cv2.putText(frame, "laser", (x + 12, y - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, RED, 1)


def draw_box(frame, box, label):
    if box is not None:
        x1, y1, x2, y2, conf = box
        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), GREEN, 2)
        cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
        cv2.drawMarker(frame, (cx, cy), GREEN, cv2.MARKER_CROSS, 16, 2)
        cv2.putText(frame, "%s %.2f" % (label, conf), (int(x1), int(y1) - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, GREEN, 1)


def status_text(frame, text, color=WHITE):
    cv2.putText(frame, text, (8, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)


def key_pressed():
    return cv2.waitKey(1) & 0xFF


def laser_settings(args):
    return LaserSettings(min_brightness=args.min_brightness, min_red_excess=args.min_red)


def cmd_laser_test(args):
    cam = Camera(args.camera, exposure=args.exposure)
    settings, dot = laser_settings(args), None
    try:
        while True:
            frame = cam.read()
            dot = find_laser(frame, settings, dot)
            draw_laser(frame, dot)
            status_text(frame, "laser at %.0f, %.0f" % dot if dot else "no laser dot found",
                        GREEN if dot else RED)
            cv2.imshow("laser test", frame)
            if key_pressed() == ord("q"):
                break
    finally:
        cam.close()
        cv2.destroyAllWindows()


def cmd_detect_test(args):
    from detector import ObjectDetector

    cam = Camera(args.camera, exposure=args.exposure)
    detector = ObjectDetector(args.target, args.model, args.confidence)
    try:
        while True:
            frame = cam.read()
            box = detector.find(frame)
            draw_box(frame, box, args.target)
            status_text(frame, "found" if box else "no %s found" % args.target, GREEN if box else RED)
            cv2.imshow("detect test", frame)
            if key_pressed() == ord("q"):
                break
    finally:
        cam.close()
        cv2.destroyAllWindows()


def cmd_calibrate(args):
    from link import ArmLink

    cam = Camera(args.camera, exposure=args.exposure)
    link = ArmLink(args.port)
    try:
        print("Calibrating: keep the laser on and the dot on a flat surface in view.")
        j = calibration.calibrate(link, cam, laser_settings(args), step=args.step)
        print(calibration.describe(j, args.mm_per_px))
        print(link.set_calibration(j))
        calibration.save(j, args.calibration)
        print("Saved to the Arduino and to %s" % args.calibration)
    finally:
        link.close()
        cam.close()


def cmd_track(args):
    from detector import ObjectDetector
    from link import ArmLink

    cam = Camera(args.camera, exposure=args.exposure)
    detector = ObjectDetector(args.target, args.model, args.confidence)
    link = ArmLink(args.port)
    settings, dot, paused = laser_settings(args), None, False
    print(link.status())
    try:
        while True:
            frame = cam.read(fresh=True)
            box = detector.find(frame)
            dot = find_laser(frame, settings, dot)
            draw_box(frame, box, args.target)
            draw_laser(frame, dot)
            if paused:
                status_text(frame, "paused (space to resume)", YELLOW)
            elif box is None or dot is None:
                status_text(frame, "waiting for %s" % ("object" if box is None else "laser dot"), YELLOW)
            else:
                target = np.array([(box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0])
                error = target - np.array(dot)
                cv2.line(frame, (int(dot[0]), int(dot[1])), (int(target[0]), int(target[1])), YELLOW, 1)
                if np.hypot(*error) <= args.tolerance:
                    status_text(frame, "on target (error %.0f px)" % np.hypot(*error), GREEN)
                else:
                    pan, tilt, limit = link.error(error[0], error[1])
                    status_text(frame, "error %+.0f, %+.0f px  servo %d, %d%s" % (
                        error[0], error[1], pan, tilt, "  LIMIT" if limit else ""), RED if limit else WHITE)
            cv2.imshow("laser arm", frame)
            key = key_pressed()
            if key == ord("q"):
                break
            if key == ord(" "):
                paused = not paused
    finally:
        link.close()
        cam.close()
        cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)

    def common(p, needs_port=False, needs_target=False):
        p.add_argument("--camera", type=int, default=0, help="camera index (default 0)")
        p.add_argument("--exposure", type=float, default=None,
                       help="manual exposure, e.g. -7 on Windows; darker makes the dot easier to find")
        p.add_argument("--min-brightness", type=int, default=200, help="laser core brightness, 0-255")
        p.add_argument("--min-red", type=int, default=30, help="how red the dot's halo must be")
        if needs_port:
            p.add_argument("--port", required=True, help="Arduino serial port, e.g. COM5")
            p.add_argument("--calibration", default="calibration.json", help="where to save the calibration")
        if needs_target:
            p.add_argument("--target", required=True, help="object class name, e.g. bottle, cup, person")
            p.add_argument("--model", default="yolo11n.pt", help="YOLO model file")
            p.add_argument("--confidence", type=float, default=0.4)

    common(sub.add_parser("laser-test", help="show the laser dot detection"))
    common(sub.add_parser("detect-test", help="show the object detection"), needs_target=True)
    p = sub.add_parser("calibrate", help="measure pixels per servo step and store it on the Arduino")
    common(p, needs_port=True)
    p.add_argument("--step", type=int, default=60, help="servo steps per test move (default 60)")
    p.add_argument("--mm-per-px", type=float, default=None,
                   help="optional scale on the target surface, to also report mm per step")
    p = sub.add_parser("track", help="point the laser at the object's centre")
    common(p, needs_port=True, needs_target=True)
    p.add_argument("--tolerance", type=float, default=6.0, help="stop when this close, in pixels")

    args = parser.parse_args()
    {"laser-test": cmd_laser_test, "detect-test": cmd_detect_test,
     "calibrate": cmd_calibrate, "track": cmd_track}[args.mode](args)


if __name__ == "__main__":
    main()
