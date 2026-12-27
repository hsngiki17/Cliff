"""Compare our mineral map with the one the authors published.

They used their own software and a slower, more exact method. If both maps name
the same marble in the same places, our whole chain of steps works.

Usage:  python -m compare.compare
"""

import io
import urllib.request
import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree

from cloud.cloud import load_cloud
from merge.merge import MAIN
from minerals.minerals import CALCITE, DOLOMITE, OTHER, SHALLOWEST, name_minerals
from paint.paint import view_from_the_side
from pose.pose import load_camera

HERE = Path(__file__).resolve().parent  # pictures and results go here

ZIP = "https://rodare.hzdr.de/record/1814/files/2022_Marmorilik_Dataset_v2.zip"
MAP = "Marmorilik_Dataset_v2/visualisations.hyc/M1_F2350.ply"
SAMPLE = 300_000  # points to compare
NEAR = 0.5  # metres, how close two points must be to count as the same spot

# Spots the authors name in their notebook, by point number in their map
SPOTS = {
    "Dolomite marble, east": 1052923,
    "Dolomite marble, west": 160292,
    "Calcite marble, east": 1258779,
    "Calcite marble, west": 117507,
    "Graphite marble": 236904,
    "Tremolite marble": 1050666,
    "Dark shale, east": 1261761,
    "Dark shale, west": 173009,
}


class OnlineFile(io.RawIOBase):
    """A file on a website that we can read in parts, like a file on disk.

    The zip is 10 GB and we need one file of it. This lets Python open the zip
    and download only that part.
    """

    def __init__(self, url):
        self.url, self.place = url, 0
        ask = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(ask) as answer:
            self.size = int(answer.headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.place

    def seek(self, offset, start=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.place, io.SEEK_END: self.size}
        self.place = base[start] + offset
        return self.place

    def readinto(self, buffer):
        last = min(self.place + len(buffer), self.size) - 1
        if last < self.place:
            return 0
        part = {"Range": f"bytes={self.place}-{last}"}
        with urllib.request.urlopen(
            urllib.request.Request(self.url, headers=part)
        ) as answer:
            data = answer.read()
        buffer[: len(data)] = data
        self.place += len(data)
        return len(data)


def load_authors():
    """The authors' points, and where and how deep they found the dip."""
    saved = HERE / "authors.npz"
    if not saved.exists():
        print("Downloading the authors' map (150 MB)")
        online = io.BufferedReader(OnlineFile(ZIP), buffer_size=16 * 1024**2)
        with zipfile.ZipFile(online) as folder:
            data = folder.read(MAP)
        header, data = data.split(b"end_header\n", 1)
        count = int(header.split(b"element vertices ")[1].split()[0])
        # The file holds all positions, then colours, directions and dips
        xyz = np.frombuffer(data, "<f8", count * 3).reshape(count, 3)
        after = count * (3 * 8 + 3 * 1 + 3 * 4)
        depth, position = np.frombuffer(data, "<f4", count * 2, after).reshape(2, count)
        np.savez(saved, xyz=xyz, depth=depth, position=position)
    with np.load(saved) as file:
        return file["xyz"], file["position"], file["depth"]


def main():
    cloud = load_cloud(MAIN)
    with np.load(HERE.parent / "minerals" / "minerals.npz") as file:
        point, position, depth = file["point"], file["position"], file["depth"]
    ours = cloud.xyz[point]
    theirs, their_position, their_depth = load_authors()

    middle = theirs.mean(axis=0)  # smaller numbers are easier to search
    tree = cKDTree(ours - middle)

    print(f"{'Spot':24}{'theirs':>8}{'ours':>8}")
    for name, spot in SPOTS.items():
        # The median of the 25 points around the spot, to calm the noise
        _, near = tree.query(theirs[spot] - middle, k=25)
        clear = np.median(depth[near]) > SHALLOWEST
        found = f"{np.median(position[near]):.0f} nm" if clear else "no dip"
        authors = (
            f"{their_position[spot]:.0f} nm"
            if their_depth[spot] > SHALLOWEST
            else "no dip"
        )
        print(f"{name:24}{authors:>8}{found:>8}")

    pick = np.random.default_rng(0).choice(len(theirs), SAMPLE, replace=False)
    away, near = tree.query(theirs[pick] - middle, distance_upper_bound=NEAR)
    pick, near = pick[away < NEAR], near[away < NEAR]
    a_dolomite, a_calcite = name_minerals(their_position[pick], their_depth[pick])
    b_dolomite, b_calcite = name_minerals(position[near], depth[near])
    both = (a_dolomite | a_calcite) & (b_dolomite | b_calcite)
    same = a_dolomite[both] == b_dolomite[both]
    luck = a_dolomite[both] == np.random.default_rng(1).permutation(b_dolomite[both])
    apart = np.abs(their_position[pick] - position[near])[both]
    print(f"Points where both maps name a marble: {both.sum():,}")
    print(f"  the same marble:       {same.mean():.0%} (by luck: {luck.mean():.0%})")
    print(f"  typical difference:    {np.median(apart):.1f} nm")

    view = view_from_the_side(load_camera(MAIN), ours, turn=0, lift=20)
    figure, axes = plt.subplots(2, 1, figsize=(12, 10), layout="constrained")
    for axis, xyz, (dolomite, calcite), title in [
        (
            axes[0],
            theirs,
            name_minerals(their_position, their_depth),
            "The authors' map",
        ),
        (axes[1], ours, name_minerals(position, depth), "Our map"),
    ]:
        colours = np.full((len(xyz), 3), OTHER, dtype=np.uint8)
        colours[dolomite], colours[calcite] = DOLOMITE, CALCITE
        picture, _ = view.render(xyz, colours, size=2)
        axis.imshow(picture)
        axis.set_title(f"{title}: dolomite marble in blue, calcite marble in orange")
        axis.axis("off")
    out = HERE / "compare.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
