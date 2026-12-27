"""Work out exactly where the scanner stood and which way it faced.

Each match says "this pixel is that point on the cliff". With enough of them,
only one position and direction makes all the points land on their pixels.
Finding it is called the PnP problem (Perspective-n-Point).

Usage:  python -m step5_pose.pose N1
"""

import json
import sys
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

from step1_scan.scan import Scan
from step2_cloud.cloud import load_cloud
from step3_camera.camera import FIELD_OF_VIEW, STEP, Camera, rough_camera
from step4_match.match import NEAR, WIDE, find_matches

HERE = Path(__file__).resolve().parent  # pictures and results go here

ALLOWED = 4  # a match is wrong if it lands more than this many pixels off


def flatten(pixels, width, height):
    """Turn pixels from the rotating scanner into those of a normal camera.

    OpenCV only knows normal cameras, whose picture is flat. Ours is curved
    like a panorama, so we work out where each line of sight would cross a
    flat picture one unit in front of the camera.
    """
    turned = np.radians((pixels[:, 0] - width / 2) * STEP)
    half_view = np.tan(np.radians(FIELD_OF_VIEW / 2))
    climb = (1 - 2 * pixels[:, 1] / height) * half_view
    across = np.tan(turned)
    down = -climb / np.cos(turned)  # OpenCV measures downwards
    return np.column_stack([across, down])


def solve(pixels, points, width, height):
    """Find the camera from matches. Also says which matches were good."""
    # The coordinates are millions of metres, which loses accuracy in the
    # maths, so we work relative to the middle of the points
    middle = points.mean(axis=0)
    size = 1 / np.radians(STEP)  # makes one unit about one pixel
    lens = np.diag([size, size, 1.0])

    # RANSAC: take a few matches at random, solve the camera from just those,
    # and count how many other matches agree. Repeat, and keep the camera
    # that most matches agree with. Wrong matches don't agree on anything.
    cv2.setRNGSeed(0)  # same random picks each time, so the same answer
    worked, turn, shift, good = cv2.solvePnPRansac(
        points - middle,
        flatten(pixels, width, height) * size,
        lens,
        None,
        reprojectionError=ALLOWED,
        iterationsCount=20000,
        confidence=0.9999,
    )
    if not worked:
        raise RuntimeError("No camera position fits these matches")

    # OpenCV says where the world is, seen from the camera. We want the
    # opposite: where the camera is in the world.
    rotation = cv2.Rodrigues(turn)[0]
    position = middle - (rotation.T @ shift).ravel()
    right, down, forward = rotation
    camera = Camera(position, [right, -down, forward], width, height)
    return camera, good.ravel()


def pixel_error(camera, pixels, points):
    """How far each 3D point lands from its pixel in the scan."""
    column, row, _ = camera.project(points)
    return np.hypot(column - pixels[:, 0], row - pixels[:, 1])


def find_camera(scan, cloud, camera, talk=True):
    """Match, solve, then do it again from the better position.

    The first search is wide, because the rough guess can be far off. After
    that we know more, so we can look closer.
    """
    for number, reach in enumerate([WIDE, NEAR, NEAR], start=1):
        pixels, _, points, *_ = find_matches(scan, cloud, camera, reach)
        camera, good = solve(pixels, points, scan.width, scan.height)
        error = pixel_error(camera, pixels[good], points[good])
        if talk:
            print(
                f"Round {number}: {len(good)} of {len(pixels)} matches "
                f"agree, average error {error.mean():.1f} pixels"
            )
    return camera


def save_camera(name, camera):
    facts = {
        "position": camera.position.tolist(),
        "rotation": camera.rotation.tolist(),
        "width": camera.width,
        "height": camera.height,
    }
    (HERE / f"{name}_camera.json").write_text(json.dumps(facts, indent=2))


def load_camera(name):
    facts = json.loads((HERE / f"{name}_camera.json").read_text())
    return Camera(**facts)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan = Scan(name)
    cloud = load_cloud(name)
    rough = rough_camera(name, scan.width, scan.height)
    camera = find_camera(scan, cloud, rough)
    save_camera(name, camera)

    moved = np.linalg.norm(camera.position - rough.position)
    east, north, up = camera.position
    print(
        f"The scanner stood at {east:.0f} east, {north:.0f} north, "
        f"{up:.0f} m high ({moved:.0f} m from the rough guess)"
    )

    # Draw a line from each good match to where its 3D point really lands.
    # Long lines mean the camera is wrong.
    pixels, _, points, *_ = find_matches(scan, cloud, rough, WIDE)
    pixels, points = (
        x[pixel_error(camera, pixels, points) < ALLOWED] for x in (pixels, points)
    )
    figure, axes = plt.subplots(2, 1, figsize=(13, 7.5))
    for axis, view, title in [
        (axes[0], rough, "Before: rough guess"),
        (axes[1], camera, "After: solved position"),
    ]:
        column, row, _ = view.project(points)
        error = pixel_error(view, pixels, points).mean()
        axis.imshow(scan.picture())
        axis.plot([pixels[:, 0], column], [pixels[:, 1], row], "r-", lw=1.5)
        axis.plot(pixels[:, 0], pixels[:, 1], "c.", ms=4)
        axis.set_title(f"{title}, points land {error:.1f} pixels off on average")
        axis.set_ylim(scan.height, scan.height * 0.4)
        axis.axis("off")
    figure.tight_layout()
    out = HERE / f"{name}_solved.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
