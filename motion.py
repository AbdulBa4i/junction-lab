"""Report moving regions in a fixed-camera clip without exporting frames."""
import argparse
import csv
import sys

import cv2


def count_regions(mask, minimum):
    clean = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5)))
    contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return sum(cv2.contourArea(c) >= minimum for c in contours)


def measure(path, warmup, minimum):
    cap = cv2.VideoCapture(path)
    detector = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=25, detectShadows=False)
    try:
        index = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            mask = detector.apply(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
            if index >= warmup:
                yield index, count_regions(mask, minimum)
            index += 1
        if index <= warmup:
            raise ValueError("No readable frames after warmup")
    finally:
        cap.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--warmup", type=int, default=30)
    parser.add_argument("--min-area", type=int, default=500)
    args = parser.parse_args()
    if args.warmup < 0 or args.min_area < 1:
        parser.error("Use a nonnegative warmup and a positive area")
    output = csv.writer(sys.stdout)
    output.writerow(["frame", "moving_regions"])
    try:
        output.writerows(measure(args.video, args.warmup, args.min_area))
    except ValueError as error:
        parser.error(str(error))
