"""Redraw the figures from the saved tables without repeating the simulations."""
import argparse
from pathlib import Path

import numpy as np

import calibration_plot
import distance_plot
import figure
import grid_plot


def render(pdf=False):
    root = Path("results")
    figure.plot(root)  # The three-qubit example always includes a PDF.
    for name, module in (("distance", distance_plot), ("calibration", calibration_plot)):
        rows = np.loadtxt(root/f"{name}.csv", delimiter=",", skiprows=1)
        module.plot(rows, root/f"{name}.png", pdf=pdf)
    grid_plot.plot(pdf)
    grid_plot.spread(pdf)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also export all figures as PDFs")
    render(parser.parse_args().pdf)
