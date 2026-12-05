"""
make_script_doc.py - Final_Project_Presentation_Script.docx: the narration
for each slide, read from the speaker notes of Final_Project_Presentation.pptx.

    pip install python-pptx
    python3 docs_src/make_script_doc.py
"""

import os
import sys

from pptx import Presentation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_common import Paper  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
deck = Presentation(os.path.join(BASE, "Final_Project_Presentation.pptx"))

P = Paper()
P.title_page("Data Locality as a Data Structure Optimization in HPC: Presentation Narration Script",
             ["Final Project, Part 2: Presentation"])
P.h1("Narration Script")
total = 0
for i, slide in enumerate(deck.slides, 1):
    title = next((sh.text_frame.text for sh in slide.shapes
                  if sh.is_placeholder and sh.placeholder_format.type == 1), None)
    if not title:
        title = {1: "Title Slide", 11: "Conclusion"}.get(i, f"Slide {i}")
    notes = slide.notes_slide.notes_text_frame.text.strip()
    words = len(notes.split())
    total += words
    P.h2(f"Slide {i}: {title}  (about {words / 140 * 60:.0f} seconds)")
    P.p(notes)
P.p(f"Total: {total} words, about {total / 140:.1f} minutes at 140 words per minute.", italic=True)
P.save(os.path.join(BASE, "Final_Project_Presentation_Script.docx"))
