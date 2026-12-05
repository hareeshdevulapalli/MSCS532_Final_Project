/*
 * make_slides.js - builds Final_Project_Presentation.pptx (Part 2).
 *
 *   npm install pptxgenjs
 *   node docs_src/make_slides.js
 *
 * Every slide has a narration script in its speaker notes (about ten
 * minutes in total) to read while recording with PowerPoint's
 * Record > From Beginning.
 */
const path = require("path");
const pptxgen = require("pptxgenjs");

const BASE = path.join(__dirname, "..");
const FIG = (n) => path.join(BASE, "results", "figures", n);
const OUT = path.join(BASE, "Final_Project_Presentation.pptx");
const REPO = "github.com/hareeshdevulapalli/MSCS532_Final_Project";

// "Paper" theme: warm cream pages, charcoal ink, outlined cards.
// Data colours still match the report's charts: teal = contiguous, rose = scattered.
const PAPER = "F7F4EE", DARK = "2A2622", INK = "2A2622", SOFT = "6B645B", LINE = "DCD5C9",
      TEAL = "00897B", ROSE = "D1495B", SAFFRON = "E09F1F", CARD = "FFFFFF", SHADE = "EFEAE1",
      TINT_T = "E3F1EE", TINT_R = "FAE6E9", GRAY = "C9C2B6", WHITE = "FFFFFF",
      ON_DARK = "EDE7DC", ON_DARK_ACC = "F0C674";
const HEAD = "Cambria", BODY = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.author = "Hareesh Devulapalli";
pres.title = "Data Locality as a Data Structure Optimization in HPC";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

pres.defineSlideMaster({ title: "DARK", background: { color: DARK }, objects: [] });
pres.defineSlideMaster({ title: "COVER", background: { color: PAPER }, objects: [] });
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: PAPER },
  objects: [
    { line: { x: 0.6, y: 1.22, w: 12.13, h: 0, line: { color: LINE, width: 1 } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.5, w: 12.1, h: 0.68,
        fontFace: HEAD, fontSize: 28, bold: false, color: INK, valign: "bottom", align: "left", margin: 0 },
      text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.6, h: 0.3, fontFace: BODY, fontSize: 10, color: SOFT, align: "right" },
});

const T = (slide, text, o) => slide.addText(text, Object.assign({ isTextBox: true, fontFace: BODY,
  color: INK, margin: 0 }, o));

// small uppercase label above each title, e.g. "02  THE STUDY"
function kicker(slide, num, label) {
  T(slide, [
    { text: num + "   ", options: { color: TEAL, bold: true } },
    { text: label.toUpperCase(), options: { color: SOFT } },
  ], { x: 0.6, y: 0.22, w: 8, h: 0.3, fontSize: 11, charSpacing: 2 });
}

function footer(slide, text) {
  T(slide, text, { x: 0.6, y: 6.98, w: 11.4, h: 0.32, fontSize: 10, color: SOFT, italic: true });
}

function card(slide, x, y, w, h, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill || CARD },
    line: { color: LINE, width: 1 }, rectRadius: 0.04 });
}

function stat(slide, x, y, w, big, label, color) {
  T(slide, big, { x, y, w, h: 0.95, fontFace: HEAD, fontSize: 42, bold: true, color });
  T(slide, label, { x, y: y + 0.95, w, h: 0.75, fontSize: 14, color: SOFT, valign: "top" });
}

// --------------------------------------------------------------------------- 1. title
let s = pres.addSlide({ masterName: "COVER" });
s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 4.6, h: 7.5, fill: { color: DARK }, line: { color: DARK } });
// motif: a grid of cache-line cells, scattered (rose) above, contiguous (teal) below
for (let r = 0; r < 6; r++) {
  for (let c = 0; c < 5; c++) {
    const scattered = r < 3;
    const on = scattered ? ((r * 5 + c) * 7) % 3 === 0 : true;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.85 + c * 0.6, y: 1.3 + r * 0.6 + (r >= 3 ? 0.35 : 0),
      w: 0.48, h: 0.48, rectRadius: 0.04, fill: { color: on ? (scattered ? ROSE : TEAL) : "3A352F" },
      line: { color: DARK } });
  }
}
T(s, "scattered", { x: 0.85, y: 0.9, w: 3, h: 0.3, fontSize: 12, color: ON_DARK, italic: true });
T(s, "contiguous", { x: 0.85, y: 5.7, w: 3, h: 0.3, fontSize: 12, color: ON_DARK, italic: true });
T(s, "MSCS-532 ALGORITHMS AND DATA STRUCTURES  ·  FINAL PROJECT, PART 2", { x: 5.2, y: 1.0, w: 7.6, h: 0.35,
  fontSize: 12, color: TEAL, bold: true, charSpacing: 2 });
