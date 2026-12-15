"""Plot the recorded Ultralytics training history (results.csv) - nothing is computed or smoothed.

  python scripts/plot_training_curves.py --csv models/candidates/results.csv --out docs/pio/figures/training_curves.png
"""
import argparse
import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

A, B, INK, GRID = "#2f6fb5", "#d9822b", "#33383d", "#e4e6e8"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="models/candidates/results.csv")
    ap.add_argument("--out", default="docs/pio/figures/training_curves.png")
    ap.add_argument("--title", default="poultryscan_pio_yolo_v1: recorded training history (val = prepared PIO val split)")
    args = ap.parse_args()
    with open(args.csv, encoding="utf-8") as fh:
        rows = [{k.strip(): float(v) for k, v in r.items()} for r in csv.DictReader(fh)]
    ep = [r["epoch"] for r in rows]

    fig, ax = plt.subplots(2, 3, figsize=(13, 7.2), dpi=130)

    def panel(a, title, series, ylim=None, legloc="upper right"):
        for key, label, colour in series:
            a.plot(ep, [r[key] for r in rows], color=colour, lw=2, label=label)
        a.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
        a.grid(axis="y", color=GRID, lw=1)
        a.set_axisbelow(True)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.spines["left"].set_color(GRID)
        a.spines["bottom"].set_color(GRID)
        a.tick_params(colors=INK, labelsize=9)
        a.set_xlabel("epoch", color=INK, fontsize=9)
        if ylim:
            a.set_ylim(*ylim)
        if len(series) > 1:
            a.legend(frameon=False, fontsize=9, loc=legloc)

    panel(ax[0, 0], "Box loss", [("train/box_loss", "train", A), ("val/box_loss", "validation", B)])
    panel(ax[0, 1], "Classification loss", [("train/cls_loss", "train", A), ("val/cls_loss", "validation", B)])
    panel(ax[0, 2], "DFL loss", [("train/dfl_loss", "train", A), ("val/dfl_loss", "validation", B)])
    panel(ax[1, 0], "Precision and recall (val)", [("metrics/precision(B)", "precision", A), ("metrics/recall(B)", "recall", B)], (0, 1), "center right")
    panel(ax[1, 1], "mAP50 (val)", [("metrics/mAP50(B)", "mAP50", A)], (0, 1))
    panel(ax[1, 2], "mAP50-95 (val)", [("metrics/mAP50-95(B)", "mAP50-95", A)], (0, 1))
    fig.suptitle(args.title, fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(args.out)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
