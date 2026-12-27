"""Remove the haze: light that comes from the air and not from the rock.

The cliff is kilometres away. On its way to the scanner, light also bounces off
the air in between, which is why far mountains look pale and blue. The scanner
adds that light to every pixel, so we estimate it and take it away.

Usage:  python -m step8_haze.haze N1
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from step1_scan.scan import TRUE_COLOUR, Scan
from step7_paint.paint import load_links

HERE = Path(__file__).resolve().parent  # pictures and results go here

DARKEST = 0.5  # percent of pixels that we treat as "should be black"

# The method needs deep shade, and these two scans have too little of it. So they
# borrow the haze of a scan that has shade: N1 was taken two hours before N2, and
# M4 at the same time of day as M1.
BORROW = {"N2": "N1", "M1": "M4"}


def seen_pixels(scan, links):
    """List the pixels that show rock, and how far away that rock is."""
    distance = np.zeros((scan.height, scan.width), dtype=np.float32)
    far_to_near = np.argsort(-links["distance"])  # so the nearest stays on top
    row, column = links["row"][far_to_near], links["column"][far_to_near]
    distance[row, column] = links["distance"][far_to_near]
    row, column = np.nonzero(distance)
    return row, column, distance[row, column]


def measure_haze(light, distance):
    """How much light does one kilometre of air add, for each wavelength?

    Rock in deep shade should be nearly black. Whatever light we still get from
    the darkest pixels must mostly come from the air. This is called dark object
    subtraction. We assume twice as much air adds twice as much light.
    """
    brightness = light.mean(axis=0)  # missing values stay missing here
    darkest = brightness <= np.nanpercentile(brightness, DARKEST)
    per_km = light[:, darkest] / (distance[darkest] / 1000)
    return np.maximum(np.median(per_km, axis=1), 0)  # noise can dip below 0


def remove_haze(light, distance, haze):
    """Take away the haze. More distance means more air, so more haze."""
    clear = light - haze[:, None] * (distance / 1000)
    return np.maximum(clear, 0)  # light can't be negative


def load_light(name):
    """The 450 colours of every pixel that shows rock, and its distance."""
    scan = Scan(name)
    row, column, distance = seen_pixels(scan, load_links(name))
    return scan, row, column, distance, np.array(scan.cube[:, row, column])


def load_clear_light(name):
    """The same, with the haze taken away."""
    scan, row, column, distance, light = load_light(name)
    haze = np.load(HERE / f"{BORROW.get(name, name)}_haze.npy")
    return scan, row, column, remove_haze(light, distance, haze)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan, row, column, distance, light = load_light(name)
    if name in BORROW:
        print(f"{name} has too little shade, so it borrows from {BORROW[name]}")
        haze = np.load(HERE / f"{BORROW[name]}_haze.npy")
    else:
        haze = measure_haze(light, distance)
        np.save(HERE / f"{name}_haze.npy", haze)
    clear = remove_haze(light, distance, haze)

    middle = np.median(distance) / 1000
    print(f"{name}: the rock is typically {middle:.1f} km away")
    for nm, label in [(450, "blue"), (680, "red"), (2200, "infrared")]:
        band = np.abs(scan.wavelengths - nm).argmin()
        share = haze[band] * middle / np.nanmedian(light[band])
        print(f"Haze in the {label} light ({nm} nm): about {share:.0%}")

    figure, axes = plt.subplots(3, 1, figsize=(12, 10))
    axes[0].plot(scan.wavelengths, np.nanmedian(light, axis=1), label="typical pixel")
    axes[0].plot(scan.wavelengths, haze * middle, label="of which haze")
    axes[0].set(
        xlabel="wavelength (nm)",
        ylabel="light received",
        title=f"{name}: how much of the light comes from the air",
    )
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    # Use the same brightness scale in both pictures, so they can be compared
    bands = [np.abs(scan.wavelengths - nm).argmin() for nm in TRUE_COLOUR]
    bright = np.nanpercentile(light[bands], 97, axis=1)[:, None]
    for axis, values, title in [
        (axes[1], light, "Before: haze makes the shade look blue and pale"),
        (axes[2], clear, "After: the shade is dark again"),
    ]:
        picture = np.zeros((scan.height, scan.width, 3))
        stretched = np.nan_to_num(np.clip(values[bands] / bright, 0, 1))
        picture[row, column] = np.sqrt(stretched).T  # square root lifts the shade
        axis.imshow(picture)
        axis.set_title(title)
        axis.set_ylim(row.max(), row.min())
        axis.axis("off")
    figure.tight_layout()
    out = HERE / f"{name}_haze.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
