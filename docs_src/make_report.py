"""
make_report.py - builds Final_Project_Report.docx (Part 1 of the final project).

    python3 docs_src/make_report.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_common import CENTER, REPO, Paper  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(BASE, "results", "figures")
OUT = os.path.join(BASE, "Final_Project_Report.docx")

TITLE = ("Data Locality as a Data Structure Optimization in High-Performance Computing: "
         "Evidence from an Empirical Study of HPC Performance Bugs and a Python Prototype")

P = Paper()
P.title_page(TITLE, ["Final Project, Part 1: Optimization Technique and Implementation Project Report"])

# ============================================================================ body
P.p(TITLE, CENTER, indent=False, bold=True)

P.p("Scientific codes are supposed to be fast. That is the whole point of high-performance computing "
    "(HPC), yet a lot of HPC software runs well below what the hardware can do. Azad et al. (2023) "
    "wanted to know why, so they went through the commit histories of 23 open-source HPC projects, "
    "including LAMMPS, GROMACS, OpenBLAS, CGAL, MFEM and Kokkos. From 1,729 candidate commits they "
    "confirmed 186 that fixed real performance bugs, and they classified each one by its root cause and "
    "by how it was fixed. I use their paper as the starting point for this report. I summarize what it "
    "says about how HPC developers tune their data structures, and then I take one of the fixes it "
    "describes, *data locality optimization*, and try it out in Python. My prototype stores one particle "
    "system in six different layouts, from a linked list up to a set of NumPy arrays, and runs seven "
    "experiments on memory layout and access order. At the end I compare my numbers with what the study "
    "and basic cache theory say I should have seen.")

# ---------------------------------------------------------------------------- study
P.h1("The Empirical Study and Its Optimization Techniques")
P.p("Azad et al. (2023) asked four questions: what kinds of performance bugs show up in HPC "
    "applications, how developers fix them, how much work a fix takes, and how much expertise it needs. "
    "To build their dataset they searched commit messages for phrases like *speed up* and *optimize*, "
    "threw out tangled commits that touched more than 20 files, and had all four authors label every "
    "commit by hand. Their agreement was reasonably strong (Fleiss' kappa of 0.64 for deciding whether a "
    "commit was performance-related and 0.72 for root cause). Figure 1 shows the two classifications "
    "they ended up with.")

P.figure(os.path.join(FIG, "fig1_study.png"),
         "Root Causes of HPC Performance Bugs and the Data-Locality Fixes Reported by Azad et al. (2023)",
         "Counts redrawn from Azad et al. (2023), Figure 2 and Section IV-A. The right panel lists the "
         "sub-types the paper itemizes for its 42 locality commits; the paper does not break down the "
         "remaining 10. Teal bars mark the techniques implemented in this project.")

P.p("Most of the bugs fall into two groups. Inefficient algorithms and data structures caused 73 of them "
    "(39.3%), and code that suits the target micro-architecture badly caused another 58 (31.2%). Inside "
    "that second group, 36 bugs, or 19.4% of the whole dataset, are about data locality: poor cache use, "
    "false sharing, and wasteful GPU memory access. After that come parallelism problems (12 cases of "
    "missing parallelism and 15 of inefficient parallelization), memory management (13) and concurrency "
    "control (7). On the fix side the authors found seven categories. The biggest is "
    "micro-architecture-specific optimization with 64 commits (34.4%), and 42 of those are locality "
    "optimizations aimed at caches and memory. The rest are domain-specific optimization (27), guiding "
    "the compiler (27), changing algorithms or data structures in a domain-independent way (17), "
    "introducing parallelism (17), balancing parallel load (11), memory management (13), and removing "
    "unnecessary synchronization (7).")
P.p("What caught my attention was how the data-structure fixes looked. Of the nine commits that fixed "
    "an inefficient data structure, seven simply moved to a different container. TileDB's read query was "
    "slow because it walked a `std::forward_list`, which is a linked list with poor locality, and CGAL "
    "sped up by changing lists into vectors. Other commits replaced `std::vector` with `std::array` to "
    "skip heap allocation, reordered memory accesses so that loaded data got reused right away, padded "
    "data to stop false sharing (a 200× gain in Kokkos's random-number pool with 20 threads), and swapped "
    "a linear scan for a search that exits early (19× in OpenMM). The paper also shows that performance "
    "fixes are larger than ordinary bug fixes, about 80 lines on average compared with fewer than 50 "
    "(*p* < .001), and that they tend to come from the project's most skilled HPC developers. Only 4.4% "
    "of developers scored as high as the median performance fixer.")

# ---------------------------------------------------------------------------- selection
P.h1("Selecting a Technique: Data Locality Optimization")
P.p("I picked data locality optimization mostly because it is everywhere in the study. It is the largest "
    "single sub-category of fixes (42 of 186 commits), and it shows up under both of the big root causes. "
    "A linked list in a hot loop gets counted as a data-structure bug, while a column-by-column loop over "
    "a row-major matrix gets counted as a micro-architecture bug, but the cure is the same idea in both "
    "cases. It also fits this course well. Changing a layout leaves the algorithm and its Big-O cost "
    "alone; the only thing that moves is where the bytes live. And the problem is getting worse over "
    "time, not better. Processors have been getting faster much more quickly than memory for decades, "
    "and the so-called memory wall is still with us (McKee, 2004). Going out to main memory costs "
    "something like a hundred cycles, and DRAM always hands back a whole cache line at a time (Jacob et "
    "al., 2008). For a memory-bound kernel, counting the cache lines it touches often tells you more "
    "than counting its arithmetic.")
P.p("I also liked that the idea carries over to Python, even if it is not obvious at first. Most Python "
    "programmers never think about memory layout. Still, Python's object model is about as bad for "
    "locality as it gets, and NumPy's typed, contiguous arrays were built largely to get around that "
    "(Oliphant, 2007). If the effects the paper reports for C++ also show up in Python, that says "
    "something about how general the technique is.")

# ---------------------------------------------------------------------------- strengths/weaknesses
P.h1("Strengths and Weaknesses of the Technique")
P.h2("Strengths")
P.p("The nicest thing about locality optimization is that the program does not notice it. Correctness "
    "depends only on what the data structure holds, not on how it is stored, so a list can become a "
    "vector, an array of structures (AoS) can become a structure of arrays (SoA), and a mesh can be "
    "renumbered, all without changing the answer. The payoff can still be large. A cache line (64 or "
    "128 bytes) is always fetched as a unit, so if eight or sixteen useful values come in with each line "
    "instead of one, memory traffic falls by about that much. A contiguous layout also unlocks other "
    "speedups: hardware prefetchers pick up sequential streams, compilers vectorize unit-stride loops, "
    "and in Python a contiguous typed buffer is what lets a loop run inside NumPy's compiled code rather "
    "than in the interpreter. The idea works at every level, from the order of fields in a struct to the "
    "way a distributed mesh is split across nodes, and it is portable because every modern CPU and GPU "
    "rewards locality, even though their line sizes differ.")
P.h2("Weaknesses")
P.p("The downside is that locality problems are hard to spot and easy to bring back by accident. A "
    "profiler tells you where the time went, but it rarely tells you the cache is thrashing, which is "
    "probably part of why the study found that locality fixes tend to need very experienced developers "
    "(Azad et al., 2023). Every layout is a trade-off, too. SoA helps kernels that only read a couple of "
    "fields but can hurt code that works with one whole record at a time, and a contiguous array makes "
    "inserting or deleting in the middle O(*n*) instead of the O(1) a linked list gives you. Results "
    "also depend on the machine. A tile size tuned for one cache hierarchy can be wrong on the next one, "
    "and Wolf and Lam (1991) showed that tiling has to be chosen from the reuse pattern of each loop nest "
    "rather than applied blindly. Reordering data costs time up front, and that time only comes back "
    "over later passes. Last, none of this helps unless memory is actually the bottleneck. If the code is "
    "limited by the interpreter, by I/O or by synchronization, better locality buys very little, and my "
    "Python results below show that pretty clearly.")

# ---------------------------------------------------------------------------- python
P.h1("Applying Data Locality Optimization in Python")
P.p("In CPython every value lives in its own heap object. A list of particles is really a contiguous "
    "array of *pointers*, each one pointing to a separately allocated object, and every attribute of "
    "that object points to yet another separately allocated 24-byte float. So reading a single "
    "particle's mass means following three pointers to three different places in memory. Figure 2 shows "
    "the four main layouts I compared. In practice, a Python programmer has a handful of tools for "
    "improving locality: `__slots__`, which gets rid of the per-object dictionary (Python Software "
    "Foundation, 2025); the standard `array` module or NumPy arrays, which store raw values side by side; "
    "structured NumPy arrays for an AoS layout and one array per field for SoA; whole-array operations, "
    "so the loop runs in C over contiguous memory (Oliphant, 2007); and reordering the data itself, "
    "through traversal order, blocking or renumbering, so that things used together sit together "
    "(Calder et al., 1998).")
P.figure(os.path.join(FIG, "fig2_layouts.png"),
         "Four Ways to Store the Same Particles, From Scattered to Contiguous",
         "Layouts 1 and 2 correspond to std::forward_list and std::vector<Particle*> in the study's C++ "
         "examples; layouts 3 and 4 correspond to std::vector<Particle> and a structure of arrays.")

# ---------------------------------------------------------------------------- implementation
P.h1("Prototype Implementation")
P.p(f"The prototype is a small Python package, posted at {REPO}; Figure 3 shows how it is put together. "
    "`layouts.py` builds a reproducible particle system (position, velocity and mass, which is seven "
    "float64 fields or 56 bytes per particle) and stores it six ways: a linked list walked in the order "
    "it was allocated, the same list with its links shuffled, a list of ordinary objects, a list of "
    "`__slots__` objects, a NumPy structured array (AoS), and one NumPy array per field (SoA). Every "
    "layout has the same three kernels, and each kernel touches a different share of a record. "
    "`kinetic_energy()` reads four of the seven fields, `total_mass()` reads one, and `step(dt)` reads "
    "six and writes three. `patterns.py` does the opposite: it keeps the data structure fixed and changes "
    "only the order of access. It has a stride sweep, a random gather over growing working sets, row "
    "versus column traversal, a naive versus blocked matrix transpose, and a six-point stencil on a "
    "2.1-million-node mesh numbered randomly, lexicographically, or in Morton (Z-order).")
P.figure(os.path.join(FIG, "fig8_architecture.png"), "Structure of the Prototype", width=6.0)
P.p("I ran everything on an Apple M4 (128 KB L1 data cache per performance core, 16 MB shared L2, "
    "128-byte cache lines, 16 GB of RAM) with Python 3.13.9 and NumPy 2.3.5. Each number I report is the "
    "median of five timed runs after a warm-up run, with garbage collection turned off while timing. For "
    "very fast kernels I repeat the call inside each run until at least 50 ms have gone by, so the timer's "
    "resolution does not skew the result. Fourteen unit tests check that each optimized version gives "
    "the same answer as the baseline, including that the stencil produces identical values after the "
    "mesh is renumbered. The full suite takes about 80 seconds, and a `--quick` mode runs in under 10.")

# ---------------------------------------------------------------------------- results
P.h1("Results and Implementation Analysis")
P.h2("Layout Comparison (E1, E2)")
P.p("Figure 4 gives the time per particle with one million particles. The shuffled linked list is the "
    "slowest layout on every kernel: 160 ns per particle for kinetic energy, 104 ns for total mass and "
    "268 ns for the update step. SoA needs 3.9 ns, 0.18 ns and 2.1 ns for the same three kernels, so it "
    "is 42×, 593× and 130× faster. Compared with a linked list walked in allocation order, SoA is still "
    "10×, 58× and 20× faster. Memory use lines up the same way (Figure 5, left). The pointer-based "
    "layouts take 264 to 304 bytes per particle to hold 56 bytes of actual data, while both NumPy "
    "layouts take exactly 56. In other words, the pointer-based versions push about five times as many "
    "bytes through the caches before you even count the interpreter's overhead.")
P.figure(os.path.join(FIG, "fig3_layouts_bench.png"),
         "Time per Particle for Six Layouts and Three Kernels, N = 1,000,000",
         "Log scale. Rose layouts are executed one particle at a time by the interpreter; teal layouts "
         "are contiguous and run as NumPy array operations.")
P.p("The 593× figure looks impressive, but it mixes two effects, so the comparison I trust more for "
    "locality on its own is AoS against SoA. Both of those use exactly the same NumPy machinery. With a "
    "simple cache-line model, a kernel that reads *k* of the seven fields should move 7/*k* times as many "
    "bytes from AoS as from SoA. For `total_mass()` (*k* = 1) that predicts 7×, and I measured 7.6× at "
    "one million particles. For `kinetic_energy()` (*k* = 4) it predicts 1.75×, and I got 2.2×. At "
    "100,000 particles, where the 5.6 MB of data fits in L2, the gaps drop to 3.5× and 1.9×, which is "
    "what you would expect once memory traffic stops being the main cost. The update kernel came out at "
    "6.1×, above the model, because NumPy arithmetic on strided AoS field views also produces strided "
    "temporary arrays.")
P.figure(os.path.join(FIG, "fig5_memory_linked.png"),
         "Memory per Particle (E2) and Linked-List Traversal Cost in Allocation Versus Shuffled Order (E3)")

P.h2("Node Order in a Linked List (E3)")
P.p("In E3 the only thing that changes is where the nodes sit in memory. Walking a pure-Python linked "
    "list in allocation order costs 10 to 14 ns per node at every size I tried, which is about the same "
    "as iterating over a Python list. When I shuffled the links, nothing changed as long as the list "
    "fit in cache (1.04× at 1,000 nodes and 1.26× at 10,000). At 100,000 nodes, roughly 30 MB and more "
    "than the L2 can hold, it jumped to 5.1×, and from one to four million nodes it was 11 to 13× slower "
    "(Figure 5, right). This is basically the TileDB `forward_list` bug, reproduced in Python. Even with "
    "the interpreter adding its own overhead at every step, chasing pointers through scattered nodes "
    "leaves the processor waiting on memory for most of each visit. It also shows why this kind of bug "
    "is so easy to miss. A linked list that was built and walked in order looks fine, and it only slows "
    "down after enough inserts and deletes have scattered its nodes.")

P.h2("Access Patterns on a Fixed Data Structure (E4, E5)")
P.p("The stride sweep (Figure 6, left) reads every *s*-th float64 from a 256 MB array. Each time the "
    "stride doubles, the cost per element roughly doubles too, from 0.18 ns at stride 1 up to 3.2 ns at "
    "stride 16, and then it flattens out. At stride 16 the elements are 128 bytes apart, so every single "
    "read lands on a new cache line. The dashed line, which charges one line fetch for every distinct "
    "line touched, follows the measurements closely up to that point. Past it the measured cost climbs "
    "about another 25%, which I put down to losing hardware prefetching and DRAM page locality, two "
    "things the simple model ignores. The working-set sweep (Figure 6, right) gathers *a*[*idx*] using "
    "either a sequential or a random index. Up to 8 MB the two cost the same, about 2.5 ns per element, "
    "and nearly all of that is NumPy overhead. As the array gets close to the 16 MB L2, random access "
    "starts to cost more, and beyond L2 it settles at 4 to 6 times the sequential cost.")
P.figure(os.path.join(FIG, "fig6_stride_workingset.png"),
         "Stride Sweep (E4) and Working-Set Sweep (E5)",
         "In E4 the dashed line assumes cost proportional to the number of 128-byte cache lines "
         "touched, calibrated at stride 16. In E5 the dotted lines mark the M4's L1 data cache and L2 "
         "capacities.")

P.h2("Traversal Order, Blocking and Renumbering (E6, E7)")
P.p("On a 4096 × 4096 matrix (128 MB), summing row by row took 4.3 ms and summing column by column took "
    "51.5 ms. Both versions make the same 4,096 calls and do the same additions, and still the column "
    "version is 12× slower. A naive transpose, which copies one source row into one destination column "
    "per call, took 76 ms. Splitting it into tiles (Figure 7, left) brought that down to 40 ms with "
    "16 × 16 tiles and to a best of 20 ms with 256 × 256 tiles. That is 3.8× faster than the naive "
    "version and, somewhat to my surprise, 2.4× faster than NumPy's own `copyto(m.T)` (49 ms). Tiles of 8 "
    "were actually slower than no blocking at all, and tiles of 1,024 gave back most of the gain. The "
    "stencil experiment (Figure 7, right) shows the same thing on irregular data. With random node "
    "numbering, none of the neighbor reads land within 4 KB of the node being updated, and one sweep "
    "takes 31 ms. Lexicographic numbering (66% of reads within 4 KB) and Morton numbering (90%) both bring "
    "it to 23 ms, which is 1.34× faster. Renumbering the scrambled mesh takes 467 ms, so it pays for "
    "itself after about 58 sweeps. For a solver that runs thousands of iterations, that is cheap. "
    "Mellor-Crummey et al. (2001) used the same idea, reordering data along space-filling curves, on "
    "irregular scientific codes and cut their running time roughly in half.")
P.figure(os.path.join(FIG, "fig7_blocking_mesh.png"),
         "Blocked Transpose Tile Sweep (E6) and Stencil Time Under Three Mesh Numberings (E7)")

P.table("Summary of Measured Effects",
        ["Experiment", "Change made", "Before", "After", "Gain"],
        [["E1 layout", "shuffled linked list to NumPy SoA, total_mass, N = 10⁶", "104 ns", "0.18 ns", "593×"],
         ["E1 locality only", "NumPy AoS to NumPy SoA, total_mass, N = 10⁶", "1.33 ns", "0.18 ns", "7.6×"],
         ["E2 memory", "list of objects to NumPy array", "304 B", "56 B", "5.4× less"],
         ["E3 node order", "shuffled to allocation-ordered list, N = 10⁶", "136 ns", "10 ns", "13×"],
         ["E4 stride", "stride 16 to stride 1, 256 MB", "3.21 ns", "0.18 ns", "18×"],
         ["E5 access order", "random to sequential gather, 32 MB", "11.9 ns", "2.1 ns", "5.7×"],
         ["E6 traversal", "column-wise to row-wise sum, 128 MB", "51.5 ms", "4.3 ms", "12×"],
         ["E6 blocking", "naive to 256 × 256 tiled transpose", "76 ms", "20 ms", "3.8×"],
         ["E7 renumbering", "random to Morton numbering, 2.1 M nodes", "31.2 ms", "23.2 ms", "1.34×"]],
        [1.15, 2.75, 0.8, 0.8, 0.8],
        "Times are medians of five runs on an Apple M4. Per-particle, per-node and per-element values "
        "are in nanoseconds; matrix and mesh values are per full pass.")

# ---------------------------------------------------------------------------- problems
P.h1("Problems Encountered")
P.p("The hardest part was separating locality from interpreter overhead. My very first test, a linked "
    "list against a NumPy array, gave speedups in the hundreds, and I was pleased with it until I "
    "realized most of that came from getting the loop out of the interpreter, not from the cache. So I "
    "added the AoS-versus-SoA comparison and the access-pattern experiments, which keep the execution "
    "model the same, to measure the cache effect by itself.")
P.p("Another problem took me a while to understand. CPython's allocator tends to put objects created "
    "one after another right next to each other, so a freshly built linked list already has good "
    "locality and runs about as fast as a Python list. The cost of pointer chasing only showed up after "
    "I shuffled the links to imitate a list that had been through a lot of inserts and deletes. Noise "
    "was a problem as well: single runs of sub-millisecond NumPy kernels varied by more than 2×. I dealt "
    "with that by repeating each kernel until 50 ms had passed, taking the median of five runs, and "
    "pausing garbage collection.")
P.p("My first locality metric for the mesh also turned out to be useless. I used the mean index "
    "distance between neighbors, and it came out exactly the same for lexicographic and Morton order, "
    "because both orderings contain the same set of distances, just spread out differently. I switched to "
    "the share of neighbor reads that fall within 4 KB, which does tell them apart (66% against 90%). "
    "Finally, the AoS update kernel was allocating new temporary arrays on every call. In the SoA version "
    "I reuse a scratch buffer, but in the AoS version the strided temporaries are hard to avoid, so I left "
    "them in and counted them as part of what AoS costs instead of hiding them.")

# ---------------------------------------------------------------------------- lessons
P.h1("Lessons Learned: The Prototype Versus the Study's Expectations")
P.p("Table 2 lines up what the study and cache theory led me to expect with what I actually measured in "
    "Python. The direction was right every time: each locality improvement the study describes also made "
    "the Python version faster. How big the gain was, and when it showed up, often turned out "
    "differently.")
P.table("Expectations From the Study and Cache Theory Versus Prototype Observations",
        ["Expectation", "Source", "Observed in the prototype"],
        [["Replacing a linked list with a vector improves locality and speed (TileDB, CGAL).",
          "Azad et al. (2023)",
          "Only partly true in Python. A Python list is itself an array of pointers, so list and linked "
          "list stayed within 1.3× of each other. The large gains (10× to 590×) came only from unboxed contiguous "
          "NumPy storage."],
         ["Linked structures suffer from poor spatial locality.",
          "Azad et al. (2023); Calder et al. (1998)",
          "True only once the nodes are scattered and the data outgrows the cache: 1.0× at 1,000 nodes, "
          "13× at one million."],
         ["Cost grows with cache lines touched; SoA saves 7/k times the traffic.",
          "Jacob et al. (2008)",
          "Closely matched: 7.6× measured against 7× predicted for k = 1, and the stride model tracks "
          "measurements to within about 15% up to the line size."],
         ["Blocking with cache-sized tiles speeds up transposes and similar kernels.",
          "Azad et al. (2023); Wolf & Lam (1991)",
          "True (3.8×), but the best tile was 256, far larger than cache arithmetic alone suggests, because "
          "per-tile interpreter overhead penalizes small tiles."],
         ["Reordering memory references improves reuse.",
          "Azad et al. (2023); Mellor-Crummey et al. (2001)",
          "True, but modest (1.34×, against about 2× in Mellor-Crummey et al.). Morton order improved measured locality (66% to 90%) without "
          "further speedup, since lexicographic order already fit the stencil's working set in L2."],
         ["Locality fixes are hard to find and need expertise.",
          "Azad et al. (2023)",
          "Confirmed. A freshly built linked list looks fast, and the problem appears only after "
          "nodes scatter or N grows past the L2 size."]],
        [2.15, 1.35, 3.0], size=9.5)
P.p("The biggest thing I learned is that in a language like Python, the layout decides which execution "
    "model you get to use. The study talks about locality as a way to cut memory latency, and for C++ "
    "that is the right way to put it. In Python, though, the bigger benefit of a contiguous layout is that "
    "the loop can leave the interpreter at all. The paper's advice still holds; it just pays off mostly "
    "through vectorization instead of through fewer cache misses.")
P.p("I also came away trusting the theory more than I expected to, as long as its assumptions were met. "
    "When I took interpreter effects out of the picture (AoS versus SoA, and the stride sweep), the "
    "cache-line model was within about 15% of my measurements. When I left them in (tile size and the "
    "pointer-based layouts), it got the direction right but not the size. And nearly every effect "
    "depended on scale. Almost nothing showed up until the data grew past the 16 MB L2 cache, so a "
    "benchmark on small inputs would have missed all of it. That goes a long way toward explaining why "
    "the study found these bugs expensive to track down and mostly fixed by experienced developers.")

# ---------------------------------------------------------------------------- conclusion
P.h1("Conclusion")
P.p("Azad et al. (2023) found that bad data structures and poor use of the memory hierarchy are behind "
    "most HPC performance bugs, and that locality optimization is the fix developers reach for most "
    "often. Rebuilding that technique in Python backed this up. Changing only the memory layout, or only "
    "the access order, gave speedups from 1.34× (mesh renumbering) to 18× (sequential versus strided "
    "access), and up to 593× when the change also moved the loop into compiled code. Where I could remove "
    "interpreter effects, the gains matched cache theory closely. The prototype also made clear when the "
    "technique is worth the trouble: memory has to be the bottleneck, the data has to be bigger than the "
    "cache, and the language has to offer an unboxed, contiguous representation to switch to. For "
    "numerical Python code my takeaway is simple. Keep the numbers in contiguous typed arrays, split them "
    "by field when kernels only read a few fields, and arrange both the data and the loops so that values "
    "used together are stored together.")

# ============================================================================ references
P.references([
    "Azad, M. A. K., Iqbal, N., Hassan, F., & Roy, P. (2023). An empirical study of high performance "
    "computing (HPC) performance bugs. In *2023 IEEE/ACM 20th International Conference on Mining Software "
    "Repositories (MSR)* (pp. 194–206). IEEE. https://doi.org/10.1109/MSR59073.2023.00037",
    "Calder, B., Krintz, C., John, S., & Austin, T. (1998). Cache-conscious data placement. In *Proceedings "
    "of the Eighth International Conference on Architectural Support for Programming Languages and "
    "Operating Systems* (pp. 139–149). Association for Computing Machinery. "
    "https://doi.org/10.1145/291069.291036",
    "Jacob, B., Ng, S. W., & Wang, D. T. (2008). *Memory systems: Cache, DRAM, disk*. Morgan Kaufmann.",
    "McKee, S. A. (2004). Reflections on the memory wall. In *Proceedings of the 1st Conference on "
    "Computing Frontiers* (p. 162). Association for Computing Machinery. "
    "https://doi.org/10.1145/977091.977115",
    "Mellor-Crummey, J., Whalley, D., & Kennedy, K. (2001). Improving memory hierarchy performance for "
    "irregular applications using data and computation reorderings. *International Journal of Parallel "
    "Programming, 29*(3), 217–247. https://doi.org/10.1023/A:1011119519789",
    "Oliphant, T. E. (2007). Python for scientific computing. *Computing in Science & Engineering, 9*(3), "
    "10–20. https://doi.org/10.1109/MCSE.2007.58",
    "Python Software Foundation. (2025). Data model. In *The Python language reference* (Version 3.13). "
    "https://docs.python.org/3.13/reference/datamodel.html",
    "Wolf, M. E., & Lam, M. S. (1991). A data locality optimizing algorithm. In *Proceedings of the ACM "
    "SIGPLAN 1991 Conference on Programming Language Design and Implementation* (pp. 30–44). Association "
    "for Computing Machinery. https://doi.org/10.1145/113445.113449",
])

P.save(OUT)