T(s, "Data Locality as a Data Structure Optimization in HPC", { x: 5.2, y: 1.5, w: 7.6, h: 2.2,
  fontFace: HEAD, fontSize: 40, color: INK, valign: "top" });
T(s, "What 186 real performance bugs say about memory layout, and what happened when I tried it in Python",
  { x: 5.2, y: 3.75, w: 7.4, h: 0.9, fontSize: 19, italic: true, color: SOFT, valign: "top" });
s.addShape(pres.shapes.LINE, { x: 5.2, y: 4.95, w: 1.2, h: 0, line: { color: TEAL, width: 2 } });
T(s, [
  { text: "Hareesh Devulapalli", options: { bold: true, breakLine: true } },
  { text: "Student ID 005044231  ·  University of the Cumberlands", options: { breakLine: true } },
  { text: "Instructor: Michael Solomon  ·  December 4, 2026" },
], { x: 5.2, y: 5.2, w: 7.6, h: 1.2, fontSize: 15, color: INK, paraSpaceAfter: 4 });
s.addNotes(
  "Hi, I'm Hareesh Devulapalli, and this is part two of my final project for Algorithms and Data " +
  "Structures. My topic is data locality, which is basically the question of where your data sits in " +
  "memory and why that matters so much for speed. I'll start with a study that looked at 186 real " +
  "performance bugs in HPC software, then explain why I picked data locality out of everything in that " +
  "paper, walk through the Python prototype I built, and finish by comparing my numbers with what the " +
  "study and cache theory said I should get.");

// --------------------------------------------------------------------------- 2. the study
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "01", "The study");
s.addText("An empirical study of HPC performance bugs", { placeholder: "title" });
T(s, "Azad, Iqbal, Hassan & Roy (MSR 2023) went through the commit history of 23 open-source HPC projects " +
  "(LAMMPS, GROMACS, OpenBLAS, CGAL, MFEM, Kokkos, ...)", { x: 0.6, y: 1.4, w: 12.1, h: 0.7, fontSize: 18,
  color: SOFT });
const flow = [["23", "HPC projects"], ["1,729", "candidate performance commits"], ["186", "confirmed performance bugs"]];
flow.forEach(([n, l], i) => {
  const x = 0.6 + i * 4.15;
  card(s, x, 2.3, 3.7, 1.9, i === 2 ? TINT_T : CARD);
  T(s, n, { x: x + 0.3, y: 2.45, w: 3.1, h: 0.95, fontFace: HEAD, fontSize: 44, bold: true,
    color: i === 2 ? TEAL : INK });
  T(s, l, { x: x + 0.3, y: 3.4, w: 3.1, h: 0.6, fontSize: 16, color: SOFT });
  if (i < 2) T(s, "→", { x: x + 3.72, y: 2.85, w: 0.43, h: 0.6, fontSize: 28, color: GRAY, align: "center" });
});
T(s, "Four research questions", { x: 0.6, y: 4.55, w: 6, h: 0.45, fontFace: HEAD, fontSize: 19, color: INK });
T(s, [
  { text: "RQ1  What kinds of performance bugs occur?", options: { bullet: true, breakLine: true } },
  { text: "RQ2  How are they fixed?", options: { bullet: true, breakLine: true } },
  { text: "RQ3  How much effort does a fix take?  (~80 lines vs <50 for ordinary bugs)", options: { bullet: true, breakLine: true } },
  { text: "RQ4  Who fixes them?  (only 4.4% of developers are as skilled as the median fixer)", options: { bullet: true } },
], { x: 0.6, y: 5.0, w: 12.1, h: 1.8, fontSize: 16, paraSpaceAfter: 6 });
footer(s, "Source: Azad et al. (2023). Every commit labelled by hand by all four authors; Fleiss' kappa 0.64 and 0.72.");
s.addNotes(
  "The paper I built this project on came out at the Mining Software Repositories conference in 2023. " +
  "Azad, Iqbal, Hassan and Roy took 23 well-known HPC projects, things like LAMMPS, GROMACS, OpenBLAS " +
  "and CGAL, and searched their histories for commits that talked about performance. That gave them " +
  "1,729 candidates. All four authors then read every one by hand, and 186 turned out to be real " +
  "performance bugs. They asked four questions: what kinds of bugs show up, how people fix them, how " +
  "much work a fix takes, and who ends up fixing them. Two of the answers stuck with me. Performance " +
  "fixes are bigger than normal bug fixes, around 80 lines versus under 50. And they're mostly done by " +
  "the really experienced people. Only 4.4 percent of developers were as skilled as the typical " +
  "performance fixer.");

