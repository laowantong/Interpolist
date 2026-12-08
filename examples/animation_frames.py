"""Export per-frame positions for a sliding panel as CSV."""

import csv
import sys

from interpolist import Interpolist


def main() -> None:
    """Sample half-second keyframes at 24 frames per second."""
    keyframes = Interpolist([0.0, 12.0, 68.0, 100.0], interpolation="cubic")
    keyframe_interval_s = 0.5
    fps = 24
    # Each video frame advances by a fraction of a keyframe interval.
    step = 1 / (keyframe_interval_s * fps)
    positions_px = keyframes[::step]

    writer = csv.writer(sys.stdout)
    writer.writerow(("frame", "time_s", "x_px"))
    for frame, x_px in enumerate(positions_px):
        writer.writerow((frame, f"{frame / fps:.4f}", f"{x_px:.2f}"))


if __name__ == "__main__":
    main()
