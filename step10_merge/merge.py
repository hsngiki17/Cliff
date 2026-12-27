"""Join three overlapping scans into one 3D model.

Scans M1, M2 and M3 show the same mountain from different places, and they share
one 3D model. Many points were seen by two scans, so we have to combine them.

Usage:  python -m step10_merge.merge
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr

from step1_scan.scan import INFRARED, Scan
from step2_cloud.cloud import load_cloud
from step5_pose.pose import load_camera
from step7_paint.paint import load_links, view_from_the_side
from step9_sun.sun import load_rock

HERE = Path(__file__).resolve().parent  # pictures and results go here

SCANS = ["M1", "M2", "M3"]
MAIN = "M3"  # it overlaps both others, so we match their brightness to it
LOWEST, HIGHEST = 2100, 2400  # nm, the part where minerals show themselves


def fill_dead_cells(rock):
    """A few cells of the sensor are dead, so one row misses one wavelength.
    Fill it with the average of the wavelengths just below and above."""
    for band in np.flatnonzero(np.isnan(rock).any(axis=1)):
        dead = np.isnan(rock[band])
        rock[band, dead] = (rock[band - 1, dead] + rock[band + 1, dead]) / 2
    return rock


class Part:
    """One scan, ready to be put onto the 3D model."""

    def __init__(self, name):
        scan, links = Scan(name), load_links(name)
        self.wavelengths, row, column, rock = load_rock(name)
        number = np.zeros((scan.height, scan.width), dtype=int)
        number[row, column] = np.arange(len(row))
        pixel = number[links["row"], links["column"]]

        in_range = (self.wavelengths > LOWEST) & (self.wavelengths < HIGHEST)
        self.wavelengths = self.wavelengths[in_range]
        self.rock = fill_dead_cells(rock[in_range])
        # Leave out pixels that are too dark to measure
        good = np.all(self.rock > 0, axis=0)[pixel]
        self.point, self.pixel = links["point"][good], pixel[good]
        self.distance = links["distance"][good]


def shared(one, other):
    """The pixels of two scans that look at the same points."""
    _, a, b = np.intersect1d(one.point, other.point, return_indices=True)
    return one.pixel[a], other.pixel[b]


def dip(part, pixel):
    """How deep the dip near 2335 nm is, compared with 2205 nm beside it."""
    bottom, side = [
        part.rock[np.abs(part.wavelengths - nm) < 20][:, pixel].mean(axis=0)
        for nm in (2335, 2205)
    ]
    return 1 - bottom / side


def match_brightness(part, main):
    """Scale a scan so that shared points are as bright as in the main scan.

    Photo apps do the same when they stitch a panorama. Without it, you would
    see the edge of each picture.
    """
    a, b = shared(part, main)
    scale = np.median(main.rock[:, b] / part.rock[:, a], axis=1)
    part.rock = part.rock * scale[:, None]
    return np.median(scale)


def merge(parts, count):
    """Average the scans. The closer a scan was, the more it counts.

    From twice as far away, a pixel covers four times as much rock and shows less
    detail. So the weight is 1 / distance squared.
    """
    total_weight = np.zeros(count)
    for part in parts:
        total_weight[part.point] += 1 / part.distance**2
    seen = np.flatnonzero(total_weight)

    merged = np.empty((len(parts[0].wavelengths), len(seen)), dtype=np.float32)
    for band in range(len(merged)):  # one wavelength at a time, to save memory
        total = np.zeros(count)
        for part in parts:
            total[part.point] += part.rock[band, part.pixel] / part.distance**2
        merged[band] = total[seen] / total_weight[seen]
    return seen, merged


def load_merged():
    """The points, the wavelengths, and the colours as [wavelength, point]."""
    with np.load(HERE / "merged.npz") as file:
        return file["point"], file["wavelengths"], file["rock"]


def main():
    cloud = load_cloud(MAIN)
    parts = {name: Part(name) for name in SCANS}
    # A few wavelengths were dropped in some scans. Keep the ones they all have.
    common = set.intersection(*(set(p.wavelengths) for p in parts.values()))
    for part in parts.values():
        keep = np.isin(part.wavelengths, list(common))
        part.wavelengths, part.rock = part.wavelengths[keep], part.rock[keep]

    main_part = parts[MAIN]
    for name in SCANS:
        if name == MAIN:
            continue
        a, b = shared(parts[name], main_part)
        # A fair test: these scans were taken from different places at different
        # times. If our steps are right, they find the dip in the same rocks.
        # We compare the order, from shallowest to deepest, so that a few odd
        # pixels don't decide the answer.
        agree = spearmanr(dip(parts[name], a), dip(main_part, b)).statistic
        scale = match_brightness(parts[name], main_part)
        print(f"{name} and {MAIN} share {len(a):,} points")
        print(f"  agreement on the 2335 nm dip: {agree:.2f} (1 is perfect)")
        print(f"  brightness scaled by {scale:.2f}")

    seen, merged = merge(list(parts.values()), len(cloud.xyz))
    wavelengths = main_part.wavelengths
    np.savez(HERE / "merged.npz", point=seen, wavelengths=wavelengths, rock=merged)
    print(f"Merged: {len(seen):,} of {len(cloud.xyz):,} points, ", end="")
    print(f"{len(wavelengths)} wavelengths each")

    which = np.full((len(cloud.xyz), 3), 70, dtype=np.uint8)
    which[seen] = 0
    for channel, name in enumerate(SCANS):  # red, green, blue
        which[parts[name].point, channel] = 230
    painted = np.full((len(cloud.xyz), 3), 70, dtype=np.uint8)
    for channel, nm in enumerate(INFRARED):
        values = merged[np.abs(wavelengths - nm).argmin()]
        dark, bright = np.percentile(values, (2, 98))
        stretched = np.clip((values - dark) / (bright - dark), 0, 1)
        painted[seen, channel] = stretched * 255

    view = view_from_the_side(load_camera(MAIN), cloud.xyz[seen], turn=0, lift=20)
    figure, axes = plt.subplots(2, 1, figsize=(12, 10))
    for axis, colours, title in [
        (axes[0], which, "Who saw what: M1 red, M2 green, M3 blue, mixed where shared"),
        (axes[1], painted, "The three scans merged, in infrared"),
    ]:
        picture, _ = view.render(cloud.xyz, colours, size=2)
        axis.imshow(picture)
        axis.set_title(title)
        axis.axis("off")
    figure.tight_layout()
    out = HERE / "merged.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
