"""Counting / detection evaluator shared by the Kaggle notebook (inlined by build_notebook.py) and the laptop baseline script.

One implementation so baseline numbers (original / PIO V1) and GEL-V2 validation numbers are computed identically:
greedy one-to-one IoU matching by descending confidence at a FIXED (conf, NMS) setting. Not the deployment threshold, not mAP.
"""
import collections
import os

import numpy as np


def read_gt(img_path):
    import cv2
    norm = img_path.replace(chr(92), "/")                      # Windows or POSIX separators
    lab = norm.replace("/images/", "/labels/").rsplit(".", 1)[0] + ".txt"
    h, w = cv2.imread(img_path).shape[:2]
    out = []
    for ln in open(lab):
        p = ln.split()
        if len(p) == 5:
            xc, yc, bw, bh = (float(v) for v in p[1:])
            out.append([(xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h])
    return np.array(out, float).reshape(-1, 4)


def iou_mat(a, b):
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    aa = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]); bb = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / (aa[:, None] + bb[None, :] - inter + 1e-9)


def count_eval(model, src, list_name, imgsz=640, device="cpu", conf=0.35, iou=0.5, match_iou=0.5, max_images=None):
    paths = [os.path.join(src, ln.strip()[2:]) for ln in open(os.path.join(src, list_name)) if ln.strip()]
    if max_images:
        paths = paths[:max_images]
    tp = fp = fn = 0
    per = collections.defaultdict(lambda: [0, 0, 0.0, 0])
    neg_fp = neg_n = 0
    for p in paths:
        gt = read_gt(p)
        r = model.predict(p, imgsz=imgsz, conf=conf, iou=iou, device=device, verbose=False, max_det=300)[0].boxes
        pr = r.xyxy.cpu().numpy(); sc = r.conf.cpu().numpy(); pr = pr[np.argsort(-sc)]
        m = iou_mat(pr, gt); used = set(); ok = 0
        for i in range(len(pr)):
            j = int(np.argmax(m[i])) if m.shape[1] else -1
            if j >= 0 and m[i, j] >= match_iou and j not in used:
                used.add(j); ok += 1
        tp += ok; fp += len(pr) - ok; fn += len(gt) - ok
        key = "0" if len(gt) == 0 else str(len(gt)) if len(gt) <= 6 else ">6"
        e = per[key]; e[0] += 1; e[1] += int(len(pr) == len(gt)); e[2] += abs(len(pr) - len(gt)); e[3] += len(pr) - len(gt)
        if len(gt) == 0:
            neg_n += 1; neg_fp += int(len(pr) > 0)
    prec = tp / max(1, tp + fp); rec = tp / max(1, tp + fn); f1 = 2 * prec * rec / max(1e-9, prec + rec)
    n16 = sum(per[str(k)][0] for k in range(1, 7)); ex16 = sum(per[str(k)][1] for k in range(1, 7)) / max(1, n16)
    return {"images": len(paths), "precision": prec, "recall": rec, "f1": f1, "tp": tp, "fp": fp, "missed": fn, "exact_count_1to6": ex16,
            "by_group": {k: {"images": v[0], "exact": v[1] / v[0], "mae": v[2] / v[0], "bias": v[3] / v[0]} for k, v in sorted(per.items()) if v[0]},
            "negative_images_with_any_detection": f"{neg_fp}/{neg_n}"}
