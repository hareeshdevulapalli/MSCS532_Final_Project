"""
make_screenshots.py - runs the project's commands and saves their real
terminal output as PNG images in screenshots/ (for the Word documents).

    python3 tools/make_screenshots.py
"""

import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "screenshots")
os.makedirs(OUT, exist_ok=True)

FONT_PATHS = ["/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf",
              "/Library/Fonts/Courier New.ttf"]
FONT = next(ImageFont.truetype(p, 26) for p in FONT_PATHS if os.path.exists(p))
BG, FG, PROMPT, BAR = (16, 38, 41), (226, 236, 234), (95, 211, 195), (28, 58, 62)


def render(lines, name, title):
    width_chars = max(80, max(len(l) for l in lines) + 2)
    cw = FONT.getbbox("M")[2]
    lh = 34
    w, h = int(cw * width_chars) + 40, lh * len(lines) + 90
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 44], fill=BAR)
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]):
        d.ellipse([16 + i * 30, 13, 34 + i * 30, 31], fill=c)
    d.text((w // 2, 22), title, fill=(170, 170, 175), font=FONT, anchor="mm")
    y = 64
    for line in lines:
        d.text((20, y), line, fill=PROMPT if line.startswith("$ ") else FG, font=FONT)
        y += lh
    img.save(os.path.join(OUT, name))
    print("wrote", name)


def run(cmd, name, title, keep=None):
    proc = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True, shell=True)
    text = (proc.stdout + proc.stderr).rstrip("\n").splitlines()
    if keep:
        text = keep(text)
    render([f"$ {cmd}"] + text, name, title)


def main():
    py = "python3"
    run(f"{py} -m unittest -v tests.test_locality", "01_tests.png", "MSCS532_Final_Project - unit tests",
        keep=lambda t: [l.replace("(tests.test_locality.", "(") for l in t])
    run(f"{py} demo.py", "02_demo.png", "MSCS532_Final_Project - demo")
    run(f"{py} experiments.py --quick", "03_experiments_quick.png", "MSCS532_Final_Project - quick benchmark run",
        keep=lambda t: [l if len(l) < 150 else l[:147] + "..." for l in t])
    with open(os.path.join(BASE, "results", "log.txt")) as fh:
        log = fh.read().splitlines()
    cut = lambda a, b: [l for l in log[log.index(next(x for x in log if x.startswith(a))):
                                      log.index(next(x for x in log if x.startswith(b)))] if l]
    e1 = [l.replace("SoA speedup vs shuffled list", "SoA vs shuffled") for l in cut("E1", "E2")]
    render(["$ python3 experiments.py      # full run, excerpt E1"] + e1, "04_full_e1.png",
           "MSCS532_Final_Project - full run (results/log.txt)")
    render(["$ python3 experiments.py      # full run, excerpt E2-E4"] + cut("E2", "E5"), "05_full_e2_e4.png",
           "MSCS532_Final_Project - full run (results/log.txt)")
    render(["$ python3 experiments.py      # full run, excerpt E5-E7"] + cut("E5", "total time") + [log[-1]],
           "06_full_e5_e7.png", "MSCS532_Final_Project - full run (results/log.txt)")


if __name__ == "__main__":
    sys.exit(main())
