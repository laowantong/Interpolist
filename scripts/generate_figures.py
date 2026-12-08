"""Generate the README figures from the five Interpolist modes."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from interpolist import InterpolationMode, Interpolist

SAMPLES = [2, 5, 1, 4, 3]
FIGURE_DIR = Path(__file__).resolve().parents[1] / "docs" / "figures"
CURVE_COLOR = "#00766d"
POINT_COLOR = "#26374a"


def plot_modes(modes: tuple[InterpolationMode, ...], filename: str) -> None:
    """Plot multiple modes on the same scale and save the comparison."""
    figure, axes = plt.subplots(
        1,
        len(modes),
        figsize=(3.3 * len(modes), 2.8),
        sharey=True,
        layout="constrained",
    )
    last = len(SAMPLES) - 1
    for mode, axis in zip(modes, axes):
        samples = Interpolist(SAMPLES, interpolation=mode)
        if mode in ("linear", "cubic"):
            step = 1 / 64
            values = samples[::step]
            axis.plot([i * step for i in range(len(values))], values, color=CURVE_COLOR)
        else:
            edges: list[float] = list(range(last + 1))
            if mode == "round":
                edges = [0, *(i + 0.5 for i in range(last)), last]
            values = [
                samples[(left + right) / 2] for left, right in zip(edges, edges[1:])
            ]
            axis.stairs(values, edges, baseline=None, color=CURVE_COLOR, linewidth=1.5)

        axis.scatter(
            range(last + 1),
            SAMPLES,
            color=POINT_COLOR,
            edgecolor="white",
            linewidth=0.7,
            s=35,
            zorder=3,
        )
        axis.set(title=mode, xlabel="Index", xticks=range(last + 1), ylim=(0.5, 5.5))
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", color="#e3e7ec")
        axis.set_axisbelow(True)

    axes[0].set_ylabel("Value")
    figure.savefig(FIGURE_DIR / filename, dpi=160, facecolor="white")
    plt.close(figure)


def main() -> None:
    """Generate the continuous and discrete comparisons for the README."""
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    plot_modes(("linear", "cubic"), "continuous-interpolation.png")
    plot_modes(("floor", "round", "ceil"), "discrete-interpolation.png")


if __name__ == "__main__":
    main()
