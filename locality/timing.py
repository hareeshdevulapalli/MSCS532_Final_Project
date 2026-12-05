"""timing.py - a small, careful timer (median of repeats, GC paused)."""

from __future__ import annotations

import gc
import statistics
import time


def bench(fn, repeat: int = 5, warmup: int = 1, min_time: float = 0.0):
    """Run fn() `warmup` times untimed, then `repeat` timed runs.

    If one call is shorter than `min_time` seconds, each timed run calls fn()
    in a loop until min_time has passed and reports the per-call average, so
    very fast kernels are not lost in timer resolution.  Returns a dict with
    median / min / max seconds per call.
    """
    for _ in range(warmup):
        fn()
    samples = []
    was_enabled = gc.isenabled()
    gc.disable()
    try:
        for _ in range(repeat):
            calls, start = 0, time.perf_counter()
            while True:
                fn()
                calls += 1
                elapsed = time.perf_counter() - start
                if elapsed >= min_time:
                    break
            samples.append(elapsed / calls)
    finally:
        if was_enabled:
            gc.enable()
    return {"median": statistics.median(samples), "min": min(samples), "max": max(samples)}
