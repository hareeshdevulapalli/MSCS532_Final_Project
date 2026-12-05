"""
plots.py - draws every figure for the report and slides from results/*.csv.

    python3 plots.py            reads results/, writes results/figures/*.png
"""

import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import plot_theme as T

T.apply(plt)
BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "results")
OUT = os.path.join(RES, "figures")
os.makedirs(OUT, exist_ok=True)
DPI = 220


def read(name):
    with open(os.path.join(RES, name)) as fh:
        return list(csv.DictReader(fh))


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def bar_labels(ax, bars, fmt, inside=False):
    for b in bars:
        v = b.get_width()
        ax.annotate(fmt(v), (v, b.get_y() + b.get_height() / 2), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=7.5, color=T.INK_SOFT)


# --------------------------------------------------------------------------- Fig 1: the study

def fig_study():
    causes = [("Algorithm / data structure", 73), ("Micro-architectural", 58),
              ("Inefficient parallelization", 15), ("Memory management", 13),
              ("Missing parallelism", 12), ("Concurrency control", 7),
              ("Logical error", 3), ("I/O", 2), ("Communication", 2), ("Compiler regression", 1)]
    fixes = [("Data structure change", 7), ("Tune kernel size", 6), ("Reorder memory refs", 5),
             ("Reduce GPU global memory", 5), ("Thread-aware access", 3), ("Blocking (tiling)", 2),
             ("Keep data in registers", 2), ("Prefetch / pinning", 2)]
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6), gridspec_kw={"width_ratios": [1.15, 1]})
    for ax, data, title, hi in (
            (axes[0], causes, "Root causes of 186 HPC performance bugs", {"Algorithm / data structure", "Micro-architectural"}),
            (axes[1], fixes, "Data-locality fixes (42 commits), by technique", {"Data structure change", "Reorder memory refs", "Blocking (tiling)"})):
        names = [d[0] for d in data][::-1]
        vals = [d[1] for d in data][::-1]
        colors = [T.PALETTE["contiguous"] if n in hi else "#b9b7b1" for n in names]
        bars = ax.barh(names, vals, color=colors, height=0.68)
        bar_labels(ax, bars, lambda v: f"{int(v)}")
        ax.set_title(title)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        ax.tick_params(axis="y", length=0)
    axes[0].set_xlabel("commits")
    axes[1].set_xlabel("commits (sub-types listed in the paper)")
    fig.text(0.0, -0.04, "Source: Azad et al. (2023), Fig. 2 and Section IV-A. Highlighted bars are the techniques this project implements.",
             fontsize=7, color=T.INK_SOFT)
    fig.tight_layout()
    save(fig, "fig1_study.png")


# --------------------------------------------------------------------------- Fig 2: layouts diagram

def box(ax, x, y, w, h, text="", fc="#ffffff", ec=T.AXIS, fs=7, color=T.INK, lw=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=fc, ec=ec, lw=lw))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color)


def arrow(ax, x0, y0, x1, y1, color=T.INK_SOFT, rad=0.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=7,
                                 lw=0.8, color=color, connectionstyle=f"arc3,rad={rad}"))


