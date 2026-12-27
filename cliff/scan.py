"""Read a hyperspectral scan and turn it into a normal picture.

A phone photo stores 3 numbers per pixel: red, green and blue. This scan
stores 450, one for each narrow slice of light from violet (379 nm) to
infrared (about 2500 nm).

Usage:  python -m cliff.scan N1
"""

import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
# On Kaggle the data sits in another folder, so we pass its path in
DATA = Path(os.environ.get("CLIFF_DATA", ROOT / "data"))

TRUE_COLOUR = (680, 550, 505)  # red, green, blue light, in nm
INFRARED = (2200, 2340, 2330)  # light our eyes can't see


def read_header(path):
    """Read the small text file that explains the big data file."""
    text = Path(path).read_text().replace("{\n", "{")
    header = {}
    for line in text.splitlines():
        if " = " in line:
            key, value = line.split(" = ", 1)
            header[key.strip()] = value.strip()
    return header


def number_list(value):
    """Turn "{1.0, 2.0}" into an array of numbers."""
    return np.array([float(v) for v in value.strip("{} ").split(",")])


class Scan:
    def __init__(self, name):
        self.name = name
        self.header = read_header(DATA / f"{name}.hdr")
        self.width = int(self.header["samples"])
        self.height = int(self.header["lines"])
        self.wavelengths = number_list(self.header["wavelength"])

        # memmap leaves the file on disk and reads only the parts we use,
        # so an 845 MB scan doesn't have to fit in memory.
        # "bsq" means the file holds one whole picture per wavelength.
        assert self.header["interleave"] == "bsq"
        assert self.header["data type"] == "4"  # 32-bit decimals
        shape = (len(self.wavelengths), self.height, self.width)
        self.cube = np.memmap(DATA / f"{name}.dat", dtype="<f4", mode="r", shape=shape)

    def band(self, nm):
        """The picture taken in the light closest to this wavelength."""
        index = np.abs(self.wavelengths - nm).argmin()
        return np.array(self.cube[index])

    def picture(self, colours=TRUE_COLOUR, low=2, high=98):
        """Combine three wavelengths into one colour picture (0 to 255)."""
        layers = []
        for nm in colours:
            layer = self.band(nm)
            seen = layer > 0  # 0 means the authors blanked this pixel
            # Stretch the brightness, ignoring the darkest and brightest 2%
            dark, bright = np.percentile(layer[seen], (low, high))
            layer = np.clip((layer - dark) / (bright - dark), 0, 1)
            layer[~seen] = 0
            layers.append(layer)
        return (np.dstack(layers) * 255).astype(np.uint8)


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan = Scan(name)
    print(
        f"{name}: {scan.width} x {scan.height} pixels, "
        f"{len(scan.wavelengths)} wavelengths, "
        f"{scan.wavelengths[0]:.0f} to {scan.wavelengths[-1]:.0f} nm"
    )

    figure, axes = plt.subplots(2, 1, figsize=(12, 9))
    for axis, colours, title in [
        (axes[0], TRUE_COLOUR, "Visible light, as our eyes see it"),
        (axes[1], INFRARED, "Infrared, where rock types differ"),
    ]:
        axis.imshow(scan.picture(colours))
        axis.set_title(title)
        axis.axis("off")
    figure.tight_layout()
    out = ROOT / "docs" / f"{name}_scan.png"
    out.parent.mkdir(exist_ok=True)
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
