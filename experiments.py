"""
experiments.py - runs experiments E1-E7 and writes CSV files plus log.txt.

    python3 experiments.py            full run  -> results/
    python3 experiments.py --quick    small run -> results/quick/  (a few seconds)

E1  layout comparison: 6 particle layouts x 3 kernels x several N
E2  memory footprint per particle of each layout (tracemalloc)
E3  linked list walked in allocation order vs shuffled order, pure Python
E4  stride sweep over a 256 MB array (cache-line utilisation)
E5  working-set sweep: sequential vs random gather, 16 KB .. 512 MB
E6  traversal order (row vs column) and blocked transpose tile sweep
E7  unstructured-mesh stencil: random vs lexicographic vs Morton numbering
"""

from __future__ import annotations

import argparse
import csv
import os
import platform
import sys
import time
import tracemalloc

import numpy as np

from locality import layouts, patterns
from locality.timing import bench

BASE = os.path.dirname(os.path.abspath(__file__))


class Log:
    def __init__(self, path):
        self.f = open(path, "w")

    def __call__(self, *parts):
        text = " ".join(str(p) for p in parts)
        print(text, flush=True)
        self.f.write(text + "\n")
        self.f.flush()


def write_csv(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# --------------------------------------------------------------------------- E1


def e1_layouts(out, log, sizes, repeat):
    log("\nE1  layout comparison (seconds per call, median; ns per particle in brackets)")
    rows = []
    for n in sizes:
        state = layouts.make_state(n)
        for key, make in layouts.ALL_LAYOUTS.items():
            lay = make(state)
            for kernel in ("kinetic_energy", "total_mass", "step"):
                fn = getattr(lay, kernel)
                call = (lambda f=fn: f(1e-3)) if kernel == "step" else fn
                t = bench(call, repeat=repeat, min_time=0.05)
                rows.append({"n": n, "layout": key, "kernel": kernel,
                             "seconds": t["median"], "ns_per_particle": t["median"] / n * 1e9})
            del lay
        for kernel in ("kinetic_energy", "total_mass", "step"):
            base = next(r for r in rows if r["n"] == n and r["layout"] == "linked_shuffled" and r["kernel"] == kernel)
            line = [f"  N={n:>9,} {kernel:<15}"]
            for key in layouts.ALL_LAYOUTS:
                r = next(r for r in rows if r["n"] == n and r["layout"] == key and r["kernel"] == kernel)
                line.append(f"{key}={r['ns_per_particle']:.1f}ns")
            soa = next(r for r in rows if r["n"] == n and r["layout"] == "soa" and r["kernel"] == kernel)
            line.append(f"| SoA speedup vs shuffled list x{base['seconds'] / soa['seconds']:.0f}")
            log(" ".join(line))
    write_csv(os.path.join(out, "e1_layouts.csv"), rows)
    return rows


# --------------------------------------------------------------------------- E2


def e2_memory(out, log, n):
    log(f"\nE2  memory footprint, N={n:,} (bytes per particle, from tracemalloc)")
    state = layouts.make_state(n)
    rows = []
    for key, make in layouts.ALL_LAYOUTS.items():
        if key == "linked_shuffled":
            continue
        tracemalloc.start()
        base = tracemalloc.get_traced_memory()[0]
        lay = make(state)
        used = tracemalloc.get_traced_memory()[0] - base
        tracemalloc.stop()
        if key == "soa":
            used -= lay._tmp.nbytes          # scratch buffer is not particle data
        rows.append({"layout": key, "bytes_per_particle": used / n})
        log(f"  {layouts.LABEL[key]:<32} {used / n:7.1f} B")
        del lay
    log("  (raw payload is 7 float64 = 56 B per particle)")
    write_csv(os.path.join(out, "e2_memory.csv"), rows)
    return rows


# --------------------------------------------------------------------------- E3


def e3_linked(out, log, sizes, repeat):
    log("\nE3  pure-Python linked list: allocation order vs shuffled order (total_mass, ns per node)")
    rows = []
    for n in sizes:
        state = layouts.make_state(n)
        res = {}
        for shuffled in (False, True):
            lay = layouts.LinkedParticles(state, shuffled=shuffled)
            t = bench(lay.total_mass, repeat=repeat, min_time=0.05)
            res[shuffled] = t["median"] / n * 1e9
            del lay
        lst = layouts.ObjectParticles(state)
        t = bench(lst.total_mass, repeat=repeat, min_time=0.05)
        res["list"] = t["median"] / n * 1e9
        del lst
        rows.append({"n": n, "ordered_ns": res[False], "shuffled_ns": res[True], "list_ns": res["list"],
                     "slowdown": res[True] / res[False]})
        log(f"  N={n:>9,}  ordered {res[False]:6.1f} ns   shuffled {res[True]:6.1f} ns   "
            f"(x{res[True] / res[False]:.2f})   list of objects {res['list']:6.1f} ns")
    write_csv(os.path.join(out, "e3_linked.csv"), rows)
    return rows


# --------------------------------------------------------------------------- E4


def e4_stride(out, log, n_elems, repeat):
    log(f"\nE4  stride sweep over {n_elems * 8 / 2**20:.0f} MB float64 array (ns per element read)")
    a = np.random.default_rng(0).random(n_elems)
    rows = []
    for stride in (1, 2, 4, 8, 16, 32, 64, 128):
        t = bench(lambda s=stride: patterns.strided_sum(a, s), repeat=repeat, min_time=0.05)
        reads = len(range(0, n_elems, stride))
        ns = t["median"] / reads * 1e9
        lines = min(reads, n_elems * 8 // 128)        # distinct 128-byte lines touched
        rows.append({"stride": stride, "bytes_apart": stride * 8, "ns_per_element": ns,
                     "useful_fraction": min(1.0, 128 / (stride * 8)) if stride * 8 <= 128 else 8 / 128,
                     "lines_touched": lines})
        log(f"  stride {stride:>3} ({stride * 8:>4} B apart)  {ns:6.2f} ns/element")
    del a
    write_csv(os.path.join(out, "e4_stride.csv"), rows)
    return rows


# --------------------------------------------------------------------------- E5


def e5_working_set(out, log, sizes_bytes, repeat):
    log("\nE5  working-set sweep: gather a[idx] with sequential vs random idx (ns per element)")
    rows = []
    rng = np.random.default_rng(1)
    for nbytes in sizes_bytes:
        n = nbytes // 8
        a = rng.random(n)
        seq = np.arange(n, dtype=np.int64)
        rnd = rng.permutation(n).astype(np.int64)
        reps = max(1, (1 << 24) // n)                 # keep every point >= ~16M element reads
        t_seq = bench(lambda: [patterns.gather_sum(a, seq) for _ in range(reps)], repeat=repeat)
        t_rnd = bench(lambda: [patterns.gather_sum(a, rnd) for _ in range(reps)], repeat=repeat)
        s_ns = t_seq["median"] / (n * reps) * 1e9
        r_ns = t_rnd["median"] / (n * reps) * 1e9
        rows.append({"bytes": nbytes, "seq_ns": s_ns, "rand_ns": r_ns, "ratio": r_ns / s_ns})
        log(f"  {nbytes / 1024:>10,.0f} KB   sequential {s_ns:6.2f}   random {r_ns:6.2f}   x{r_ns / s_ns:5.2f}")
        del a, seq, rnd
    write_csv(os.path.join(out, "e5_working_set.csv"), rows)
    return rows


# --------------------------------------------------------------------------- E6


def e6_traversal(out, log, n, tiles, repeat):
    log(f"\nE6  traversal order and blocking on a {n}x{n} float64 matrix ({n * n * 8 / 2**20:.0f} MB)")
    m = np.random.default_rng(2).random((n, n))
    rows = []
    t_row = bench(lambda: patterns.row_sum(m), repeat=repeat)
    t_col = bench(lambda: patterns.col_sum(m), repeat=repeat)
    rows.append({"variant": "row-wise sum", "tile": "", "seconds": t_row["median"]})
    rows.append({"variant": "column-wise sum", "tile": "", "seconds": t_col["median"]})
    log(f"  row-wise sum    {t_row['median'] * 1e3:8.1f} ms")
    log(f"  column-wise sum {t_col['median'] * 1e3:8.1f} ms   (x{t_col['median'] / t_row['median']:.1f} slower)")

    dst = np.empty_like(m)
    t_copy = bench(lambda: np.copyto(dst, m), repeat=repeat)
    rows.append({"variant": "plain copy (lower bound)", "tile": "", "seconds": t_copy["median"]})
    log(f"  plain copy (no transpose, lower bound) {t_copy['median'] * 1e3:8.1f} ms")
    t_naive = bench(lambda: patterns.transpose_naive(m, dst), repeat=repeat)
    rows.append({"variant": "naive transpose", "tile": "", "seconds": t_naive["median"]})
    log(f"  naive transpose  {t_naive['median'] * 1e3:8.1f} ms")
    t_np = bench(lambda: np.copyto(dst, m.T), repeat=repeat)
    rows.append({"variant": "NumPy copyto(m.T)", "tile": "", "seconds": t_np["median"]})
    log(f"  NumPy copyto(m.T) {t_np['median'] * 1e3:8.1f} ms")
    for tile in tiles:
        t = bench(lambda tl=tile: patterns.transpose_blocked(m, dst, tl), repeat=repeat)
        rows.append({"variant": "blocked transpose", "tile": tile, "seconds": t["median"]})
        log(f"  blocked tile {tile:>4}  {t['median'] * 1e3:8.1f} ms   (x{t_naive['median'] / t['median']:.2f} vs naive)")
    del m, dst
    write_csv(os.path.join(out, "e6_traversal.csv"), rows)
    return rows


# --------------------------------------------------------------------------- E7


def e7_mesh(out, log, n, repeat):
    nodes = n ** 3
    log(f"\nE7  6-point stencil on a {n}^3 = {nodes:,}-node mesh, three numberings")
    nbr = patterns.lattice_neighbors(n)
    x = np.random.default_rng(3).random(nodes)
    reference = patterns.laplacian(nbr, x)
    rows = []
    rng = np.random.default_rng(4)
    orders = {
        "random": rng.permutation(nodes),
        "lexicographic": np.arange(nodes),
        "morton": None,
    }
    t0 = time.perf_counter()
    orders["morton"] = patterns.morton_order(n)
    morton_cost = time.perf_counter() - t0

    # Start from the scrambled mesh, as if it came out of a mesh generator in
    # arbitrary order, then measure the stencil under each numbering.
    scr_nbr, scr_x, _ = patterns.renumber(nbr, x, orders["random"])
    for name, order in orders.items():
        new_nbr, new_x, inv = patterns.renumber(nbr, x, order)
        assert np.allclose(patterns.laplacian(new_nbr, new_x)[inv], reference)
        t = bench(lambda a=new_nbr, b=new_x: patterns.laplacian(a, b), repeat=repeat)
        # share of neighbour reads that fall within 4 KB (one memory page) of the
        # node itself - a direct measure of how local the stencil's reads are
        dist = np.abs(new_nbr - np.arange(nodes)[:, None]) * 8
        near = float(np.mean(dist < 4096))
        rows.append({"numbering": name, "seconds": t["median"],
                     "ns_per_node": t["median"] / nodes * 1e9, "near_fraction": near})
        log(f"  {name:<14} {t['median'] * 1e3:8.1f} ms  ({t['median'] / nodes * 1e9:5.1f} ns/node)  "
            f"neighbour reads within 4 KB: {near * 100:5.1f}%")

    # one-off cost of reordering a scrambled mesh (sort + permutation), for amortisation
    t0 = time.perf_counter()
    order = np.argsort(np.argsort(orders["random"]))   # recover lexicographic order from labels
    patterns.renumber(scr_nbr, scr_x, order)
    reorder_cost = time.perf_counter() - t0 + morton_cost
    rnd = rows[0]["seconds"]
    best = min(r["seconds"] for r in rows[1:])
    log(f"  reordering cost {reorder_cost * 1e3:.0f} ms -> pays for itself after "
        f"{reorder_cost / (rnd - best):.1f} stencil sweeps")
    rows.append({"numbering": "reorder_cost", "seconds": reorder_cost, "ns_per_node": "", "near_fraction": ""})
    del nbr, x
    write_csv(os.path.join(out, "e7_mesh.csv"), rows)
    return rows


# --------------------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="small sizes, output to results/quick/")
    args = ap.parse_args()

    out = os.path.join(BASE, "results", "quick" if args.quick else "")
    os.makedirs(out, exist_ok=True)
    log = Log(os.path.join(out, "log.txt"))
    log("Data locality optimization experiments")
    log(f"python {sys.version.split()[0]} | numpy {np.__version__} | {platform.platform()} | "
        f"{platform.processor() or platform.machine()}")
    started = time.perf_counter()

    if args.quick:
        e1_layouts(out, log, [1_000, 20_000], repeat=3)
        e2_memory(out, log, 20_000)
        e3_linked(out, log, [10_000, 100_000], repeat=3)
        e4_stride(out, log, 1 << 22, repeat=3)
        e5_working_set(out, log, [1 << 14, 1 << 20, 1 << 25], repeat=3)
        e6_traversal(out, log, 1024, [16, 64, 256], repeat=3)
        e7_mesh(out, log, 32, repeat=3)
    else:
        e1_layouts(out, log, [1_000, 10_000, 100_000, 1_000_000], repeat=5)
        e2_memory(out, log, 200_000)
        e3_linked(out, log, [1_000, 10_000, 100_000, 1_000_000, 4_000_000], repeat=5)
        e4_stride(out, log, 1 << 25, repeat=5)
        e5_working_set(out, log, [1 << k for k in range(14, 30)], repeat=5)
        e6_traversal(out, log, 4096, [8, 16, 32, 64, 128, 256, 512, 1024], repeat=5)
        e7_mesh(out, log, 128, repeat=5)

    log(f"\ntotal time {time.perf_counter() - started:.0f} s")


if __name__ == "__main__":
    main()
