"""Execute the code cells of train_gel_v2.ipynb in order, in one namespace (no Jupyter needed). Laptop CPU smoke/resume proof ONLY.

    python training/gel_v2/run_notebook_locally.py --dataset datasets/prepared/poultryscan_gel_v2_experimental --workdir C:/tmp/gelv2_smoke \
        --env GELV2_RUN_MODE=smoke GELV2_SMOKE_EPOCHS=2 GELV2_STOP_AFTER_EPOCH=1
    python training/gel_v2/run_notebook_locally.py ... --env GELV2_RUN_MODE=smoke GELV2_SMOKE_EPOCHS=2 GELV2_RESUME=1     # genuine resume

Does not produce a candidate model. Also reads selection_rule.yaml from this folder (copy it where the notebook can find it).
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--weights-dir", default="")
    ap.add_argument("--env", nargs="*", default=[], help="KEY=VALUE pairs (GELV2_RUN_MODE, GELV2_RESUME, ...)")
    args = ap.parse_args()
    os.environ.update({"GELV2_ALLOW_CPU": "1", "GELV2_DATASET_DIR": os.path.abspath(args.dataset), "GELV2_WORKDIR": os.path.abspath(args.workdir),
                       "GELV2_WEIGHTS_DIR": args.weights_dir})
    os.environ.update(dict(kv.split("=", 1) for kv in args.env))
    os.chdir(HERE)                                   # so `selection_rule.yaml` is found next to the notebook, as on Kaggle when uploaded alongside
    nb = json.load(open(os.path.join(HERE, "train_gel_v2.ipynb"), encoding="utf-8"))
    ns = {"__name__": "__main__"}
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        print(f"--- cell {i} ---", flush=True)
        exec(compile("".join(cell["source"]), f"<cell {i}>", "exec"), ns)
    return 0


if __name__ == "__main__":
    sys.exit(main())
