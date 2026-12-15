"""Execute the code cells of train_pio_yolo.ipynb in order, in one namespace (no Jupyter needed).

Used ONLY to prove the notebook's plumbing on a laptop CPU in SMOKE mode before spending Kaggle GPU time:

    python training/pio/run_notebook_locally.py --dataset datasets/prepared/pio_detection \
        --weights models/chicken_counter.pt --workdir C:/tmp/pio_smoke

It sets the same environment variables the notebook reads. A smoke run trains for ONE epoch on a few percent of the
training set: it checks the data, config, export and parity code. It does not produce a candidate model.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--weights", default="yolov8n.pt", help="base weights (a local .pt avoids a download)")
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--mode", default="smoke", choices=["smoke", "full"])
    args = ap.parse_args()
    os.environ.update({"PIO_RUN_MODE": args.mode, "PIO_ALLOW_CPU": "1", "PIO_BASE_WEIGHTS": os.path.abspath(args.weights) if os.path.exists(args.weights) else args.weights,
                       "PIO_DATASET_DIR": os.path.abspath(args.dataset), "PIO_WORKDIR": os.path.abspath(args.workdir)})
    nb = json.load(open(os.path.join(HERE, "train_pio_yolo.ipynb"), encoding="utf-8"))
    ns = {"__name__": "__main__"}
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        print(f"--- cell {i} ---", flush=True)
        exec(compile("".join(cell["source"]), f"<cell {i}>", "exec"), ns)
    return 0


if __name__ == "__main__":
    sys.exit(main())