// --------------------------------------------------------------------------- 3. findings (native chart)
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "02", "What they found");
s.addText("Most bugs come from data structures and memory", { placeholder: "title" });
const causes = [["Compiler regression", 1], ["Communication", 2], ["I/O", 2], ["Logical error", 3],
  ["Concurrency control", 7], ["Missing parallelism", 12], ["Memory management", 13],
  ["Inefficient parallelization", 15], ["Micro-architectural", 58], ["Algorithm / data structure", 73]];
card(s, 0.5, 1.45, 7.5, 5.35, CARD);
s.addChart(pres.charts.BAR, [{ name: "Bugs", labels: causes.map((c) => c[0]), values: causes.map((c) => c[1]) }], {
  x: 0.65, y: 1.55, w: 7.2, h: 5.15, barDir: "bar", barGapWidthPct: 45,
  chartColors: [GRAY, GRAY, GRAY, GRAY, GRAY, GRAY, GRAY, GRAY, TEAL, TEAL], invertedColors: [GRAY],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: SOFT,
  dataLabelFontFace: "+mn-lt",
  catAxisLabelColor: INK, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt",
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
  showLegend: false, showTitle: true, title: "Root causes of 186 HPC performance bugs",
  titleFontSize: 14, titleColor: INK, titleFontFace: "+mn-lt",
});
card(s, 8.3, 1.45, 4.4, 2.55, TINT_T);
stat(s, 8.6, 1.6, 3.9, "39% + 31%", "algorithm/data-structure and micro-architecture bugs, the two biggest causes", TEAL);
card(s, 8.3, 4.2, 4.4, 2.6, CARD);
stat(s, 8.6, 4.35, 3.9, "42 commits", "fixed with data locality optimization, the largest single type of fix", INK);
footer(s, "Source: Azad et al. (2023), Fig. 2 and Section IV-A.");
s.addNotes(
  "So what did they find? On the left are the root causes. The biggest group is inefficient algorithms " +
  "and data structures, with 73 bugs, about 39 percent. Second is code that doesn't fit the hardware's " +
  "micro-architecture, with 58, and about half of those are locality problems like bad cache use. " +
  "Parallelism, memory management and concurrency make up most of what's left. When you look at how the " +
  "bugs were fixed, the single most common technique is data locality optimization, in 42 commits. A " +
  "few examples I liked: TileDB was slow because it walked a linked list, CGAL got faster just by " +
  "switching lists to vectors, and Kokkos got two hundred times faster by padding an array so threads " +
  "stopped fighting over the same cache line.");

// --------------------------------------------------------------------------- 4. why locality + strengths/weaknesses
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "03", "The technique");
s.addText("Why data locality, and what it costs", { placeholder: "title" });
T(s, "Memory is the bottleneck. A miss to DRAM costs ~100 cycles, and every cache line (128 B on my test " +
  "machine) comes in whole. Locality decides how many of those bytes you actually use.", { x: 0.6, y: 1.4,
  w: 12.1, h: 0.85, fontSize: 18, color: SOFT });
