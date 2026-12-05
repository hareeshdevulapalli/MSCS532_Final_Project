# MSCS532 Final Project: Data Locality Optimization in HPC

**Student:** Hareesh Devulapalli | **Instructor:** Michael Solomon

My final project starts from *An Empirical Study of High Performance Computing (HPC) Performance Bugs*
(Azad et al., MSR 2023). The authors went through 23 HPC projects and classified 186 real performance
bugs. The most common fix they found was **data locality optimization**, so that's what I tried out in
Python. The prototype stores one particle system six different ways, from a linked list up to a set
of NumPy arrays, and runs seven experiments on memory layout and access order.

## Deliverables

| File | What it is |
|---|---|
| `Final_Project_Report.docx` | Part 1 report, APA 7: title page, 14 pages of content with 8 figures and 2 tables, references |
| `Final_Project_Source_Code.docx` | GitHub link, run instructions, screenshots of real runs, full documented source |
| `Final_Project_Presentation.pptx` | Part 2: 12 slides (title, 10 content, references) with a narration script in the speaker notes |
| `Final_Project_Presentation_Script.docx` | The same narration as a document, about 10.5 minutes |

## Layout

```
locality/layouts.py     six particle layouts, three kernels each
locality/patterns.py    stride, gather, traversal order, blocked transpose, mesh renumbering
locality/timing.py      bench(): median of repeats, GC paused, min-time loop
tests/test_locality.py  14 tests: every optimized variant must equal the baseline
experiments.py          E1-E7 -> results/*.csv, results/log.txt
demo.py                 worst vs best layout on 1,000,000 particles
plots.py, plot_theme.py figures -> results/figures/
tools/make_screenshots.py   terminal screenshots -> screenshots/
docs_src/               generators for the Word documents and the slides
```

## Running

Python 3.10+ and NumPy. You also need matplotlib for the figures, python-docx, python-pptx and Pillow for the
documents, and Node with `pptxgenjs` for the slides.

```bash
pip install numpy matplotlib python-docx python-pptx pillow
```

```bash
python3 -m unittest -v tests.test_locality
```

```bash
python3 demo.py
```

```bash
python3 experiments.py --quick
```

```bash
python3 experiments.py && python3 plots.py
```

```bash
python3 docs_src/make_report.py && python3 docs_src/make_code_doc.py
```

```bash
node docs_src/make_slides.js && python3 docs_src/make_script_doc.py
```

## Key results (Apple M4, Python 3.13.9, NumPy 2.3.5)

| Experiment | Change | Gain |
|---|---|---|
| E1 | shuffled linked list to NumPy SoA, `total_mass`, 1M particles | 593× |
| E1 | NumPy AoS to SoA, locality only (model predicts 7×) | 7.6× |
| E2 | memory per particle, list of objects vs NumPy | 304 B vs 56 B |
| E3 | linked list, shuffled vs allocation order, 1M nodes | 13× |
| E4 | stride 16 vs stride 1, 256 MB array | 18× |
| E5 | random vs sequential gather, 32 MB | 5.7× |
| E6 | column-wise vs row-wise sum; naive vs 256×256 tiled transpose | 12×; 3.8× |
| E7 | random vs Morton mesh numbering, 2.1M nodes | 1.34× |

The full run takes about 80 seconds. Timings vary a little from run to run and from machine to
machine. The shape of each result holds, but cache-size thresholds move with the hardware.
