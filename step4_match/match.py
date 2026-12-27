"""Find the same spots in the real scan and in the drawing of the 3D model.

Each match links a pixel in the scan to a point in 3D space. Those links are
what we need to work out exactly where the scanner stood.

Usage:  python -m step4_match.match N1
"""

import sys
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.distance import cdist

from step1_scan.scan import Scan
from step2_cloud.cloud import load_cloud
from step3_camera.camera import rough_camera

HERE = Path(__file__).resolve().parent  # pictures and results go here

RATIO = 0.7  # how much better the best match must be than the second best
WIDE = 60  # how far to search, in pixels, when we only have the rough guess
NEAR = 25  # how far to search once the camera is nearly right


def boost(layer):
    """Bring out detail in dark and bright areas alike."""
    return cv2.createCLAHE(clipLimit=3, tileGridSize=(8, 8)).apply(layer)


def away_from_edges(area, by=4):
    """Shrink an area so we don't match the outline of the cliff, which
    depends on where the authors cut the picture, not on the rock."""
    area = area.astype(np.uint8)
    area = cv2.morphologyEx(area, cv2.MORPH_CLOSE, np.ones((5, 5)))  # fill gaps
    return cv2.erode(area, np.ones((2 * by + 1, 2 * by + 1)))


def find_matches(scan, cloud, camera, reach=NEAR):
    """Return matching (column, row) pixels in the scan, (column, row)
    pixels in the drawing, and the 3D points they belong to.

    The drawing already nearly lines up with the scan, so the right match can't
    be far away. We only look within `reach` pixels of each spot. With fewer
    wrong candidates, more spots have one clear winner.
    """
    real = scan.picture()
    drawn, seen = camera.render(cloud.xyz, cloud.rgb, size=2)
    drawn = cv2.medianBlur(drawn, 3)  # removes speckles
    real_area = away_from_edges(real.max(axis=2) > 0)
    drawn_area = away_from_edges(seen >= 0)

    sift = cv2.SIFT_create(contrastThreshold=0.01)
    in_scan, in_drawing, in_3d = [], [], []
    for colour in range(3):  # red, green, blue
        # SIFT finds spots that stand out, and describes the pattern around
        # each one with 128 numbers that survive changes in size and light
        spots_a, patterns_a = sift.detectAndCompute(
            boost(real[:, :, colour]), real_area
        )
        spots_b, patterns_b = sift.detectAndCompute(
            boost(drawn[:, :, colour]), drawn_area
        )

        # A table that says, for every pair of spots, if they are close enough
        places_a = np.array([spot.pt for spot in spots_a])
        places_b = np.array([spot.pt for spot in spots_b])
        nearby = (cdist(places_a, places_b) < reach).astype(np.uint8)

        # For each spot in the scan, find the two most similar nearby spots in
        # the drawing. Keep it only if the best is clearly better than the
        # runner-up. If two spots look alike, we can't tell which is right.
        for pair in cv2.BFMatcher().knnMatch(patterns_a, patterns_b, k=2, mask=nearby):
            if len(pair) < 2:
                continue  # nothing to compare the best one with
            best, second = pair
            if best.distance < RATIO * second.distance:
                a = spots_a[best.queryIdx].pt
                b = spots_b[best.trainIdx].pt
                point = seen[int(b[1]), int(b[0])]
                if point >= 0:
                    in_scan.append(a)
                    in_drawing.append(b)
                    in_3d.append(cloud.xyz[point])
    return np.array(in_scan), np.array(in_drawing), np.array(in_3d), real, drawn


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan = Scan(name)
    cloud = load_cloud(name)
    camera = rough_camera(name, scan.width, scan.height)
    a, b, _, real, drawn = find_matches(scan, cloud, camera, WIDE)
    gap = np.hypot(*(a - b).T)
    print(f"{name}: {len(a)} matches")
    print(f"Typical gap between the two pictures: {np.median(gap):.0f} pixels")

    # Put one picture above the other and join the matches with lines
    figure, axis = plt.subplots(figsize=(12, 9))
    axis.imshow(np.vstack([real, drawn]))
    for (x1, y1), (x2, y2) in zip(a, b):
        axis.plot([x1, x2], [y1, y2 + scan.height], lw=0.6)
    axis.set_title(
        f"{len(a)} spots found in both the scan (top) and the 3D model (bottom)"
    )
    axis.axis("off")
    figure.tight_layout()
    out = HERE / f"{name}_matches.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