footer(s, "Sources: McKee (2004); Jacob et al. (2008); Wolf & Lam (1991); Azad et al. (2023).");
const cols = [
  ["Strengths", TEAL, [
    "Same algorithm, same answer; only where the bytes live changes",
    "Gains grow with values per cache line (up to 16× for float64)",
    "Opens the door to prefetching, SIMD and, in Python, NumPy loops",
    "Works at every scale, from struct fields to mesh partitioning"]],
  ["Weaknesses", ROSE, [
    "Hard to see: profilers show time, not cache thrashing",
    "Trade-offs: SoA hurts whole-record access; arrays make middle inserts O(n)",
    "Machine-specific: tile sizes and thresholds move between CPUs",
    "Only helps when memory, not the interpreter or I/O, is the bottleneck"]],
];
cols.forEach(([head, color, items], i) => {
  const x = 0.6 + i * 6.2;
  card(s, x, 2.4, 5.9, 4.35, CARD);
  s.addShape(pres.shapes.OVAL, { x: x + 0.35, y: 2.68, w: 0.22, h: 0.22, fill: { color }, line: { color } });
  T(s, head, { x: x + 0.7, y: 2.52, w: 5.0, h: 0.55, fontFace: HEAD, fontSize: 22, color: INK });
  T(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
    { x: x + 0.35, y: 3.25, w: 5.25, h: 3.3, fontSize: 16, paraSpaceAfter: 10, valign: "top" });
});
s.addNotes(
  "Why did I pick data locality? Mainly because it's all over the study. It's the most common fix, and " +
  "it shows up under both of the biggest root causes. It's also a pure data structure idea. You don't " +
  "touch the algorithm at all; you only change how the data is arranged in memory, which is right in " +
  "line with this course. And it keeps getting more important, because processors have gotten so much " +
  "faster than memory. A trip to main memory is around a hundred cycles, and the hardware always grabs a " +
  "whole cache line, so what really matters is how much of that line you use. On the plus side, the " +
  "answers don't change, the speedups can be big, and a contiguous layout makes other tricks like " +
  "vectorization possible. On the minus side, it's hard to see in a profiler, every layout is a trade-off, " +
  "the best settings change from machine to machine, and if memory isn't your bottleneck it won't help.");

// --------------------------------------------------------------------------- 5. applying in Python
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "04", "In Python");
s.addText("Four layouts, one particle system", { placeholder: "title" });
card(s, 0.5, 1.45, 8.4, 4.85, CARD);
s.addImage({ path: FIG("fig2_layouts.png"), x: 0.6, y: 1.55, w: 8.2, h: 8.2 * (890 / 1612),
  altText: "Diagram of four memory layouts: linked list, Python list of objects, NumPy array of structures, NumPy structure of arrays" });
card(s, 9.15, 1.45, 3.6, 5.35, SHADE);
T(s, "Python tools for locality", { x: 9.4, y: 1.6, w: 3.2, h: 0.5, fontFace: HEAD, fontSize: 18, color: INK });
const tools = ["__slots__: no per-object dict", "NumPy arrays: unboxed, contiguous values",
  "Structured array = AoS; array per field = SoA", "Whole-array operations run the loop in C",
  "Reorder data: traversal order, tiling, renumbering"];
T(s, tools.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < tools.length - 1 } })),
  { x: 9.4, y: 2.15, w: 3.2, h: 4.4, fontSize: 15, paraSpaceAfter: 9, valign: "top" });
T(s, "Every Python object is boxed: a list of particles is an array of pointers to objects that point to floats.",
  { x: 0.6, y: 6.4, w: 8.2, h: 0.45, fontSize: 13, color: SOFT });
footer(s, "Sources: Oliphant (2007); Python Software Foundation (2025).");
s.addNotes(
  "So how does any of this apply to Python? In CPython every value is its own object on the heap. A list " +
  "of particles is really an array of pointers to objects, and each attribute on those objects points " +
  "to a boxed float somewhere else. Reading one particle's mass means following three pointers. The " +
  "diagram shows the four layouts I compared: a linked list, which is the TileDB situation; a normal " +
  "Python list of objects; a NumPy structured array, which is an array of structures; and one NumPy " +
  "array per field, a structure of arrays. With the array of structures, even if you only want the " +
  "mass, the other six fields get dragged through the cache with it. With a structure of arrays you " +
  "only stream the bytes you need. The list on the right is the toolbox a Python programmer has for this.");

// --------------------------------------------------------------------------- 6. prototype design
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "05", "The prototype");
s.addText("Seven experiments, 14 correctness tests", { placeholder: "title" });
card(s, 0.5, 1.45, 7.4, 3.05, CARD);
s.addImage({ path: FIG("fig8_architecture.png"), x: 0.6, y: 1.55, w: 7.2, h: 7.2 * (619 / 1612),
  altText: "Prototype structure: layouts.py and patterns.py feed experiments.py, which writes results used by plots.py" });