def fig_layouts():
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 11.2)
    ax.axis("off")
    ax.grid(False)
    rose, teal, saffron = T.PALETTE["pointer"], T.PALETTE["contiguous"], T.PALETTE["alt"]
    light_o, light_b = T.TINT["pointer"], T.TINT["contiguous"]

    def label(y, title, sub):
        ax.text(0.1, y + 0.55, title, fontsize=8.5, weight="semibold", color=T.INK, va="center")
        ax.text(0.1, y + 0.05, sub, fontsize=7, color=T.INK_SOFT, va="center")

    # 1 linked list
    y = 9.0
    label(y, "1  Linked list", "node -> next pointer; nodes anywhere in the heap")
    xs = [6.2, 13.0, 9.6, 16.4]          # list order jumps around memory
    for k, x in enumerate(xs):
        box(ax, x, y, 2.6, 0.8, f"node {k + 1}:  fields | next", fc=light_o, ec=rose, fs=6)
    for a, b in zip(xs, xs[1:]):
        if b > a:   # forward jump: arc over the top
            arrow(ax, a + 1.3, y + 0.8, b + 1.3, y + 0.8, color=rose, rad=-0.2)
        else:       # backward jump: arc underneath
            arrow(ax, a + 1.3, y, b + 1.3, y, color=rose, rad=-0.35)

    # 2 list of objects
    y = 6.3
    label(y, "2  Python list of objects", "contiguous array of pointers;")
    ax.text(0.1, y - 0.4, "each object and each float boxed separately", fontsize=7, color=T.INK_SOFT, va="center")
    for i in range(4):
        box(ax, 6.2 + i * 0.9, y + 0.3, 0.9, 0.6, f"ptr {i + 1}", fc=light_b, ec=teal, fs=6)
    ax.text(6.2 + 4 * 0.9 + 0.2, y + 0.6, "...", fontsize=9, color=T.INK_SOFT, va="center")
    targets = [10.6, 11.8, 14.2, 15.6]
    for i, tx in enumerate(targets):
        oy = [y - 0.5, y + 0.9, y - 1.25, y + 1.0][i]
        box(ax, tx - 0.05, oy, 1.6, 0.55, f"object {i + 1}", fc=light_o, ec=rose, fs=6)
        arrow(ax, 6.2 + i * 0.9 + 0.45, y + (0.3 if i % 2 == 0 else 0.9), tx, oy + 0.27,
              color=rose, rad=0.15 if i % 2 == 0 else -0.15)
    # 3 AoS
    y = 3.9
    label(y, "3  Array of structures (NumPy)", "one block of 56-byte records")
    fields = ["x", "y", "z", "vx", "vy", "vz", "m"]
    cw = 0.42
    for r in range(3):
        for k, f in enumerate(fields):
            box(ax, 6.2 + (r * 7 + k) * cw, y + 0.15, cw, 0.6, f, fc=light_b if f != "m" else T.TINT["highlight"],
                ec=teal, fs=5.5)
    ax.text(6.2 + 21 * cw + 0.2, y + 0.45, "...", fontsize=9, color=T.INK_SOFT, va="center")
    ax.text(6.2, y - 0.25, "total_mass() reads only m, but every cache line also carries 6 unused fields",
            fontsize=6.5, color=T.INK_SOFT, va="center")

    # 4 SoA
    y = 1.0
    label(y, "4  Structure of arrays (NumPy)", "one dense float64 array per field")
    rows = [("x", light_b), ("vx", light_b), ("m", T.TINT["highlight"])]
    for j, (f, fc) in enumerate(rows):
        yy = y + 1.2 - j * 0.65
        ax.text(5.9, yy + 0.27, f, fontsize=6.5, color=T.INK_SOFT, ha="right", va="center")
        for k in range(14):
            box(ax, 6.2 + k * cw, yy, cw, 0.5, "", fc=fc, ec=teal, lw=0.6)
        ax.text(6.2 + 14 * cw + 0.2, yy + 0.25, "...", fontsize=9, color=T.INK_SOFT, va="center")
    ax.text(12.6, y + 0.55, "total_mass() streams only the m array:\n16 useful values per 128-byte cache line",
            fontsize=6.5, color=T.INK_SOFT, va="center")

    ax.text(19.9, 0.2, "rose = scattered in memory    teal = contiguous", fontsize=7,
            color=T.INK_SOFT, ha="right")
    save(fig, "fig2_layouts.png")


# --------------------------------------------------------------------------- Fig 3: E1

ORDER = ["linked_shuffled", "linked", "objects", "slots", "aos", "soa"]
LBL = {"linked": "linked list", "linked_shuffled": "linked list, shuffled",
       "objects": "list of objects", "slots": "list of __slots__ objects",
       "aos": "NumPy AoS", "soa": "NumPy SoA"}


