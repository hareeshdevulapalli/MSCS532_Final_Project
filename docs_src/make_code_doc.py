"""
make_code_doc.py - builds Final_Project_Source_Code.docx: the GitHub link,
how to run the prototype, the documented source code, and screenshots of
real runs (from screenshots/, produced by tools/make_screenshots.py).

    python3 docs_src/make_code_doc.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_common import CENTER, REPO, Paper  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(BASE, "screenshots")
OUT = os.path.join(BASE, "Final_Project_Source_Code.docx")

P = Paper()
P.title_page("Data Locality Optimization Prototype: Source Code and Execution Screenshots",
             ["Final Project, Part 1: Source Code Documentation"])

P.h1("Source Code Repository")
par = P.p("GitHub repository: ", indent=False)
P.runs(par, REPO, bold=True)
P.p("This repository holds the Python prototype I wrote for my project report, *Data Locality as a "
    "Data Structure Optimization in High-Performance Computing*. The prototype tries out data locality "
    "optimization, which was the most common kind of performance fix in the study by Azad et al. (2023), "
    "and measures it in seven experiments (E1 to E7). Below are the run instructions, screenshots of the "
    "tests, the demo and the benchmark runs on my machine, and then the full source code with its comments "
    "and docstrings.")

P.h2("Requirements and How to Run")
P.p("You need Python 3.10 or newer and NumPy (Oliphant, 2007) to run the prototype. The figures also need "
    "matplotlib, and rebuilding the Word documents and screenshots needs python-docx and Pillow.", indent=True)
P.code_block("""pip install numpy matplotlib python-docx pillow

python3 -m unittest -v tests.test_locality   # 14 correctness tests (< 1 s)
python3 demo.py                              # one-minute tour, 1,000,000 particles
python3 experiments.py --quick               # small benchmark run (~10 s)  -> results/quick/
python3 experiments.py                       # full benchmark run (~80 s)  -> results/
python3 plots.py                             # figures -> results/figures/
python3 tools/make_screenshots.py            # terminal screenshots -> screenshots/
python3 docs_src/make_report.py              # Final_Project_Report.docx
python3 docs_src/make_code_doc.py            # this document""")
P.p()

P.h2("Repository Layout")
P.code_block("""MSCS532_Final_Project/
  locality/
    layouts.py        six particle layouts (linked list ... NumPy SoA), three kernels each
    patterns.py       access-pattern kernels: stride, gather, traversal, blocking, mesh renumbering
    timing.py         bench(): median of repeats, GC paused, min-time loop for fast kernels
  tests/
    test_locality.py  14 unit tests: every optimized variant must equal the baseline
  experiments.py      experiments E1-E7, writes results/*.csv and results/log.txt
  demo.py             worst vs best layout on 1,000,000 particles
  plots.py            figures for the report and slides
  plot_theme.py       colour-blind-checked palette and matplotlib defaults
  tools/make_screenshots.py   runs the commands and saves their output as PNG
  docs_src/           generators for the two Word documents
  results/            CSV output, log.txt, figures/
  screenshots/        terminal screenshots used below""")
P.p()

P.h2("How the Code Maps to the Study")
P.table("Prototype Components and the Optimization Each Demonstrates",
        ["Component", "What it does", "Study category (Azad et al., 2023)"],
        [["layouts.LinkedParticles", "linked list, optionally with shuffled links", "inefficient data structure (TileDB forward_list)"],
         ["layouts.ObjectParticles / SlotsParticles", "Python list of objects, with and without __slots__", "array of pointers (vector<Particle*>)"],
         ["layouts.ArrayAoS", "NumPy structured array, 56-byte records", "contiguous container (list to vector, CGAL)"],
         ["layouts.ArraySoA", "one float64 array per field", "data structure optimization for locality"],
         ["patterns.strided_sum, gather_sum", "stride and working-set sweeps", "inefficient cache access, spatial locality"],
         ["patterns.row_sum / col_sum", "traversal order on a row-major matrix", "non-linear data access"],
         ["patterns.transpose_blocked", "tiled matrix transpose", "improve cache utilization via blocking"],
         ["patterns.morton_order, renumber", "mesh renumbering for a stencil", "reorder memory references for reuse"]],
        [2.0, 2.2, 2.3], size=9.5)

# ---------------------------------------------------------------------------- screenshots
P.h1("Execution Screenshots")
shots = [
    ("01_tests.png", "Unit Tests: All 14 Correctness Tests Pass",
     "Every layout gives the same kinetic energy, total mass and positions after a step; blocked transposes "
     "equal NumPy's transpose for awkward tile sizes; renumbering the mesh does not change the stencil result."),
    ("02_demo.png", "Demo: Worst Versus Best Layout on 1,000,000 Particles",
     "Both layouts compute identical results, and the SoA layout is between about 40× and 600× faster depending on the kernel. "
     "Single-run timings vary slightly between runs."),
    ("03_experiments_quick.png", "Quick Benchmark Run (experiments.py --quick)",
     "Small sizes for a fast check; the full run uses up to 4 million particles and 512 MB arrays."),
    ("04_full_e1.png", "Full Run, Experiment E1: Six Layouts, Three Kernels, Four Problem Sizes", None),
    ("05_full_e2_e4.png", "Full Run, Experiments E2 to E4: Memory Footprint, Linked-List Order and Stride", None),
    ("06_full_e5_e7.png", "Full Run, Experiments E5 to E7: Working Set, Traversal and Blocking, Mesh Numbering", None),
]
for name, title, note in shots:
    P.figure(os.path.join(SHOT, name), title, note, width=6.5)

# ---------------------------------------------------------------------------- source listings
P.h1("Documented Source Code")
P.p("These are the complete source files, copied straight from the repository. I tried to explain the "
    "reasoning behind each design choice in the module and function docstrings.")
files = [
    ("locality/layouts.py", "Particle layouts and kernels"),
    ("locality/patterns.py", "Access-pattern kernels"),
    ("locality/timing.py", "Timing harness"),
    ("experiments.py", "Experiments E1 to E7"),
    ("demo.py", "Demo script"),
    ("tests/test_locality.py", "Correctness tests"),
]
for rel, desc in files:
    P.h2(f"{rel}: {desc}")
    with open(os.path.join(BASE, rel)) as fh:
        P.code_block(fh.read(), size=7)
    P.p()

P.references([
    "Azad, M. A. K., Iqbal, N., Hassan, F., & Roy, P. (2023). An empirical study of high performance "
    "computing (HPC) performance bugs. In *2023 IEEE/ACM 20th International Conference on Mining Software "
    "Repositories (MSR)* (pp. 194–206). IEEE. https://doi.org/10.1109/MSR59073.2023.00037",
    "Oliphant, T. E. (2007). Python for scientific computing. *Computing in Science & Engineering, 9*(3), "
    "10–20. https://doi.org/10.1109/MCSE.2007.58",
])
P.save(OUT)