const exps = [["E1", "6 layouts × 3 kernels × N up to 10⁶"], ["E2", "memory per particle"],
  ["E3", "linked list: allocation vs shuffled order"], ["E4", "stride sweep, 256 MB"],
  ["E5", "working set 16 KB to 512 MB"], ["E6", "row vs column; blocked transpose"],
  ["E7", "mesh renumbering for a stencil"]];
exps.forEach(([k, d], i) => {
  const y = 1.5 + i * 0.66;
  s.addShape(pres.shapes.OVAL, { x: 8.25, y, w: 0.5, h: 0.5, fill: { color: PAPER }, line: { color: i < 3 ? ROSE : TEAL, width: 2 } });
  T(s, k, { x: 8.25, y, w: 0.5, h: 0.5, fontSize: 12, bold: true, color: i < 3 ? ROSE : TEAL, align: "center", valign: "middle" });
  T(s, d, { x: 8.9, y, w: 3.9, h: 0.5, fontSize: 15, valign: "middle" });
});
card(s, 0.5, 4.7, 7.4, 2.1, SHADE);
T(s, [
  { text: "How I measured", options: { bold: true, color: INK, breakLine: true } },
  { text: "Apple M4 (128 KB L1d, 16 MB L2, 128-byte lines), Python 3.13.9, NumPy 2.3.5", options: { bullet: true, breakLine: true } },
  { text: "Median of 5 runs after a warm-up, GC paused, ≥ 50 ms per sample", options: { bullet: true, breakLine: true } },
  { text: "Tests check every faster version gives the baseline's answer", options: { bullet: true } },
], { x: 0.75, y: 4.85, w: 7.0, h: 1.85, fontSize: 15, paraSpaceAfter: 4, valign: "top" });
footer(s, "Source code: " + REPO);
s.addNotes(
  "Here's how the prototype is set up. layouts.py has the six particle layouts, and each one has the " +
  "same three kernels: kinetic energy, which reads four of the seven fields; total mass, which reads " +
  "just one; and a position update. patterns.py does the opposite. It keeps the data structure fixed " +
  "and only changes the order things are read in: a stride sweep, random reads over bigger and bigger " +
  "arrays, rows versus columns, a blocked matrix transpose, and renumbering a two-million-node mesh. " +
  "That's seven experiments in all. Everything ran on an Apple M4, and I report the median of five runs " +
  "with garbage collection paused. I also wrote fourteen unit tests to make sure every fast version " +
  "gives exactly the same answer as the slow one, because a fast wrong answer doesn't count. The code " +
  "is on GitHub at the link at the bottom.");

// --------------------------------------------------------------------------- 7. results: layouts
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "06", "Result 1");
s.addText("Layout alone changes speed by up to 593×", { placeholder: "title" });
const e1 = [["NumPy SoA", 0.18], ["NumPy AoS", 1.33], ["list of __slots__ objects", 11.25],
  ["list of objects", 9.23], ["linked list", 10.09], ["linked list, shuffled", 104.14]];
card(s, 0.5, 1.45, 7.5, 5.35, CARD);
s.addChart(pres.charts.BAR, [{ name: "ns per particle", labels: e1.map((e) => e[0]), values: e1.map((e) => e[1]) }], {
  x: 0.65, y: 1.55, w: 7.2, h: 5.15, barDir: "bar", barGapWidthPct: 45,
  chartColors: [TEAL, TEAL, ROSE, ROSE, ROSE, ROSE], invertedColors: [TEAL],
  valAxisLogScaleBase: 10, valAxisMinVal: 0.1, valAxisMaxVal: 1000, valAxisCrossesAt: 0.1,
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelColor: SOFT,
  dataLabelFormatCode: "0.00", dataLabelFontFace: "+mn-lt",
  catAxisLabelColor: INK, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelColor: SOFT, valAxisLabelFontSize: 11, valAxisLabelFontFace: "+mn-lt",
  valAxisTitle: "ns per particle (log scale)", showValAxisTitle: true, valAxisTitleFontSize: 12,
  valAxisTitleColor: SOFT, valAxisTitleFontFace: "+mn-lt",
  valGridLine: { color: "E4DED3", size: 0.75 }, catGridLine: { style: "none" },
  showLegend: false, showTitle: true, title: "total_mass(), N = 1,000,000", titleFontSize: 14,
  titleColor: INK, titleFontFace: "+mn-lt",
});
stat(s, 8.4, 1.5, 4.4, "593×", "shuffled linked list to NumPy SoA (total_mass, 1M particles)", TEAL);
stat(s, 8.4, 3.3, 4.4, "7.6×", "AoS to SoA, locality only; the cache-line model predicts 7×", INK);
stat(s, 8.4, 5.1, 4.4, "304 → 56 B", "memory per particle: object layouts vs NumPy arrays", ROSE);
footer(s, "E1 and E2. Medians of 5 runs on Apple M4.");
s.addNotes(
  "Here's the first result. The chart is time per particle for the total mass kernel with a million " +
  "particles, on a log scale. The shuffled linked list takes 104 nanoseconds per particle and the " +
  "structure of arrays takes 0.18, so that's 593 times faster. I do want to be upfront about that " +
  "number, though. Most of it comes from getting the loop out of the Python interpreter. The fairer " +
  "test of locality by itself is array of structures against structure of arrays, since both run on " +
  "NumPy. If you read one field out of seven, the cache-line model says you should move seven times " +
  "less data, and I measured 7.6. Honestly I was surprised it was that close. Memory tells the same " +
  "story: the object layouts use 264 to 304 bytes per particle to store 56 bytes of real data.");