def fig_e1():
    rows = read("e1_layouts.csv")
    nmax = max(int(r["n"]) for r in rows)
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.0), sharey=True)
    for ax, kernel, title in zip(axes, ("kinetic_energy", "total_mass", "step"),
                                 ("kinetic_energy()", "total_mass()", "step(dt)")):
        vals = {r["layout"]: float(r["ns_per_particle"]) for r in rows
                if int(r["n"]) == nmax and r["kernel"] == kernel}
        names = ORDER[::-1]
        colors = [T.PALETTE["contiguous"] if k in ("aos", "soa") else T.PALETTE["pointer"] for k in names]
        bars = ax.barh([LBL[k] for k in names], [vals[k] for k in names], color=colors, height=0.66)
        ax.set_xscale("log")
        ax.set_xlim(0.1, 1000)
        bar_labels(ax, bars, lambda v: f"{v:.1f} ns" if v < 10 else f"{v:.0f} ns")
        ax.set_title(title)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("ns per particle (log scale)")
    fig.suptitle(f"E1  Time per particle at N = {nmax:,}", x=0.01, ha="left", fontsize=9.5,
                 weight="semibold")
    fig.tight_layout()
    save(fig, "fig3_layouts_bench.png")

    # speedup vs N line chart
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    ns = sorted({int(r["n"]) for r in rows})
    for key, color, mk in (("objects", T.PALETTE["pointer"], "o"), ("aos", T.PALETTE["alt"], "s"),
                           ("soa", T.PALETTE["contiguous"], "D")):
        sp = []
        for n in ns:
            base = next(float(r["seconds"]) for r in rows if int(r["n"]) == n and r["layout"] == "linked_shuffled" and r["kernel"] == "kinetic_energy")
            t = next(float(r["seconds"]) for r in rows if int(r["n"]) == n and r["layout"] == key and r["kernel"] == "kinetic_energy")
            sp.append(base / t)
        ax.plot(ns, sp, color=color, marker=mk)
        T.end_label(ax, ns[-1], sp[-1], f"{LBL[key]}  x{sp[-1]:.0f}")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("particles N")
    ax.set_ylabel("speedup over shuffled linked list")
    ax.set_title("E1  kinetic_energy() speedup over the shuffled linked list")
    ax.set_xlim(right=ns[-1] * 12)
    save(fig, "fig4_speedup_vs_n.png")


# --------------------------------------------------------------------------- Fig 5: E2 + E3

