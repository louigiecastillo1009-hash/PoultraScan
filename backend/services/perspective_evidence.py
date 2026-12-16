"""Perspective-ambiguity evidence for a group scan (diagnostic only; it NEVER changes a weight).

The research-panel question: two chickens of different weight can occupy the same area of the photo when the lighter one is
closer to the camera. Apparent size alone therefore cannot separate them, and relative depth alone cannot turn pixels into
centimetres or kilograms. This module records, per scan, WHICH chickens are in that ambiguous situation so the result can
say so honestly. It uses only values the scan already measured:

  * the chicken's silhouette share of the photo (``mask_area_fraction``, pixels, uncalibrated)
  * its relative inverse depth from Depth Anything V2 (``median_relative_depth``; larger = nearer; unitless; normalised
    inside this one photo, so it is only comparable between chickens of the SAME photo)

It does not multiply or divide any weight by depth, does not convert depth to a distance, and does not assume that a
farther chicken is heavier. A marker, when one exists, is reported as a scale for the surface it lies on only.
"""
from __future__ import annotations

SIMILAR_AREA_RATIO = 0.80      # smaller/larger silhouette >= 0.80 counts as "similar apparent size"
MIN_DEPTH_GAP = 0.15           # on the photo's own 0-1 relative scale: smaller gaps are within depth-map noise


def _seg_of(chicken) -> dict:
    import json
    try:
        return json.loads(chicken.mask_features) if getattr(chicken, "mask_features", None) else {}
    except (TypeError, ValueError):
        return {}


def per_chicken(chickens) -> list[dict]:
    rows = []
    for i, ch in enumerate(chickens):
        seg = _seg_of(ch)
        depth = seg.get("depth") or {}
        reliable = bool(seg.get("reliable"))
        d_ok = bool(depth.get("available")) and reliable
        rows.append({
            "chicken_id": getattr(ch, "id", None), "position": i,
            "apparent_area_fraction": seg.get("mask_area_fraction") if reliable else None,
            "relative_depth": depth.get("median_relative_depth") if d_ok else None,
            "depth_spread": depth.get("relative_depth_spread") if d_ok else None,
            "depth_valid": d_ok, "outline_reliable": reliable,
            "touches_edge": bool(seg.get("touches_edge")) if reliable else None,
            "marker_scale": getattr(ch, "scale_px_per_cm", None) is not None,
        })
    return rows


def analyse(chickens) -> dict:
    """{'chickens': [...], 'ambiguous_pairs': [...], 'depth_order': [chicken_id nearest->farthest], 'notes': [...]}."""
    rows = per_chicken(chickens)
    usable = [r for r in rows if r["apparent_area_fraction"] and r["relative_depth"] is not None]
    pairs = []
    for a in range(len(usable)):
        for b in range(a + 1, len(usable)):
            x, y = usable[a], usable[b]
            small, large = sorted((x["apparent_area_fraction"], y["apparent_area_fraction"]))
            gap = abs(x["relative_depth"] - y["relative_depth"])
            if large > 0 and small / large >= SIMILAR_AREA_RATIO and gap >= MIN_DEPTH_GAP:
                near, far = (x, y) if x["relative_depth"] > y["relative_depth"] else (y, x)
                pairs.append({"nearer_chicken_id": near["chicken_id"], "farther_chicken_id": far["chicken_id"],
                              "area_ratio": round(small / large, 3), "relative_depth_gap": round(gap, 3)})
    order = [r["chicken_id"] for r in sorted(usable, key=lambda r: -r["relative_depth"])]
    notes = []
    if pairs:
        notes.append("Some chickens look the same size in the photo but sit at different distances from the camera, so "
                     "apparent size alone cannot tell their weights apart. Their weight is not adjusted for this; treat the "
                     "estimates as approximate.")
    if any(r["marker_scale"] for r in rows):
        notes.append("A marker scale applies only to the surface the marker lies on, not to every chicken.")
    return {"method": "relative_depth_context_v1", "adjusts_weight": False, "metric_depth": False,
            "chickens": rows, "depth_order_nearest_first": order, "ambiguous_pairs": pairs, "notes": notes,
            "limitations": ["relative_depth_is_not_distance", "comparable_within_this_photo_only",
                            "does_not_establish_physical_size_or_weight"]}


def context_enabled() -> bool:
    """EXPERIMENTAL, default OFF (SCAN_DEPTH_CONTEXT_NOTES=true): add relative-depth context to each chicken's note for the
    existing visual weight request. It adds words to the same batched request (no extra call) and changes no formula."""
    import os
    return os.getenv("SCAN_DEPTH_CONTEXT_NOTES", "false").strip().lower() in ("1", "true", "yes", "on")


def context_notes(chickens) -> list[str | None]:
    """One plain-language sentence per chicken (None when this chicken has no reliable depth). Relative ordering inside this
    one photo only; never a distance, never a correction factor."""
    info = analyse(chickens)
    order = info["depth_order_nearest_first"]
    paired = {i for p in info["ambiguous_pairs"] for i in (p["nearer_chicken_id"], p["farther_chicken_id"])}
    out = []
    for ch in chickens:
        cid = getattr(ch, "id", None)
        if cid not in order:
            out.append(None)
            continue
        s = (f"depth context (relative, this photo only, not a distance): nearest-to-farthest position {order.index(cid) + 1} "
             f"of {len(order)}; apparent size depends on distance, so do not judge weight from size alone")
        if cid in paired:
            s += "; another chicken here looks the same size at a different relative depth"
        out.append(s)
    return out
