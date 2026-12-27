"""Map the minerals of the cliff from the dips in its colours.

Minerals swallow light at their own wavelengths. Both rocks we look for here are
marbles with a deep dip, but in slightly different places: near 2320 nm for
dolomite and near 2340 nm for calcite. So we find the dip, and see where it is.

Usage:  python -m step11_minerals.minerals
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from step2_cloud.cloud import load_cloud
from step5_pose.pose import load_camera
from step7_paint.paint import view_from_the_side
from step10_merge.merge import MAIN, load_merged

HERE = Path(__file__).resolve().parent  # pictures and results go here

LEFT, RIGHT = 2255, 2380  # nm, the two shoulders of the dip
BORDER = 2330  # nm, dolomite below and calcite above
SHALLOWEST = 0.10  # a dip under 10% is too weak to name a mineral
CHUNK = 500_000  # points at a time, to save memory
DOLOMITE, CALCITE, OTHER = (70, 120, 230), (240, 170, 50), (110, 110, 110)


def find_dip(wavelengths, rock):
    """Where the deepest dip of each point is, in nm, and how deep it is.

    Draw a straight line from one shoulder to the other. That is how the colours
    would look without a dip. The dip is how far they fall below the line.
    """

    def around(nm):
        return rock[np.abs(wavelengths - nm) < 9].mean(axis=0)

    inside = (wavelengths > LEFT) & (wavelengths < RIGHT)
    nm = wavelengths[inside]
    along = ((nm - LEFT) / (RIGHT - LEFT))[:, None]  # 0 at the left, 1 at the right
    line = (1 - along) * around(LEFT) + along * around(RIGHT)
    depth = 1 - rock[inside] / line
    # Average each wavelength with its neighbours, to calm the noise
    depth = (depth[:-2] + depth[1:-1] + depth[2:]) / 3
    nm = nm[1:-1]

    # The sensor has steps of about 5 nm. A curve through the deepest step and its
    # two neighbours tells us where between the steps the dip really is.
    best = depth.argmax(axis=0).clip(1, len(nm) - 2)
    point = np.arange(depth.shape[1])
    before, here, after = (depth[best + step, point] for step in (-1, 0, 1))
    bend = before - 2 * here + after
    shift = np.where(bend < 0, (before - after) / (2 * np.minimum(bend, -1e-9)), 0)
    step = np.gradient(nm)[best]
    return nm[best] + shift.clip(-1, 1) * step, here


def name_minerals(position, depth):
    """True for each point that is dolomite, and for each that is calcite."""
    clear = depth > SHALLOWEST
    return clear & (position < BORDER), clear & (position >= BORDER)


def main():
    cloud = load_cloud(MAIN)
    point, wavelengths, rock = load_merged()
    position = np.empty(len(point), dtype=np.float32)
    depth = np.empty(len(point), dtype=np.float32)
    for start in range(0, len(point), CHUNK):
        part = slice(start, start + CHUNK)
        position[part], depth[part] = find_dip(wavelengths, rock[:, part])
    np.savez(HERE / "minerals.npz", point=point, position=position, depth=depth)

    dolomite, calcite = name_minerals(position, depth)
    print(f"Dolomite marble: {dolomite.mean():.0%} of {len(point):,} points")
    print(f"Calcite marble:  {calcite.mean():.0%}")
    print(f"No clear dip:    {(~dolomite & ~calcite).mean():.0%}")

    painted = np.full((len(cloud.xyz), 3), 40, dtype=np.uint8)
    painted[point] = OTHER
    painted[point[dolomite]] = DOLOMITE
    painted[point[calcite]] = CALCITE
    view = view_from_the_side(load_camera(MAIN), cloud.xyz[point], turn=0, lift=20)
    picture, _ = view.render(cloud.xyz, painted, size=2)

    figure, (top, bottom) = plt.subplots(
        2, 1, figsize=(12, 9), height_ratios=(3, 2), layout="constrained"
    )
    top.imshow(picture)
    top.set_title("Dolomite marble in blue, calcite marble in orange")
    top.axis("off")
    for which, colour, name in [
        (dolomite, DOLOMITE, "Dolomite marble"),
        (calcite, CALCITE, "Calcite marble"),
    ]:
        some = np.flatnonzero(which)[::200]
        curves = rock[:, some] / rock[:, some].mean(axis=0)
        bottom.plot(
            wavelengths, curves.mean(axis=1), color=np.divide(colour, 255), label=name
        )
    bottom.axvline(BORDER, color="grey", linestyle=":")
    bottom.set_title("Average colour of each marble. The dip sits in a different place")
    bottom.set_xlabel("Wavelength (nm)")
    bottom.set_ylabel("Brightness (1 = average)")
    bottom.legend()
    out = HERE / "minerals.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