def fig_e2_e3():
    mem = read("e2_memory.csv")
    lk = read("e3_linked.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.0), gridspec_kw={"width_ratios": [1, 1.1]})
    ax = axes[0]
    keys = ["linked", "objects", "slots", "aos", "soa"][::-1]
    v = {r["layout"]: float(r["bytes_per_particle"]) for r in mem}
    colors = [T.PALETTE["contiguous"] if k in ("aos", "soa") else T.PALETTE["pointer"] for k in keys]
    bars = ax.barh([LBL[k] for k in keys], [v[k] for k in keys], color=colors, height=0.66)
    bar_labels(ax, bars, lambda x: f"{x:.0f} B")
    ax.axvline(56, color=T.INK_SOFT, lw=0.8, ls=":")
    ax.text(58, 4.45, "payload 56 B", fontsize=7, color=T.INK_SOFT)
    ax.set_xlim(0, max(v.values()) * 1.22)
    ax.set_title("E2  Memory per particle")
    ax.set_xlabel("bytes (tracemalloc)")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.tick_params(axis="y", length=0)

    ax = axes[1]
    ns = [int(r["n"]) for r in lk]
    for col, color, mk, name in (("ordered_ns", T.PALETTE["contiguous"], "o", "linked, allocation order"),
                                 ("shuffled_ns", T.PALETTE["pointer"], "^", "linked, shuffled links"),
                                 ("list_ns", T.PALETTE["alt"], "s", "list of objects")):
        ys = [float(r[col]) for r in lk]
        ax.plot(ns, ys, color=color, marker=mk, label=name)
        T.end_label(ax, ns[-1], ys[-1], f"{ys[-1]:.0f} ns", dy={"list_ns": 5, "ordered_ns": -5}.get(col, 0))
    ax.set_xscale("log")
    ax.set_ylim(bottom=0)
    ax.set_xlim(right=ns[-1] * 4)
    ax.set_xlabel("nodes N")
    ax.set_ylabel("ns per node, total_mass()")
    ax.set_title("E3  Same list, same code, different node order")
    ax.legend(loc="upper left")
    fig.tight_layout()
    save(fig, "fig5_memory_linked.png")


# --------------------------------------------------------------------------- Fig 6: E4 + E5

def fig_e4_e5():
    st = read("e4_stride.csv")
    ws = read("e5_working_set.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.2))
    ax = axes[0]
    s = [int(r["stride"]) for r in st]
    ns = [float(r["ns_per_element"]) for r in st]
    # theory: cost per element ~ cost per cache line * min(1, stride*8/128)
    per_line = ns[s.index(16)]
    theory = [per_line * min(1.0, x * 8 / 128) for x in s]
    ax.plot(s, theory, color=T.PALETTE["theory"], ls="--", lw=1.2, label="model: cost per 128-B line used")
    ax.plot(s, ns, color=T.PALETTE["contiguous"], marker="o", label="measured")
    ax.axvline(16, color=T.AXIS, lw=0.7, ls=":")
    ax.text(17.5, max(ns) * 0.35, "stride 16 = 128 B\n(one value per line)", fontsize=6.5, color=T.INK_SOFT)
    ax.set_xscale("log", base=2)
    ax.set_ylim(0, max(ns) * 1.15)
    ax.set_xticks(s)
    ax.set_xticklabels([str(x) for x in s])
    ax.set_xlabel("stride (elements of 8 B)")
    ax.set_ylabel("ns per element read")
    ax.set_title("E4  Stride sweep, 256 MB array")
    ax.legend(loc="upper left")

    ax = axes[1]
    b = [int(r["bytes"]) for r in ws]
    ax.plot(b, [float(r["seq_ns"]) for r in ws], color=T.PALETTE["contiguous"], marker="o", label="sequential index")
    ax.plot(b, [float(r["rand_ns"]) for r in ws], color=T.PALETTE["pointer"], marker="^", label="random index")
    top = max(float(r["rand_ns"]) for r in ws)
    for x, name in ((128 * 1024, "L1d 128 KB"), (16 * 2 ** 20, "L2 16 MB")):
        ax.axvline(x, color=T.AXIS, lw=0.7, ls=":")
        ax.text(x * 0.87, 0.35, name, fontsize=6.5, color=T.INK_SOFT, va="bottom", ha="right")
    ax.set_xscale("log", base=2)
    ticks = [2 ** k for k in (14, 17, 20, 23, 26, 29)]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["16K", "128K", "1M", "8M", "64M", "512M"])
    ax.set_ylim(bottom=0)
    ax.set_xlabel("working-set size (bytes)")
    ax.set_ylabel("ns per element")
    ax.set_title("E5  Random access costs nothing extra until data outgrows L2")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.8))
    fig.tight_layout()
    save(fig, "fig6_stride_workingset.png")


# --------------------------------------------------------------------------- Fig 7: E6 + E7

