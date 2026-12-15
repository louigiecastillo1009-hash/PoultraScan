"""Detection and counting metrics (pure numpy; no model, no dataset). Used by evaluate_pio_detector.py so the SAME code
scores the existing detector and every candidate. Boxes are (x1, y1, x2, y2) in pixels; predictions carry a confidence.
"""
from __future__ import annotations

import numpy as np

IOU_THRESHOLDS = np.round(np.arange(0.5, 0.96, 0.05), 2)


def iou_matrix(pred: np.ndarray, gt: np.ndarray) -> np.ndarray:
    """(P, 4) x (G, 4) -> (P, G) IoU."""
    if len(pred) == 0 or len(gt) == 0:
        return np.zeros((len(pred), len(gt)))
    ix1 = np.maximum(pred[:, None, 0], gt[None, :, 0])
    iy1 = np.maximum(pred[:, None, 1], gt[None, :, 1])
    ix2 = np.minimum(pred[:, None, 2], gt[None, :, 2])
    iy2 = np.minimum(pred[:, None, 3], gt[None, :, 3])
    inter = np.clip(ix2 - ix1, 0, None) * np.clip(iy2 - iy1, 0, None)
    area_p = (pred[:, 2] - pred[:, 0]) * (pred[:, 3] - pred[:, 1])
    area_g = (gt[:, 2] - gt[:, 0]) * (gt[:, 3] - gt[:, 1])
    union = area_p[:, None] + area_g[None, :] - inter
    return np.where(union > 0, inter / union, 0.0)


def match(pred: np.ndarray, conf: np.ndarray, gt: np.ndarray, thr: float):
    """Greedy one-to-one matching, highest confidence first. Returns (tp_flags aligned with `pred`, matched_gt mask,
    duplicate_flags). A duplicate is an unmatched prediction that overlaps an ALREADY matched chicken (IoU >= thr), i.e.
    the same bird counted twice; every other unmatched prediction is a false positive."""
    order = np.argsort(-conf, kind="stable")
    ious = iou_matrix(pred, gt)
    tp = np.zeros(len(pred), bool)
    dup = np.zeros(len(pred), bool)
    used = np.zeros(len(gt), bool)
    for i in order:
        if len(gt) == 0:
            break
        row = np.where(used, -1.0, ious[i])
        j = int(np.argmax(row))
        if row[j] >= thr:
            tp[i], used[j] = True, True
        elif ious[i].max(initial=0.0) >= thr:      # best candidate was taken: same chicken seen again
            dup[i] = True
    return tp, used, dup


def average_precision(tp_sorted: np.ndarray, n_gt: int) -> float:
    """101-point interpolated AP (COCO style) from true-positive flags already sorted by descending confidence."""
    if n_gt == 0:
        return float("nan")
    if len(tp_sorted) == 0:
        return 0.0
    ctp = np.cumsum(tp_sorted)
    cfp = np.cumsum(~tp_sorted)
    recall = ctp / n_gt
    precision = ctp / np.maximum(ctp + cfp, 1)
    precision = np.maximum.accumulate(precision[::-1])[::-1]       # monotone envelope
    grid = np.linspace(0, 1, 101)
    idx = np.searchsorted(recall, grid, side="left")
    sampled = np.where(idx < len(precision), precision[np.minimum(idx, len(precision) - 1)], 0.0)
    return float(sampled.mean())


def detection_metrics(images: list[dict], operating_conf: float) -> dict:
    """images: [{"pred": (P,4), "conf": (P,), "gt": (G,4)}]. Returns mAP50, mAP50-95 (from ALL predictions) and
    precision / recall / F1 / missed / duplicates / false positives at the operating confidence threshold (IoU 0.5)."""
    n_gt = int(sum(len(im["gt"]) for im in images))
    ap = {}
    for thr in IOU_THRESHOLDS:
        flags, confs = [], []
        for im in images:
            tp, _, _ = match(im["pred"], im["conf"], im["gt"], float(thr))
            flags.append(tp)
            confs.append(im["conf"])
        conf_all = np.concatenate(confs) if confs else np.zeros(0)
        tp_all = np.concatenate(flags) if flags else np.zeros(0, bool)
        order = np.argsort(-conf_all, kind="stable")
        ap[float(thr)] = average_precision(tp_all[order], n_gt)

    tp_n = fp_n = dup_n = missed = pred_n = 0
    for im in images:
        keep = im["conf"] >= operating_conf
        pred, conf = im["pred"][keep], im["conf"][keep]
        tp, used, dup = match(pred, conf, im["gt"], 0.5)
        tp_n += int(tp.sum())
        dup_n += int(dup.sum())
        fp_n += int((~tp & ~dup).sum())
        missed += int((~used).sum()) if len(im["gt"]) else 0
        pred_n += len(pred)
    precision = tp_n / pred_n if pred_n else None
    recall = tp_n / n_gt if n_gt else None
    f1 = (2 * precision * recall / (precision + recall)) if precision and recall else (0.0 if n_gt else None)
    return {"images": len(images), "gt_chickens": n_gt, "predictions": pred_n, "operating_confidence": operating_conf,
            "precision": precision, "recall": recall, "f1": f1, "mAP50": ap[0.5],
            "mAP50_95": float(np.nanmean(list(ap.values()))) if n_gt else None,
            "true_positives": tp_n, "false_positives": fp_n, "duplicate_detections": dup_n, "missed_chickens": missed}


def counting_metrics(pairs: list[tuple[int, int]]) -> dict:
    """pairs of (actual, predicted) counts per image."""
    if not pairs:
        return {"images": 0}
    actual = np.array([a for a, _ in pairs])
    pred = np.array([p for _, p in pairs])
    err = pred - actual
    return {"images": len(pairs), "exact_count_accuracy": float((err == 0).mean()), "mae": float(np.abs(err).mean()),
            "bias": float(err.mean()), "undercounted_images": int((err < 0).sum()), "overcounted_images": int((err > 0).sum())}


def counting_by_actual(pairs: list[tuple[int, int]], limit: int = 6) -> dict:
    out = {}
    for n in range(1, limit + 1):
        sub = [(a, p) for a, p in pairs if a == n]
        out[str(n)] = counting_metrics(sub) if sub else {"images": 0}
    over = [(a, p) for a, p in pairs if a > limit]
    out[f">{limit}"] = counting_metrics(over) if over else {"images": 0}
    return out


def over_limit_detection(pairs: list[tuple[int, int]], limit: int = 6) -> dict:
    """Can the system tell that a scene has MORE than `limit` chickens (and not cry wolf at <= limit)?"""
    over = [(a, p) for a, p in pairs if a > limit]
    within = [(a, p) for a, p in pairs if 1 <= a <= limit]
    return {"limit": limit, "images_over_limit": len(over), "images_within_limit": len(within),
            "over_limit_detected": (sum(p > limit for _, p in over) / len(over)) if over else None,
            "false_over_limit_alarms": (sum(p > limit for _, p in within) / len(within)) if within else None}
