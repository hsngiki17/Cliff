"""Put the scan's 450 colours onto the 3D model of the cliff.

We know where the scanner stood, so we know which pixel looks at each 3D point.
Each point can take the 450 numbers of its pixel. But a point must only do that
if the scanner could really see it, and wasn't blocked by rock in front.

Usage:  python -m step7_paint.paint N1
"""

import sys
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

from step1_scan.scan import INFRARED, Scan
from step2_cloud.cloud import load_cloud
from step3_camera.camera import Camera, facing
from step5_pose.pose import load_camera

HERE = Path(__file__).resolve().parent  # pictures and results go here

BEHIND = 50  # a point this many metres behind the nearest one is hidden


def link(scan, cloud, camera):
    """Find which points the scanner saw, and the pixel each one belongs to.

    Copying 450 numbers onto 1.6 million points would take 3 GB. Many points
    share a pixel, so we only store which pixel each point belongs to and look
    up its colours when we need them.
    """
    column, row, distance = camera.project(cloud.xyz)
    points = np.flatnonzero(
        (column >= 0) & (column < scan.width) & (row >= 0) & (row < scan.height)
    )
    column, row = column[points].astype(int), row[points].astype(int)
    distance = distance[points].astype(np.float32)

    # How far away is the nearest rock in each pixel?
    nearest = np.full((scan.height, scan.width), np.inf, dtype=np.float32)
    np.minimum.at(nearest, (row, column), distance)
    # Rock has no gaps, but a cloud of points does. A far point could peek
    # through one, so we also look at the 8 pixels around it.
    nearest = cv2.erode(nearest, np.ones((3, 3)))
    in_front = distance < nearest[row, column] + BEHIND

    # The rock must face the scanner, not point away from it
    towards = camera.position - cloud.xyz[points]
    facing_us = np.sum(towards * cloud.normals[points], axis=1) > 0

    has_data = scan.band(2200)[row, column] > 0  # not blanked by the authors
    keep = in_front & facing_us & has_data
    return {
        "point": points[keep],
        "row": row[keep],
        "column": column[keep],
        "distance": distance[keep],
    }


def save_links(name, links):
    np.savez_compressed(HERE / f"{name}_links.npz", **links)


def load_links(name):
    with np.load(HERE / f"{name}_links.npz") as file:
        return dict(file)


def view_from_the_side(camera, xyz, turn=35, lift=20):
    """A camera in a place the scanner never stood: further round and higher."""
    middle = xyz.mean(axis=0)
    east, north, up = camera.position - middle
    away = np.linalg.norm([east, north, up])
    bearing = np.degrees(np.arctan2(east, north)) + turn
    b, t = np.radians([bearing, lift])
    offset = [np.sin(b) * np.cos(t), np.cos(b) * np.cos(t), np.sin(t)]
    looking = facing(bearing + 180, -lift)
    return Camera(middle + away * np.array(offset), looking, camera.width, 450)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan = Scan(name)
    cloud = load_cloud(name)
    camera = load_camera(name)
    links = link(scan, cloud, camera)
    save_links(name, links)

    point, row, column = links["point"], links["row"], links["column"]
    pixels = len(np.unique(row * scan.width + column))
    print(f"{name}: {len(point):,} of {len(cloud.xyz):,} points got 450 colours")
    print(f"They come from {pixels:,} pixels, about {len(point) / pixels:.0f} each")

    # Points the scanner didn't see stay grey
    painted = np.full((len(cloud.xyz), 3), 70, dtype=np.uint8)
    painted[point] = scan.picture(INFRARED)[row, column]

    # Look at the cliff from somewhere the scanner never was
    view = view_from_the_side(camera, cloud.xyz[point])
    figure, axes = plt.subplots(
        3, 1, figsize=(12, 13), gridspec_kw={"height_ratios": [1, 1, 0.8]}
    )
    for axis, colours, title in [
        (axes[0], cloud.rgb, "The 3D model in its photo colours, from a new angle"),
        (axes[1], painted, "The same view, painted with the scan's infrared"),
    ]:
        picture, _ = view.render(cloud.xyz, colours, size=2)
        axis.imshow(picture)
        axis.set_title(title)
        axis.axis("off")

    # Every painted point now has a full curve of 450 values. Show three.
    some = np.random.default_rng(0).choice(len(point), 3, replace=False)
    for number, i in enumerate(some, start=1):
        axes[2].plot(
            scan.wavelengths,
            scan.cube[:, row[i], column[i]],
            label=f"point {number}",
        )
    axes[2].set(
        xlabel="wavelength (nm)",
        ylabel="light received",
        title="Three points on the cliff, with all 450 colours",
    )
    axes[2].legend()
    axes[2].grid(alpha=0.3)
    figure.tight_layout()
    out = HERE / f"{name}_painted.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