// --------------------------------------------------------------------------- 8. results: access patterns
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "07", "Result 2");
s.addText("Access order matters, too", { placeholder: "title" });
card(s, 0.5, 1.45, 7.75, 5.35, CARD);
s.addImage({ path: FIG("fig6_stride_workingset.png"), x: 0.6, y: 1.5, w: 7.55, h: 7.55 * (691 / 2054),
  altText: "Stride sweep and working-set sweep charts" });
s.addImage({ path: FIG("fig7_blocking_mesh.png"), x: 0.6, y: 4.1, w: 7.55, h: 7.55 * (669 / 2052),
  altText: "Blocked transpose tile sweep and mesh numbering charts" });
const gains = [["13×", "linked list, shuffled vs in order (E3)"], ["18×", "stride 16 vs stride 1 (E4)"],
  ["12×", "column-wise vs row-wise sum (E6)"], ["3.8×", "256 × 256 tiled vs naive transpose (E6)"],
  ["1.34×", "Morton vs random mesh numbering (E7)"]];
gains.forEach(([g, d], i) => {
  const y = 1.45 + i * 1.08;
  card(s, 8.5, y, 4.25, 0.92, i === 0 ? TINT_T : CARD);
  T(s, g, { x: 8.7, y, w: 1.35, h: 0.92, fontFace: HEAD, fontSize: 26, bold: true, color: TEAL, valign: "middle" });
  T(s, d, { x: 10.05, y, w: 2.6, h: 0.92, fontSize: 14, valign: "middle" });
});
footer(s, "Nothing shows up until the data outgrows the 16 MB L2 cache. Reordering idea: Mellor-Crummey et al. (2001).");
s.addNotes(
  "The second set of experiments leaves the data structure alone and only changes the order it's read " +
  "in. A linked list built in order runs at about 12 nanoseconds a node, but shuffle its links and let " +
  "it grow past the cache, and it's thirteen times slower. That's the TileDB bug again, just in Python. " +
  "Reading every sixteenth element costs eighteen times more per element than reading them in order, " +
  "because each read wastes most of a cache line. Summing a matrix by columns is twelve times slower " +
  "than by rows. Breaking a matrix transpose into tiles makes it 3.8 times faster, which actually beat " +
  "NumPy's own transpose copy. Renumbering the mesh in Morton order gave a smaller 1.34 times. The thing " +
  "to notice is in the working-set chart: random access costs nothing extra until the data gets bigger " +
  "than the 16-megabyte L2 cache, and then it jumps.");

