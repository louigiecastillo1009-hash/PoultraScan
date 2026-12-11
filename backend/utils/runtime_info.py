"""Process memory and container limit, for diagnosing out-of-memory restarts. No secrets, no images."""
from __future__ import annotations

import os

_CGROUP_FILES = ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes")


def rss_mb() -> float | None:
    try:
        import psutil
        return round(psutil.Process().memory_info().rss / 1e6, 1)
    except Exception:  # noqa: BLE001 - diagnostics must never break a request
        return None


def memory_limit_mb() -> float | None:
    """Container memory limit (cgroup), or None when unlimited/unknown (e.g. a developer laptop)."""
    for path in _CGROUP_FILES:
        try:
            raw = open(path, encoding="ascii").read().strip()
        except OSError:
            continue
        if raw.isdigit() and int(raw) < 1 << 50:   # cgroup v1 reports a huge number for 'no limit'
            return round(int(raw) / 1e6, 1)
    return None


def snapshot() -> dict:
    rss, limit = rss_mb(), memory_limit_mb()
    return {"rss_mb": rss, "memory_limit_mb": limit,
            "rss_percent_of_limit": round(100 * rss / limit, 1) if rss and limit else None,
            "cpu_count": os.cpu_count()}
