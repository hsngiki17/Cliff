"""Correct for sunlight and shade, so that only the rock's own colour is left.

A white rock in the shade can look darker than a black rock in the sun. To
compare rocks, we need to know how much light fell on each one. Then
"light that came back" divided by "light that fell on it" is the rock's own
colour, called its reflectance: 0 is black and 1 is perfect white.

Light reaches the rock in two ways: straight from the sun, and from the blue sky.

Usage:  python -m step9_sun.sun N1
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from step1_scan.scan import INFRARED, number_list
from step2_cloud.cloud import load_cloud
from step7_paint.paint import load_links
from step8_haze.haze import load_clear_light

HERE = Path(__file__).resolve().parent  # pictures and results go here

# Where the sun was: compass bearing and height above the horizon, in degrees.
# The authors worked this out from the date, the time and the place.
SUN = {
    "N1": (115.7, 20.6),
    "N2": (145.7, 27.5),
    "M1": (232.7, 23.9),
    "M2": (132.4, 24.9),
    "M3": (158.1, 29.2),
    "M4": (235.3, 22.9),
}

# The authors put a white panel in each scan. We know it reflects 90% of the
# light. These say how directly it faced the sun, and how much sky it saw.
PANEL_WHITE = 0.9
PANEL = {
    "N1": (0.85, 0.52),
    "N2": (0.24, 0.50),
    "M2": (0.86, 0.58),
    "M3": (0.58, 0.57),
    "M4": (0.58, 0.59),
}

# These scans have too little shade to measure the sky, so they borrow it from N1,
# taken on the same day. M1's panel wasn't in the sun, so M1 borrows everything
# from M4, taken at the same time of day.
BORROW_SKY = {"N2": "N1", "M2": "N1", "M3": "N1"}
BORROW_ALL = {"M1": "M4"}

SQUARE = 3  # metres, the size of a pixel in the picture taken from the sun
BLOCKED = 25  # rock this many metres behind the first rock is in its shadow


def sun_direction(name):
    """An arrow of length 1 that points at the sun."""
    bearing, height = np.radians(SUN[name])
    return np.array(
        [
            np.sin(bearing) * np.cos(height),
            np.cos(bearing) * np.cos(height),
            np.sin(height),
        ]
    )


def in_sunlight(xyz, to_sun):
    """Which points can the sun see? The rest are in a shadow.

    It's the same trick as hiding points from the scanner, but now we look at
    the cliff from the sun. Games draw their shadows this way too.
    """
    across = np.array([-to_sun[1], to_sun[0], 0])
    across /= np.linalg.norm(across)
    upwards = np.cross(to_sun, across)
    xyz = xyz - xyz.mean(axis=0)
    column = np.floor(xyz @ across / SQUARE).astype(int)
    row = np.floor(xyz @ upwards / SQUARE).astype(int)
    column, row = column - column.min(), row - row.min()

    nearness = (xyz @ to_sun).astype(np.float32)  # bigger is closer to the sun
    first = np.full((row.max() + 1, column.max() + 1), -np.inf, dtype=np.float32)
    np.maximum.at(first, (row, column), nearness)
    return nearness > first[row, column] - BLOCKED


def light_on_rock(name, scan, row, column):
    """How much sun and how much sky each pixel's rock gets, from 0 to 1."""
    cloud, links = load_cloud(name), load_links(name)
    to_sun = sun_direction(name)
    # Rock that faces the sun gets the most. Tilted rock gets less, because the
    # same light is spread over more rock.
    sun = np.maximum(cloud.normals @ to_sun, 0) * in_sunlight(cloud.xyz, to_sun)
    # Flat ground sees the whole sky, and a vertical wall sees half of it
    sky = (1 + cloud.normals[:, 2]) / 2

    # A pixel covers several points, so take their average
    number = np.zeros((scan.height, scan.width), dtype=int)
    number[row, column] = np.arange(len(row))
    pixel = number[links["row"], links["column"]]
    count = np.bincount(pixel, minlength=len(row))
    return [
        np.bincount(pixel, share[links["point"]], len(row)) / count
        for share in (sun, sky)
    ]


def rock_colour(light, sun, sky, sun_light, share):
    """Light that came back, divided by light that fell on the rock.

    `share` is how bright the sky is compared with the sun.
    """
    fell = sun_light[:, None] * (sun + share[:, None] * sky)
    return np.clip(light / fell, 0, 1)


def sun_from_panel(name, scan, share):
    """How bright was the sun? The white panel tells us, for each wavelength."""
    facing_sun, seen_sky = PANEL[name]
    panel = number_list(scan.header["panel c spectra"]) / PANEL_WHITE
    return panel / (facing_sun + share * seen_sky)