// --------------------------------------------------------------------------- 9. problems encountered
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "08", "Problems");
s.addText("What went wrong, and how I fixed it", { placeholder: "title" });
const probs = [
  ["Interpreter overhead hid the cache effect", "Added AoS-vs-SoA and fixed-structure experiments that keep the execution model the same"],
  ["A fresh linked list was already fast", "CPython allocates neighbours together, so I shuffled the links to imitate a list after lots of churn"],
  ["Sub-millisecond timings varied 2×", "Min-time loop per sample, median of 5, garbage collector paused"],
  ["Mean index gap couldn't tell orderings apart", "Measured the share of neighbour reads within 4 KB instead (66% vs 90%)"],
];
probs.forEach(([p, f], i) => {
  const x = 0.6 + (i % 2) * 6.2, y = 1.5 + Math.floor(i / 2) * 2.65;
  card(s, x, y, 5.9, 2.35, CARD);
  T(s, String(i + 1).padStart(2, "0"), { x: x + 0.3, y: y + 0.25, w: 0.8, h: 0.75, fontFace: HEAD, fontSize: 30,
    color: ROSE, valign: "middle" });
  T(s, p, { x: x + 1.15, y: y + 0.25, w: 4.5, h: 0.75, fontSize: 18, bold: true, color: INK, valign: "middle" });
  T(s, f, { x: x + 1.15, y: y + 1.05, w: 4.5, h: 1.1, fontSize: 15, color: SOFT, valign: "top" });
});
s.addNotes(
  "Not everything went smoothly. The biggest issue was that interpreter overhead was hiding the cache " +
  "effect. My first comparison showed speedups in the hundreds, and I was pretty happy with it until I " +
  "realized most of that was just from leaving the interpreter. So I added experiments that keep the " +
  "execution model the same. The next one surprised me: a freshly built linked list was just as fast as " +
  "a Python list, because CPython puts objects you create one after another right next to each other. I " +
  "had to shuffle the links to imitate a list that's been through a lot of inserts and deletes. Timings " +
  "were noisy too, so I used repeated samples, medians, and paused garbage collection. And my first way " +
  "of measuring locality on the mesh gave the same number for two very different orderings, so I " +
  "replaced it with the share of neighbor reads that land within four kilobytes.");

// --------------------------------------------------------------------------- 10. lessons learned
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "09", "Lessons learned");
s.addText("What the study expected vs what I saw", { placeholder: "title" });
const rows = [
  ["Expectation (study / theory)", "What I saw in Python"],
  ["List → vector improves locality (TileDB, CGAL)", "Python list ≈ linked list (within 1.3×); gains came only from unboxed NumPy arrays"],
  ["Linked structures have poor locality", "Only once nodes scatter and data exceeds L2: 1.0× at 10³ nodes, 13× at 10⁶"],
  ["Cost tracks cache lines touched", "Matched: 7.6× vs 7× predicted; stride model within ~15%"],
  ["Cache-sized tiles speed up blocking", "Yes (3.8×), but best tile 256, since interpreter overhead punishes small tiles"],
  ["Reordering references improves reuse", "Yes, modest 1.34×; better locality (66% → 90%) without extra speed"],
];
s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: {
  bold: i === 0, color: i === 0 ? WHITE : (j === 0 ? SOFT : INK), fill: { color: i === 0 ? DARK : CARD },
  fontSize: 15, fontFace: BODY, valign: "middle", margin: [4, 10, 4, 10] } }))), {
  x: 0.6, y: 1.45, w: 12.1, colW: [4.6, 7.5], rowH: [0.5, 0.82, 0.82, 0.82, 0.82, 0.82],
  border: { type: "solid", pt: 0.75, color: LINE } });
T(s, "Big lesson: in Python, a contiguous layout matters most because it lets the loop leave the interpreter.",
  { x: 0.6, y: 6.3, w: 12.1, h: 0.5, fontFace: HEAD, fontSize: 17, italic: true, color: TEAL });
s.addNotes(
  "This slide puts the study's expectations next to what I actually saw. The study says swapping a " +
  "linked list for a vector improves locality. In Python that's only half true, because a Python list is " +
  "already an array of pointers. The list and the linked list stayed within 1.3 times of each other, and " +
  "the big wins only came from NumPy's unboxed arrays. Linked structures really do have bad locality, " +
  "but only once the nodes are scattered and the data doesn't fit in cache. When I took the interpreter " +
  "out of the picture, cache theory was within about fifteen percent of my numbers. Blocking worked, but " +
  "the best tile was way bigger than the cache math says, because Python charges overhead for every " +
  "tile. So my big takeaway is that in Python, the layout decides whether you can vectorize at all. The " +
  "study's advice still holds; it just pays off mostly through vectorization.");