def fig_e6_e7():
    tr = read("e6_traversal.csv")
    me = read("e7_mesh.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.1), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    tiles = [(int(r["tile"]), float(r["seconds"]) * 1e3) for r in tr if r["variant"] == "blocked transpose"]
    naive = next(float(r["seconds"]) * 1e3 for r in tr if r["variant"] == "naive transpose")
    npy = next(float(r["seconds"]) * 1e3 for r in tr if r["variant"] == "NumPy copyto(m.T)")
    copy = next(float(r["seconds"]) * 1e3 for r in tr if r["variant"] == "plain copy (lower bound)")
    xs = [t for t, _ in tiles]
    ax.plot(xs, [v for _, v in tiles], color=T.PALETTE["contiguous"], marker="o", label="blocked transpose")
    for val, name, ls in ((naive, "naive (row at a time)", "-"), (npy, "NumPy copyto(m.T)", "--"),
                          (copy, "plain copy, no transpose", ":")):
        ax.axhline(val, color=T.PALETTE["pointer"] if ls == "-" else T.INK_SOFT, lw=1.0, ls=ls)
        ax.text(xs[-1] * 1.12, val * 1.06, f"{name}  {val:.0f} ms", fontsize=6.5, color=T.INK_SOFT, va="bottom")
    best = min(tiles, key=lambda t: t[1])
    ax.annotate(f"best tile {best[0]}: {best[1]:.0f} ms", best, xytext=(0, -14), textcoords="offset points",
                ha="center", fontsize=7, color=T.INK)
    ax.set_xscale("log", base=2)
    ax.set_xticks(xs)
    ax.set_xticklabels([str(x) for x in xs])
    ax.set_yscale("log")
    ax.set_xlim(xs[0] / 1.3, xs[-1] * 9)
    ax.set_xlabel("tile size (elements per side)")
    ax.set_ylabel("ms per 4096 x 4096 transpose")
    ax.set_title("E6  Blocking the transpose")

    ax = axes[1]
    rows = [r for r in me if r["numbering"] != "reorder_cost"]
    names = [r["numbering"] for r in rows][::-1]
    vals = [float(r["seconds"]) * 1e3 for r in rows][::-1]
    colors = [T.PALETTE["pointer"] if n == "random" else T.PALETTE["contiguous"] for n in names]
    bars = ax.barh(names, vals, color=colors, height=0.6)
    near = {r["numbering"]: float(r["near_fraction"]) for r in rows}
    for bb, n in zip(bars, names):
        ax.annotate(f"{bb.get_width():.0f} ms   ({near[n] * 100:.0f}% of reads within 4 KB)",
                    (bb.get_width(), bb.get_y() + bb.get_height() / 2), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=7, color=T.INK_SOFT)
    ax.set_xlim(0, max(vals) * 2.1)
    ax.set_xlabel("ms per stencil sweep, 2.1 M nodes")
    ax.set_title("E7  Mesh numbering")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    save(fig, "fig7_blocking_mesh.png")


# --------------------------------------------------------------------------- Fig 8: architecture

def fig_architecture():
    fig, ax = plt.subplots(figsize=(9.2, 3.4))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.grid(False)
    teal, light = T.PALETTE["contiguous"], T.TINT["contiguous"]
    items = [
        (0.3, 4.2, "layouts.py", "6 particle layouts\n3 kernels each"),
        (0.3, 1.0, "patterns.py", "stride, gather, traversal,\nblocking, mesh renumbering"),
        (6.6, 2.6, "experiments.py", "E1-E7, timing.bench()\nmedian of repeats"),
        (12.6, 4.2, "results/*.csv\nlog.txt", ""),
        (12.6, 1.0, "tests/", "14 correctness tests\n(every variant = baseline)"),
        (16.6, 4.2, "plots.py", "figures for\nreport + slides"),
    ]
    for x, y, title, sub in items:
        box(ax, x, y, 3.6 if x < 16 else 3.1, 1.9, "", fc=light, ec=teal)
        ax.text(x + 0.2, y + 1.45, title, fontsize=8, weight="semibold", color=T.INK, va="center")
        if sub:
            ax.text(x + 0.2, y + 0.6, sub, fontsize=6.8, color=T.INK_SOFT, va="center")
    arrow(ax, 3.9, 5.1, 6.6, 3.9)
    arrow(ax, 3.9, 1.9, 6.6, 3.2)
    arrow(ax, 10.2, 3.9, 12.6, 5.1)
    arrow(ax, 3.9, 1.6, 12.6, 1.6, rad=0.0)
    arrow(ax, 16.2, 5.15, 16.6, 5.15)
    ax.text(10, 6.6, "Prototype structure (Python 3.13, NumPy)", fontsize=9, weight="semibold",
            ha="center", color=T.INK)
    save(fig, "fig8_architecture.png")


if __name__ == "__main__":
    fig_study()
    fig_layouts()
    fig_architecture()
    fig_e1()
    fig_e2_e3()
    fig_e4_e5()
    fig_e6_e7()
