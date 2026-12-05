"""
docx_common.py - APA 7 student-paper formatting shared by the two Word
documents (report and source-code document).

US Letter, 1-inch margins, Times New Roman 12 pt, double spacing, page number
top right, bold centered level-1 headings, bold flush-left level-2 headings,
APA figure and table captions, hanging-indent references.
"""

import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

CENTER = WD_ALIGN_PARAGRAPH.CENTER
LEFT = WD_ALIGN_PARAGRAPH.LEFT

STUDENT = "Hareesh Devulapalli"
STUDENT_ID = "005044231"
COURSE = "MSCS-532: Algorithms and Data Structures"
INSTRUCTOR = "Michael Solomon"
UNIVERSITY = "PhD in Information Technology, University of the Cumberlands"
DATE = "December 4, 2026"
REPO = "https://github.com/hareeshdevulapalli/MSCS532_Final_Project"


def _fonts(rpr, name):
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(attr), name)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if fonts.get(qn(attr)) is not None:
            del fonts.attrib[qn(attr)]


class Paper:
    def __init__(self):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
        for edge in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(sec, edge, Inches(1))
        st = self.doc.styles["Normal"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        _fonts(st.element.get_or_add_rPr(), "Times New Roman")
        f = st.paragraph_format
        f.line_spacing_rule = WD_LINE_SPACING.DOUBLE
        f.space_before = Pt(0)
        f.space_after = Pt(0)
        for name, align in (("Heading 1", CENTER), ("Heading 2", LEFT), ("Heading 3", LEFT)):
            h = self.doc.styles[name]
            h.font.name = "Times New Roman"
            h.font.size = Pt(12)
            h.font.bold = True
            h.font.italic = name == "Heading 3"
            h.font.color.rgb = RGBColor(0, 0, 0)
            _fonts(h.element.get_or_add_rPr(), "Times New Roman")
            pf = h.paragraph_format
            pf.alignment = align
            pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.keep_with_next = True
        self._page_numbers(sec)
        self.fig_no = 0
        self.tab_no = 0

    # ------------------------------------------------------------------ basics
    def _page_numbers(self, section):
        p = section.header.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = p.add_run()
        for kind, code in (("begin", None), (None, "PAGE"), ("end", None)):
            if kind:
                node = OxmlElement("w:fldChar")
                node.set(qn("w:fldCharType"), kind)
            else:
                node = OxmlElement("w:instrText")
                node.set(qn("xml:space"), "preserve")
                node.text = code
            run._r.append(node)

    @staticmethod
    def runs(par, text, bold=False, italic=False, size=None, font=None):
        """*text* -> italic.  `code` -> Courier New."""
        for i, chunk in enumerate(text.split("`")):
            is_code = i % 2 == 1
            for j, piece in enumerate(chunk.split("*") if not is_code else [chunk]):
                if not piece:
                    continue
                r = par.add_run(piece)
                r.bold = bold
                r.italic = italic or (not is_code and j % 2 == 1)
                if is_code or font:
                    r.font.name = font or "Courier New"
                    _fonts(r._r.get_or_add_rPr(), font or "Courier New")
                    r.font.size = Pt(size or 10.5)
                elif size:
                    r.font.size = Pt(size)
        return par

    def p(self, text="", align=None, indent=True, bold=False, italic=False, keep=False, single=False):
        par = self.doc.add_paragraph()
        if align is not None:
            par.alignment = align
        if indent:
            par.paragraph_format.first_line_indent = Inches(0.5)
        if keep:
            par.paragraph_format.keep_with_next = True
        if single:
            par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        if text:
            self.runs(par, text, bold=bold, italic=italic)
        return par

    def h1(self, text):
        self.doc.add_heading(text, level=1)

    def h2(self, text):
        self.doc.add_heading(text, level=2)

    def h3(self, text):
        self.doc.add_heading(text, level=3)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def bullets(self, items):
        for it in items:
            par = self.doc.add_paragraph(style="List Bullet")
            par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
            self.runs(par, it)

    # ------------------------------------------------------------------ title page
    def title_page(self, title, subtitle_lines):
        for _ in range(3):
            self.p(indent=False)
        self.p(title, CENTER, indent=False, bold=True)
        self.p(indent=False)
        for line in [STUDENT, f"Student ID: {STUDENT_ID}", UNIVERSITY, COURSE] + subtitle_lines + \
                    [f"Instructor: {INSTRUCTOR}", DATE]:
            self.p(line, CENTER, indent=False)
        self.page_break()

    # ------------------------------------------------------------------ figures and tables
    def figure(self, path, title, note=None, width=6.5):
        self.fig_no += 1
        self.p(f"Figure {self.fig_no}", indent=False, bold=True, keep=True)
        self.p(title, indent=False, italic=True, keep=True)
        par = self.doc.add_paragraph()
        par.alignment = CENTER
        par.paragraph_format.keep_with_next = bool(note)
        par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        par.add_run().add_picture(path, width=Inches(width))
        if note:
            n = self.p(indent=False)
            self.runs(n, "Note. ", italic=True)
            self.runs(n, note)
        return self.fig_no

    def table(self, title, header, rows, widths, note=None, size=10):
        self.tab_no += 1
        self.p(f"Table {self.tab_no}", indent=False, bold=True, keep=True)
        self.p(title, indent=False, italic=True, keep=True)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for ci, w in enumerate(widths):
            for row in t.rows:
                row.cells[ci].width = Inches(w)
        for ri, data in enumerate([header] + rows):
            for ci, val in enumerate(data):
                cell = t.rows[ri].cells[ci]
                par = cell.paragraphs[0]
                par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                par.paragraph_format.space_before = Pt(2)
                par.paragraph_format.space_after = Pt(2)
                self.runs(par, str(val), bold=False, size=size)
                for r in par.runs:
                    r.font.size = Pt(size)
                    r.bold = ri == 0
        self._apa_borders(t)
        if note:
            n = self.p(indent=False)
            self.runs(n, "Note. ", italic=True)
            self.runs(n, note)
        else:
            self.p(indent=False)
        return self.tab_no

    @staticmethod
    def _apa_borders(table):
        """APA tables: horizontal rules above and below the header and at the bottom only."""
        tbl = table._tbl
        pr = tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "bottom"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "8")
            el.set(qn("w:color"), "000000")
            borders.append(el)
        for edge in ("left", "right", "insideH", "insideV"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "nil")
            borders.append(el)
        pr.append(borders)
        for cell in table.rows[0].cells:
            tcpr = cell._tc.get_or_add_tcPr()
            tb = OxmlElement("w:tcBorders")
            el = OxmlElement("w:bottom")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "6")
            el.set(qn("w:color"), "000000")
            tb.append(el)
            tcpr.append(tb)

    # ------------------------------------------------------------------ references
    def references(self, refs):
        h = self.doc.add_heading("References", level=1)
        h.paragraph_format.page_break_before = True
        for ref in refs:
            par = self.doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.5)
            par.paragraph_format.first_line_indent = Inches(-0.5)
            self.runs(par, ref)

    def code_block(self, text, size=8.5):
        """Source listing: single-spaced Courier New in a light gray box."""
        for line in text.rstrip("\n").split("\n"):
            par = self.doc.add_paragraph()
            pf = par.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
            pf.space_after = Pt(0)
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), "F3F3F1")
            par._p.get_or_add_pPr().append(shd)
            r = par.add_run(line if line else " ")
            r.font.name = "Courier New"
            _fonts(r._r.get_or_add_rPr(), "Courier New")
            r.font.size = Pt(size)

    def save(self, path):
        self.doc.save(path)
        print("wrote", os.path.basename(path))