// --------------------------------------------------------------------------- 11. conclusion
s = pres.addSlide({ masterName: "DARK" });
T(s, "10   WRAPPING UP", { x: 0.8, y: 0.45, w: 8, h: 0.3, fontSize: 11, color: ON_DARK_ACC, bold: true, charSpacing: 2 });
T(s, "Conclusion", { x: 0.8, y: 0.8, w: 11.5, h: 0.9, fontFace: HEAD, fontSize: 36, color: WHITE });
const take = [
  ["Data locality is the top fix in real HPC code", "42 of 186 bug fixes; data structures and micro-architecture cause 70% of bugs"],
  ["It works in Python too", "1.34× to 18× from layout or access order alone; up to 593× with vectorization"],
  ["Theory holds when its assumptions do", "Cache-line model within ~15% once interpreter effects are removed"],
  ["Rule of thumb", "Keep numbers in contiguous typed arrays, split by field, and order data and loops so values used together are stored together"],
];
take.forEach(([h, d], i) => {
  const y = 1.95 + i * 1.2;
  T(s, String(i + 1).padStart(2, "0"), { x: 0.8, y, w: 0.7, h: 0.5, fontFace: HEAD, fontSize: 22,
    color: i === 3 ? ON_DARK_ACC : "7FD1C4" });
  T(s, h, { x: 1.6, y, w: 10.8, h: 0.5, fontSize: 22, bold: true, color: WHITE });
  T(s, d, { x: 1.6, y: y + 0.5, w: 10.8, h: 0.6, fontSize: 16, color: ON_DARK });
});
T(s, "Code: " + REPO, { x: 0.8, y: 6.8, w: 11.5, h: 0.4, fontSize: 14, color: "7FD1C4" });
s.addNotes(
  "To wrap up. Data locality optimization is the most common fix in real HPC software, and data " +
  "structures plus micro-architecture issues cause about seventy percent of the bugs in the study. My " +
  "prototype showed the technique carries over to Python. Changing only the layout or the access order " +
  "gave speedups from 1.34 to 18 times, and up to 593 times when it also let NumPy vectorize the loop. " +
  "Where I could isolate the cache effect, the theory matched my measurements pretty closely. If I had " +
  "to boil it down to one rule for numerical Python code, it would be: keep your numbers in contiguous " +
  "typed arrays, split them by field when a kernel only needs a few fields, and arrange your data and " +
  "your loops so things used together are stored together. Thanks for watching. The references are on " +
  "the next slide.");

// --------------------------------------------------------------------------- 12. references
s = pres.addSlide({ masterName: "CONTENT" });
kicker(s, "11", "Sources");
s.addText("References", { placeholder: "title" });
const refs = [
  "Azad, M. A. K., Iqbal, N., Hassan, F., & Roy, P. (2023). An empirical study of high performance computing (HPC) performance bugs. In 2023 IEEE/ACM 20th International Conference on Mining Software Repositories (MSR) (pp. 194–206). IEEE. https://doi.org/10.1109/MSR59073.2023.00037",
  "Calder, B., Krintz, C., John, S., & Austin, T. (1998). Cache-conscious data placement. In Proceedings of ASPLOS VIII (pp. 139–149). ACM. https://doi.org/10.1145/291069.291036",
  "Jacob, B., Ng, S. W., & Wang, D. T. (2008). Memory systems: Cache, DRAM, disk. Morgan Kaufmann.",
  "McKee, S. A. (2004). Reflections on the memory wall. In Proceedings of the 1st Conference on Computing Frontiers (p. 162). ACM. https://doi.org/10.1145/977091.977115",
  "Mellor-Crummey, J., Whalley, D., & Kennedy, K. (2001). Improving memory hierarchy performance for irregular applications using data and computation reorderings. International Journal of Parallel Programming, 29(3), 217–247. https://doi.org/10.1023/A:1011119519789",
  "Oliphant, T. E. (2007). Python for scientific computing. Computing in Science & Engineering, 9(3), 10–20. https://doi.org/10.1109/MCSE.2007.58",
  "Python Software Foundation. (2025). Data model. In The Python language reference (Version 3.13). https://docs.python.org/3.13/reference/datamodel.html",
  "Wolf, M. E., & Lam, M. S. (1991). A data locality optimizing algorithm. In Proceedings of PLDI '91 (pp. 30–44). ACM. https://doi.org/10.1145/113445.113449",
];
T(s, refs.map((r, k) => ({ text: r, options: { breakLine: k < refs.length - 1, indentLevel: 0 } })),
  { x: 0.6, y: 1.4, w: 12.1, h: 5.45, fontSize: 13, paraSpaceAfter: 5, valign: "top", color: INK });
s.addNotes("These are the sources I used for the presentation and the report. Thanks again.");

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote", path.basename(OUT)));
