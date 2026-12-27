"""Test the solved camera fairly, on matches it has never seen.

Measuring the error on the same matches we solved with is like marking an
exam with the questions already in the notes. So we hide a quarter of the
matches, solve with the rest, and measure the error on the hidden ones.
We repeat this many times, hiding different matches each time.

Usage:  python -m step6_check.check N1
"""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from step2_cloud.cloud import load_cloud
from step4_match.match import find_matches
from step5_pose.pose import ALLOWED, load_camera, pixel_error, solve
from step1_scan.scan import Scan

HERE = Path(__file__).resolve().parent  # pictures and results go here

REPEATS = 40
HIDE = 0.25
NEIGHBOURHOOD = 10  # pixels


def split(pixels, random):
    """Choose which matches to hide.

    SIFT often finds the same spot in red, green and blue. If one copy were
    hidden and another used, the test would be too easy. So we hide whole
    neighbourhoods, never part of one.
    """
    squares = np.floor(pixels / NEIGHBOURHOOD).astype(int)
    _, square = np.unique(squares, axis=0, return_inverse=True)
    square = square.ravel()
    hidden = random.random(square.max() + 1) < HIDE
    return hidden[square]


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "N1"
    scan = Scan(name)
    cloud = load_cloud(name)
    pixels, _, points, *_ = find_matches(scan, cloud, load_camera(name))

    random = np.random.default_rng(0)
    used_errors, hidden_errors, positions = [], [], []
    for _ in range(REPEATS):
        hide = split(pixels, random)
        camera, _ = solve(pixels[~hide], points[~hide], scan.width, scan.height)
        error = pixel_error(camera, pixels, points)
        used_errors.extend(error[~hide])
        hidden_errors.extend(error[hide])
        positions.append(camera.position)
    used, hidden = np.array(used_errors), np.array(hidden_errors)
    positions = np.array(positions)

    # Half of the cameras fall within this distance of the middle one
    middle = np.median(positions, axis=0)
    spread = np.median(np.linalg.norm(positions - middle, axis=1))

    print(f"{name}: {len(pixels)} matches, {REPEATS} tests")
    # Wrong matches would swamp an average, so we use the middle value
    print(
        f"Error on matches we used:   {np.median(used):.2f} pixels, "
        f"{np.mean(used < ALLOWED):.0%} within {ALLOWED}"
    )
    print(
        f"Error on hidden matches:    {np.median(hidden):.2f} pixels, "
        f"{np.mean(hidden < ALLOWED):.0%} within {ALLOWED}"
    )
    print(f"The position moves by about {spread:.0f} m between tests")

    facts = {
        "matches": len(pixels),
        "used_error": np.median(used),
        "hidden_error": np.median(hidden),
        "hidden_within_limit": np.mean(hidden < ALLOWED),
        "position_spread_m": spread,
    }
    (HERE / f"{name}_check.json").write_text(
        json.dumps({k: float(v) for k, v in facts.items()}, indent=2)
    )

    figure, axis = plt.subplots(figsize=(9, 5))
    limit = np.linspace(0, 10, 200)
    for errors, label in [(used, "matches we solved with"), (hidden, "hidden matches")]:
        share = [np.mean(errors <= x) * 100 for x in limit]
        axis.plot(limit, share, label=label, lw=2)
    axis.set(
        xlabel="error (pixels)",
        ylabel="matches within that error (%)",
        title=f"{name}: does the camera work on matches it never saw?",
        ylim=(0, 100),
        xlim=(0, 10),
    )
    axis.legend(loc="lower right")
    axis.grid(alpha=0.3)
    figure.tight_layout()
    out = HERE / f"{name}_check.png"
    figure.savefig(out, dpi=110)
    print("Saved", out)


if __name__ == "__main__":
    main()
