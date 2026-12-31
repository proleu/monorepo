"""The figure of the note: the time to result for four sets of rate constants, as in Figure 8B of the paper."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

from model import time_to_result

# Each panel: title, kcat, km.
PANELS = [
    ("Reference\n$k_{cat}$ 1 s$^{-1}$ / $K_M$ 10 nM", 1.0, 10e-9),
    ("crRNA pooling\n$k_{cat}$ 10 s$^{-1}$ / $K_M$ 10 nM", 10.0, 10e-9),
    ("Inhibitors\n$k_{cat}$ 1 s$^{-1}$ / $K_M$ 100 nM", 1.0, 100e-9),
    ("Decreased temperature\n$k_{cat}$ 0.1 s$^{-1}$ / $K_M$ 1 nM", 0.1, 1e-9),
]
OUTPUT = Path(__file__).parent / "output" / "cas12a-diagnostics-kinetics.webp"
BACKGROUND, TEXT, MUTED = "#1e1e1e", "#d4d4d4", "#9d9d9d"  # the dark theme of the site that shows the note


def main() -> None:
    """Write the figure to OUTPUT."""
    sns.set_theme(
        style="ticks",
        rc={
            "figure.facecolor": BACKGROUND,
            "axes.facecolor": BACKGROUND,
            "text.color": TEXT,
            "axes.labelcolor": TEXT,
            "axes.edgecolor": MUTED,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
        },
    )
    # The figure uses jet, not the seaborn colorblind palette, to match the colors of the paper.
    # Black shows where there is no result in 60 min.
    colors = plt.get_cmap("jet").with_extremes(over="black")
    # The grid starts above 0, because the solution divides by tau.
    activation_minutes = np.linspace(
        start=0.01,
        stop=60,
        num=400,
    )
    target_picomolar = np.logspace(
        start=-1,
        stop=1,
        num=400,
    )
    tau, target = np.meshgrid(activation_minutes * 60, target_picomolar * 1e-12)

    fig, axes = plt.subplots(
        nrows=2,
        ncols=2,
        figsize=(8, 6.4),
        sharex=True,
        sharey=True,
        layout="constrained",
    )
    # One color scale for the four panels and the color bar.
    scale = ScalarMappable(
        norm=Normalize(
            vmin=0,
            vmax=60,
        ),
        cmap=colors,
    )
    for ax, (title, kcat, km) in zip(axes.flat, PANELS, strict=True):
        minutes = (
            time_to_result(
                target=target,
                tau=tau,
                kcat=kcat,
                km=km,
            )
            / 60
        )
        ax.pcolormesh(
            activation_minutes,
            target_picomolar,
            minutes,
            cmap=scale.cmap,
            norm=scale.norm,
        )
        ax.set(
            yscale="log",
            title=title,
        )
        ax.yaxis.set_major_formatter("{x:g}")
    fig.supxlabel(
        t="Activation time (min)",
        color=TEXT,
    )
    fig.supylabel(
        t="Target (pM)",
        color=TEXT,
    )
    fig.colorbar(
        mappable=scale,
        ax=axes,
        label="Time to result (min)",
        extend="max",
        ticks=[0, 20, 40, 60],
    )
    OUTPUT.parent.mkdir(exist_ok=True)
    fig.savefig(
        fname=OUTPUT,
        dpi=200,
    )


if __name__ == "__main__":
    main()