def measure_sky(name, scan, light, sun, sky):
    """How bright was the sky, compared with the sun?

    The same kinds of rock are found in the sun and in the shade, so the right
    answer gives both the same typical colour. For each wavelength we start with
    "somewhere from 0 to 1" and halve the range 20 times.
    """
    random = np.random.default_rng(0)
    groups = []
    for wanted in (sun < 0.02, sun > 0.2):
        pixels = np.flatnonzero(wanted & np.isfinite(light).all(axis=0))
        groups.append(random.choice(pixels, 4000, replace=False))

    low, high = np.zeros(len(light)), np.ones(len(light))
    for _ in range(20):
        share = (low + high) / 2
        sun_light = sun_from_panel(name, scan, share)
        in_shade, in_sun = [
            np.median(
                rock_colour(light[:, p], sun[p], sky[p], sun_light, share), axis=1
            )
            for p in groups
        ]
        # If the shaded rock looks too bright, the sky must be brighter
        too_low = in_shade > in_sun
        low = np.where(too_low, share, low)
        high = np.where(too_low, high, share)
    # Far in the infrared the shade is too dark to measure anything. The sky is
    # never completely black, so we don't go below 3%.
    return np.maximum(share, 0.03)


def load_sunlight(name):
    with np.load(HERE / f"{name}_sunlight.npz") as file:
        return file["sun_light"], file["share"]


def find_sunlight(name, scan, light, sun, sky):
    """The brightness of the sun, and the sky's share of it."""
    if name in BORROW_ALL:
        return load_sunlight(BORROW_ALL[name])
    if name in BORROW_SKY:
        _, share = load_sunlight(BORROW_SKY[name])
    else:
        share = measure_sky(name, scan, light, sun, sky)
    return sun_from_panel(name, scan, share), share


def load_rock(name):
    """The rock's own colours: wavelengths, row, column, and [colour, pixel]."""
    with np.load(HERE / f"{name}_rock.npz") as file:
        return file["wavelengths"], file["row"], file["column"], file["rock"]


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan, row, column, light = load_clear_light(name)
    sun, sky = light_on_rock(name, scan, row, column)
    sun_light, share = find_sunlight(name, scan, light, sun, sky)
    np.savez(HERE / f"{name}_sunlight.npz", sun_light=sun_light, share=share)

    # Water in the air blocks some wavelengths almost completely. Nothing useful
    # is left there, so we drop them.
    usable = sun_light > 0.02 * sun_light.max()
    wavelengths = scan.wavelengths[usable]
    light = light[usable]
    rock = rock_colour(light, sun, sky, sun_light[usable], share[usable])
    np.savez(
        HERE / f"{name}_rock.npz",
        wavelengths=wavelengths,
        row=row,
        column=column,
        rock=rock.astype(np.float32),
    )

    shaded, sunny = sun < 0.02, sun > 0.4
    print(f"{name}: {np.mean(shaded):.0%} of the pixels are in the shade")
    print(f"Kept {len(wavelengths)} of {len(usable)} wavelengths")
    # 1 means brightness only depends on the sun, and 0 means not at all
    band = np.abs(wavelengths - 1600).argmin()
    for label, values in [("before", light[band]), ("after", rock[band])]:
        known = np.isfinite(values)
        tie = np.corrcoef(values[known], sun[known])[0, 1]
        print(f"Link between brightness and sunlight {label}: {tie:.2f}")

    figure, axes = plt.subplot_mosaic(
        [["before", "before"], ["after", "after"], ["received", "own"]],
        figsize=(12, 10),
    )
    bands = [np.abs(wavelengths - nm).argmin() for nm in INFRARED]
    too_dark = (light[bands] <= 0).any(axis=0)  # nothing left to measure
    for key, values, title in [
        ("before", light, "Before: infrared light received"),
        (
            "after",
            rock,
            "After: the rock's own colour, as if evenly lit (black: too dark)",
        ),
    ]:
        dark, bright = np.nanpercentile(values[bands], (2, 97), axis=1)[:, :, None]
        stretched = np.clip((values[bands] - dark) / (bright - dark), 0, 1)
        stretched[:, too_dark] = 0
        picture = np.zeros((scan.height, scan.width, 3))
        picture[row, column] = np.nan_to_num(stretched).T
        axes[key].imshow(picture)
        axes[key].set_title(title)
        axes[key].set_ylim(row.max(), row.min())
        axes[key].axis("off")
    for key, values, title in [
        ("received", light, "Light received"),
        ("own", rock, "The rock's own colour (reflectance)"),
    ]:
        for group, label in [(sunny, "sunlit rock"), (shaded, "shaded rock")]:
            if group.any():
                typical = np.nanmedian(values[:, group], axis=1)
                axes[key].plot(wavelengths, typical, ".", ms=3, label=label)
        axes[key].set(xlabel="wavelength (nm)", title=title)
        axes[key].legend(markerscale=4)
        axes[key].grid(alpha=0.3)
    figure.tight_layout()
    out = HERE / f"{name}_sun.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
