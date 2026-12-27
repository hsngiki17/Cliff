"""Read the 3D model of the cliff and draw it from above, like a map.

The model is a point cloud: 2.3 million points in space, each with a
position, a colour, and the direction its patch of rock faces.

Usage:  python -m step2_cloud.cloud N1
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from step1_scan.scan import DATA

HERE = Path(__file__).resolve().parent  # pictures and results go here

# The 3D model that goes with each scan
CLOUD_FILE = {
    "N1": "topo_N1_1m.ply",
    "N2": "topo_N2_1m.ply",
    "M1": "topo_1m.ply",
    "M2": "topo_1m.ply",
    "M3": "topo_1m.ply",
    "M4": "topo_M4_1m.ply",
}

# Roughly where the scanner stood: metres east, metres north, metres high.
# These are the authors' starting guesses, which we'll improve ourselves.
ROUGH_POSITION = {
    "N1": (492670, 7890524, 1063),
    "N2": (492320, 7885555, 726),
    "M1": (490198, 7890629, 227),
    "M2": (497646, 7887086, 735),
    "M3": (492559, 7887431, 520),
    "M4": (491468, 7894238, 420),
}

NUMPY_TYPE = {"double": "<f8", "float": "<f4", "uchar": "u1"}


class Cloud:
    def __init__(self, path):
        with open(path, "rb") as file:
            # The top of the file is plain text that lists what each point has
            columns = []
            while (line := file.readline().decode().strip()) != "end_header":
                words = line.split()
                if words[:2] == ["element", "vertex"]:
                    count = int(words[2])
                elif words[0] == "property":
                    columns.append((words[2], NUMPY_TYPE[words[1]]))
            # After that come the points themselves, packed as raw numbers
            points = np.fromfile(file, dtype=columns, count=count)

        self.xyz = np.column_stack([points["x"], points["y"], points["z"]])
        self.rgb = np.column_stack([points["red"], points["green"], points["blue"]])
        self.normals = np.column_stack([points["nx"], points["ny"], points["nz"]])


def load_cloud(name):
    """Load the 3D model that belongs to a scan."""
    return Cloud(DATA / CLOUD_FILE[name])


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    cloud = load_cloud(name)
    camera = np.array(ROUGH_POSITION[name])
    size = np.ptp(cloud.xyz, axis=0)
    distance = np.linalg.norm(cloud.xyz - camera, axis=1)
    print(f"{name}: {len(cloud.xyz):,} points")
    print(
        f"Size: {size[0]:.0f} m east-west, {size[1]:.0f} m north-south, "
        f"{size[2]:.0f} m high"
    )
    print(
        f"Distance from the scanner: {distance.min() / 1000:.1f} to "
        f"{distance.max() / 1000:.1f} km"
    )

    figure, axis = plt.subplots(figsize=(10, 8))
    some = slice(None, None, 5)  # every 5th point is plenty for a map
    dots = axis.scatter(
        cloud.xyz[some, 0],
        cloud.xyz[some, 1],
        c=cloud.xyz[some, 2],
        s=0.2,
        cmap="terrain",
    )
    axis.plot(camera[0], camera[1], "r^", markersize=12)
    axis.annotate(
        "scanner (rough guess)",
        camera[:2],
        color="red",
        xytext=(-10, 10),
        textcoords="offset points",
        ha="right",
    )
    axis.set_aspect("equal")
    axis.ticklabel_format(useOffset=False, style="plain")
    axis.tick_params(axis="x", rotation=30)
    axis.set(
        xlabel="metres east",
        ylabel="metres north",
        title=f"The 3D model for {name}, seen from above",
    )
    figure.colorbar(dots, label="height above sea level (m)", shrink=0.7)
    figure.tight_layout()
    out = HERE / f"{name}_map.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
