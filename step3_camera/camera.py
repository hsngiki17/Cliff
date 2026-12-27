"""A model of the scanner: where does a 3D point land in the picture?

The scanner stands on a tripod and turns slowly, taking one thin column of
pixels at a time. So a column in the picture means "how far had it turned",
and a row means "how far up or down", as in a normal camera.

Usage:  python -m step3_camera.camera N1
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from step2_cloud.cloud import ROUGH_POSITION, load_cloud
from step1_scan.scan import Scan

HERE = Path(__file__).resolve().parent  # pictures and results go here

FIELD_OF_VIEW = 32.3  # degrees from the bottom row to the top row
STEP = 0.084  # degrees the scanner turns between two columns

# Which way it was facing: compass bearing, and tilt up (+) or down (-).
# Like the positions, these are rough guesses from the authors.
ROUGH_DIRECTION = {
    "N1": (240, -5),
    "N2": (314, 0),
    "M1": (80, 0),
    "M2": (345, 0),
    "M3": (20, 0),
    "M4": (150, 0),
}


def facing(bearing, tilt):
    """Build the 3 x 3 table that turns "east, north, up" into
    "right, up, forward" as seen by a camera facing this way."""
    b, t = np.radians([bearing, tilt])
    forward = np.array([np.sin(b) * np.cos(t), np.cos(b) * np.cos(t), np.sin(t)])
    right = np.array([np.cos(b), -np.sin(b), 0])
    up = np.cross(right, forward)
    return np.array([right, up, forward])


class Camera:
    def __init__(self, position, rotation, width, height):
        self.position = np.asarray(position, dtype=float)
        self.rotation = np.asarray(rotation, dtype=float)
        self.width = width
        self.height = height

    def project(self, xyz):
        """Give the column, row and distance of each 3D point."""
        # Step 1: describe the points from the camera's point of view
        right, up, forward = ((xyz - self.position) @ self.rotation.T).T

        # Step 2: the column depends on how far the scanner had to turn
        turned = np.degrees(np.arctan2(right, forward))
        column = self.width / 2 + turned / STEP

        # Step 3: the row works like a normal camera. Things twice as far
        # away look half as tall, so we divide height by distance.
        distance = np.hypot(right, forward)
        half_view = np.tan(np.radians(FIELD_OF_VIEW / 2))
        row = self.height / 2 * (1 - up / distance / half_view)
        return column, row, distance

    def render(self, xyz, values, size=1):
        """Draw the points as this camera would see them.

        Returns the picture, and which point is seen in each pixel
        (-1 where there is none).
        """
        column, row, distance = self.project(xyz)
        inside = (
            (column >= 0) & (column < self.width) & (row >= 0) & (row < self.height)
        )
        points = np.flatnonzero(inside)

        # Paint far points first and near points last. Near ones cover far
        # ones, just as a hill hides what's behind it.
        points = points[np.argsort(-distance[points])]
        seen = np.full((self.height, self.width), -1)
        for down in range(size):
            for across in range(size):
                r = np.minimum(row[points].astype(int) + down, self.height - 1)
                c = np.minimum(column[points].astype(int) + across, self.width - 1)
                seen[r, c] = points

        picture = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        picture[seen >= 0] = values[seen[seen >= 0]]
        return picture, seen


def rough_camera(name, width, height):
    """The camera with the authors' starting guesses."""
    return Camera(ROUGH_POSITION[name], facing(*ROUGH_DIRECTION[name]), width, height)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan = Scan(name)
    cloud = load_cloud(name)
    camera = rough_camera(name, scan.width, scan.height)
    picture, seen = camera.render(cloud.xyz, cloud.rgb, size=2)
    print(
        f"{name}: {np.mean(seen >= 0):.0%} of the picture is covered, "
        f"by {len(np.unique(seen)) - 1:,} of {len(cloud.xyz):,} points"
    )

    figure, axes = plt.subplots(2, 1, figsize=(12, 9))
    axes[0].imshow(scan.picture())
    axes[0].set_title("The real scan")
    axes[1].imshow(picture)
    axes[1].set_title("The 3D model, drawn from our rough guess")
    for axis in axes:
        axis.axis("off")
    figure.tight_layout()
    out = HERE / f"{name}_rough_view.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
