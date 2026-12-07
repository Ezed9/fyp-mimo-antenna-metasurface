# /// script
# requires-python = ">=3.10"
# dependencies = ["python-docx>=1.1", "pillow>=10"]
# ///
"""Build the end-semester (major project) report: report/EndSem_Report.docx and, with LibreOffice, a PDF next to it.

Layout follows the department's "Major Project Report" format (attached by the team, Dec 2026): title page, declaration,
certificate, acknowledgement, a one-page abstract, table of contents, lists of figures and tables, timeline, chapters,
conclusion and recommendations, references (IEEE, numbered in order of first citation) and appendices. Times New Roman,
16 pt bold chapter names, 14 pt bold headings, 12 pt text, 1.5 line spacing, margins 1" top/bottom/right and 1.5" left,
running header "B. Tech. (ECE)  PROJECT REPORT  2026-27" and footer with the institute name and "Page X of N".
The document is opened from the college template (report/UG_Project_Report_Template.docx) for its styles, and its body
is replaced.

Facts. Every number comes from the repository: report/literature.py (THIS_WORK and the papers), the mid-sem report
builder (report/build_report.py), MIDSEM_STUDY_PACK.md, GAP_STUDY.md and simulation/results/, and the paper 2 draft
(paper2/), whose S-parameter numbers are re-computed from paper2/data/*.s2p by report/make_endsem_figures.py.

Build: run make_endsem_figures.py first (it draws the MIMO plots and the design flow), then this script. It renders the
PDF twice: the first pass finds the page of every heading, figure and table, the second writes those page numbers into
the contents lists and the "of N" of the footer (LibreOffice does not compute Word's SECTIONPAGES field; Word does).

    uv run report/make_endsem_figures.py
    uv run report/build_endsem_report.py
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import build_report as br
import docx_helpers as dh
import literature as lit
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "figures"
SIM = ROOT / "simulation" / "results"
PAPER2 = ROOT / "paper2" / "Paper2_Decagonal_MIMO_PatchMetasurface.docx"
OUT = ROOT / "report" / "EndSem_Report.docx"

TEXT = 12.0          # body text, pt
CAP = 11.0           # captions
TAB = 10.5           # table text
LINE = 1.5           # line spacing of running text
TEXT_W = 6.0         # 8.5 in - 1.5 in - 1.0 in
dh.TEXT_W = TEXT_W

PJ = lit.PROJECT
TW = lit.THIS_WORK
MONTH = "DECEMBER 2026"
GAP = lit.GAP_MM


def nb(text: str) -> str:
    return br.nb(text)


# ============================================================================= figures from the paper 2 draft
_P2_DIR: Path | None = None


def p2(name: str) -> Path:
    """A picture embedded in the paper 2 draft, extracted once to a temporary folder (the draft is not modified)."""
    global _P2_DIR
    if _P2_DIR is None:
        _P2_DIR = Path(tempfile.mkdtemp(prefix="paper2_media_"))
        with zipfile.ZipFile(PAPER2) as z:
            for n in z.namelist():
                if n.startswith("word/media/"):
                    (_P2_DIR / Path(n).name).write_bytes(z.read(n))
    return _P2_DIR / name


# Pictures of the paper 2 draft, in the order they appear there.
P2_MODEL = "image9.png"          # assembled model, seen from the metasurface side
P2_ANT, P2_MS = "image10.png", "image11.png"   # front views: antenna board, patch metasurface
P2_PAT_NO = ("image15.png", "image16.png")     # phi = 90 deg directivity at 8 GHz, ports 1 and 2, no metasurface
P2_PAT_MS = ("image17.png", "image18.png")     # the same with the metasurface
P2_DIR_F, P2_RGAIN_F, P2_GAIN_F = "image19.png", "image20.png", "image21.png"  # vs frequency, port 1 (top: without)


# ============================================================================= context
@dataclass
class Ctx:
    doc: object
    cite: dh.Citer
    fig_n: int = 0
    tab_n: int = 0
    eq_n: int = 0
    heads: list[tuple[int, str]] = field(default_factory=list)
    figs: list[tuple[int, str]] = field(default_factory=list)
    tabs: list[tuple[int, str]] = field(default_factory=list)
    toc_names: dict[str, str] = field(default_factory=dict)

    # ---- text
    def p(self, text: str, keep_next: bool = False, align=dh.JUSTIFY, indent: bool = False) -> Paragraph:
        par = dh.para(self.doc, nb(text), self.cite, size=TEXT, align=align, space_after=6, keep_next=keep_next)
        par.paragraph_format.line_spacing = LINE
        if indent:
            par.paragraph_format.left_indent = Inches(0.3)
        return par

    def numbered(self, items: list[str]) -> None:
        for k, it in enumerate(items, 1):
            par = self.doc.add_paragraph()
            par.alignment = dh.JUSTIFY
            pf = par.paragraph_format
            pf.left_indent, pf.first_line_indent = Inches(0.35), Inches(-0.35)
            pf.tab_stops.add_tab_stop(Inches(0.35))
            pf.space_after, pf.line_spacing = Pt(4), LINE
            dh.add_runs(par, f"{k}.\t" + self.cite.render(nb(it)), TEXT)

    def chapter(self, number: int | None, title: str) -> None:
        text = f"{number}. {title.upper()}" if number else title.upper()
        self.heads.append((1, text))
        self.toc_names[text] = f"{number}. {title}" if number else title
        heading(self.doc, text, 1)

    def h2(self, text: str) -> None:
        self.heads.append((2, text))
        heading(self.doc, text, 2)

    def h3(self, text: str) -> None:
        self.heads.append((3, text))
        heading(self.doc, text, 3)

    # ---- numbered things
    def nf(self, k: int = 1) -> int:
        return self.fig_n + k

    def nt(self, k: int = 1) -> int:
        return self.tab_n + k

    def ne(self, k: int = 1) -> int:
        return self.eq_n + k

    def fig(self, src: Path, caption: str, short: str, width: float = TEXT_W, crop=None) -> int:
        self.fig_n += 1
        par = dh.image(self.doc, src, width, crop)
        par.paragraph_format.space_before = Pt(6)
        self._cap(caption, short)
        return self.fig_n

    def fig_pair(self, a: Path, b: Path, caption: str, short: str, w1: float = 2.9, w2: float | None = None,
                 s1: str = "(a)", s2: str = "(b)", crop1=None, crop2=None) -> int:
        self.fig_n += 1
        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(0)
        spacer.paragraph_format.keep_with_next = True
        dh.two_images(self.doc, a, b, width1=w1, width2=w2, subcap1=s1, subcap2=s2, crop1=crop1, crop2=crop2,
                      sub_size=CAP)
        self._cap(caption, short)
        return self.fig_n

    def _cap(self, caption: str, short: str) -> None:
        par = dh.seq_caption(self.doc, "Fig.", self.fig_n, nb(caption), self.cite, size=CAP)
        par.paragraph_format.space_after = Pt(10)
        par.paragraph_format.line_spacing = 1.0
        self.figs.append((self.fig_n, short))

    def table(self, caption: str, short: str, header: list[str], rows: list[list[str]], widths: list[float],
              size: float = TAB, highlight_last: bool = False) -> int:
        self.tab_n += 1
        cap = dh.seq_caption(self.doc, "Table", self.tab_n, nb(caption), self.cite, above=True, size=CAP)
        cap.paragraph_format.space_before = Pt(8)
        cap.paragraph_format.line_spacing = 1.0
        dh.table(self.doc, header, [[nb(v) for v in r] for r in rows], widths, size=size, cite=self.cite,
                 highlight_last=highlight_last)
        cap.paragraph_format.keep_with_next = True
        tbl = self.doc.tables[-1]
        for i, row in enumerate(tbl.rows):          # keep the whole table on one page
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if i < len(tbl.rows) - 1:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        para.paragraph_format.keep_with_next = True
        self.doc.paragraphs[-1].paragraph_format.space_after = Pt(6)
        self.tabs.append((self.tab_n, short))
        return self.tab_n

    def eq(self, name: str) -> int:
        """Numbered display equation: the picture drawn by make_endsem_figures.py, centred, number at the right."""
        from PIL import Image
        self.eq_n += 1
        path = FIGS / f"endsem_eq_{name}.png"
        with Image.open(path) as im:
            w_in = im.size[0] / 600  # drawn at 600 dpi with 12 pt text: natural size
        par = self.doc.add_paragraph()
        pf = par.paragraph_format
        pf.tab_stops.add_tab_stop(Inches(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
        pf.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        pf.space_before, pf.space_after, pf.keep_together = Pt(6), Pt(8), True
        dh.style_run(par.add_run("\t"), TEXT)
        par.add_run().add_picture(str(path), width=Inches(w_in))
        dh.style_run(par.add_run(f"\t({self.eq_n})"), TEXT)
        return self.eq_n


# ============================================================================= low-level formatting
def _black_bold(par: Paragraph) -> None:
    for r in par.runs:
        r.font.color.rgb = RGBColor(0, 0, 0)


def heading(doc, text: str, level: int) -> Paragraph:
    style = {1: "Heading 1", 2: "Heading 2", 3: "Heading 3"}[level]
    size = {1: 16, 2: 14, 3: 12}[level]
    par = doc.add_paragraph(style=style)
    dh._mark_font(par, size)
    dh.add_runs(par, text, size, bold=True, italic=False)
    _black_bold(par)
    pf = par.paragraph_format
    pf.keep_with_next = True
    pf.line_spacing = 1.15
    if level == 1:
        pf.page_break_before = True
        pf.space_before, pf.space_after = Pt(0), Pt(18)
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        pf.space_before, pf.space_after = Pt(12 if level == 2 else 8), Pt(6 if level == 2 else 4)
    return par


def centred(doc, text: str, size: float, bold: bool = False, italic: bool = False, before: float = 0,
            after: float = 0) -> Paragraph:
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    dh.add_runs(par, text, size, bold=bold or None, italic=italic or None)
    pf = par.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), 1.15
    return par


def plain(doc, text: str, size: float = TEXT, bold: bool = False, align=dh.JUSTIFY, after: float = 6,
          line: float = LINE, before: float = 0) -> Paragraph:
    par = doc.add_paragraph()
    par.alignment = align
    dh.add_runs(par, text, size, bold=bold or None)
    pf = par.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    return par


def front_title(doc, text: str) -> Paragraph:
    """Unnumbered front-matter title (Heading 1 so it can be listed in the contents)."""
    par = doc.add_paragraph(style="Heading 1")
    dh._mark_font(par, 16)
    dh.add_runs(par, text, 16, bold=True)
    _black_bold(par)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = par.paragraph_format
    pf.page_break_before = True
    pf.space_before, pf.space_after, pf.keep_with_next = Pt(0), Pt(18), True
    return par


def annexure_label(doc, text: str) -> None:
    par = plain(doc, text, 11.5, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, after=6, line=1.0)
    par.paragraph_format.page_break_before = True


def _set_margins(section) -> None:
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(1.0)
    section.left_margin, section.right_margin = Inches(1.5), Inches(1.0)
    section.header_distance = section.footer_distance = Inches(0.45)


def _pg_num(section, fmt: str | None, start: int) -> None:
    pg = section._sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        section._sectPr.append(pg)
    if fmt:
        pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(start))


def _header(hdr) -> None:
    par = hdr.paragraphs[0]
    par.text = ""
    pf = par.paragraph_format
    pf.tab_stops.add_tab_stop(Inches(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    dh.add_runs(par, "B. Tech. (ECE)\tPROJECT REPORT\t2026-27", 12, bold=True)
    # thin rule under the header
    ppr = par._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "808080")):
        b.set(qn(k), v)
    bdr.append(b)
    ppr.append(bdr)


def _footer(ftr, total: int | None) -> None:
    par = ftr.paragraphs[0]
    par.text = ""
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(2)
    dh.add_runs(par, "NATIONAL INSTITUTE OF TECHNOLOGY SILCHAR, ASSAM, INDIA", 10.5)
    p2_ = ftr.add_paragraph()
    p2_.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if total is None:  # front matter: roman page number
        dh.field(p2_, "PAGE", "i", 11)
    else:
        dh.style_run(p2_.add_run("Page "), 11)
        dh.field(p2_, "PAGE", "1", 11)
        dh.style_run(p2_.add_run(" of "), 11)
        dh.field(p2_, "SECTIONPAGES", str(total), 11)


def roman(n: int) -> str:
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


# ============================================================================= front matter
STUDENTS = PJ["students"]
GUIDE, CO_GUIDE = "Dr. Ujjal Chakraborty", "Mr. Sovan Bhattacharya"
TITLE = PJ["title"]


def title_page(doc) -> None:
    centred(doc, TITLE.upper(), 22, bold=True, before=30, after=18)
    centred(doc, "A Project Report", 14, bold=True, after=4)
    centred(doc, "submitted in partial fulfilment of the requirements for the degree of", 12, italic=True, after=0)
    centred(doc, "Bachelor of Technology in Electronics and Communication Engineering", 12, italic=True, after=22)
    centred(doc, "Submitted by:", 14, bold=True, italic=True, after=8)
    for name, roll in STUDENTS:
        centred(doc, f"{name.upper()} ({roll})", 16, bold=True, after=4)
    centred(doc, "Under the guidance of", 14, italic=True, before=18, after=6)
    centred(doc, f"{GUIDE.upper()}", 16, bold=True, after=0)
    centred(doc, "Associate Professor, Department of ECE", 12, after=8)
    centred(doc, f"{CO_GUIDE.upper()} (CO-GUIDE)", 16, bold=True, after=0)
    centred(doc, "PhD Scholar, Department of ECE", 12, after=18)
    logo = doc.add_paragraph()
    logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo.add_run().add_picture(str(FIGS / "nits_logo.png"), width=Inches(1.45))
    logo.paragraph_format.space_after = Pt(16)
    for t in ("DEPARTMENT OF ELECTRONICS AND COMMUNICATION ENGINEERING", "NATIONAL INSTITUTE OF TECHNOLOGY SILCHAR,",
              "SILCHAR, ASSAM (INDIA)-788010", MONTH):
        centred(doc, t, 12, bold=True, after=3)


def declaration(doc) -> None:
    annexure_label(doc, "Annexure-2")
    par = doc.add_paragraph(style="Heading 1")
    dh._mark_font(par, 16)
    dh.add_runs(par, "DECLARATION", 16, bold=True)
    _black_bold(par)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(24)
    plain(doc, f"We hereby declare that the project entitled “{TITLE}” is our original work and the project has not "
               "formed the basis for the award of any other degree, diploma, fellowship or any other similar titles.",
          after=12)
    plain(doc, "Wherever we have used the work of others, we have cited it in the text and listed it in the "
               "references. All results in this report are from our own simulations.", after=40)
    t = doc.add_table(rows=len(STUDENTS) + 1, cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(("Name of the Student", "Roll No.", "Signature")):
        c = t.cell(0, j)
        dh.add_runs(c.paragraphs[0], h, 12, bold=True)
    for i, (name, roll) in enumerate(STUDENTS, 1):
        dh.add_runs(t.cell(i, 0).paragraphs[0], name, 12)
        dh.add_runs(t.cell(i, 1).paragraphs[0], roll, 12)
        dh.add_runs(t.cell(i, 2).paragraphs[0], "____________________", 12)
    for row in t.rows:
        row.height = Inches(0.5)
        for j, w in enumerate((2.6, 1.2, 2.2)):
            row.cells[j].width = Inches(w)
    plain(doc, "Place: Silchar", bold=True, before=36, after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
    plain(doc, "Date:", bold=True, after=6, align=WD_ALIGN_PARAGRAPH.LEFT)


def certificate(doc) -> None:
    annexure_label(doc, "Annexure-3")
    par = doc.add_paragraph(style="Heading 1")
    dh._mark_font(par, 16)
    dh.add_runs(par, "CERTIFICATE", 16, bold=True)
    _black_bold(par)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(24)
    names = ", ".join(f"{n} ({r})" for n, r in STUDENTS[:-1]) + f" and {STUDENTS[-1][0]} ({STUDENTS[-1][1]})"
    plain(doc, f"This is to certify that the project titled “{TITLE}” is the bona fide work carried out by {names}, "
               "students of B Tech (ECE) of National Institute of Technology Silchar (An Institute of National "
               "Importance under MHRD, Govt. of India), Silchar, Assam, India during the academic year 2026-27.",
          after=60)
    for who, desig in ((f"{GUIDE}", "Associate Professor, Department of ECE"),
                       (f"{CO_GUIDE}", "PhD Scholar, Department of ECE")):
        plain(doc, "____________________________", align=WD_ALIGN_PARAGRAPH.RIGHT, after=0, line=1.0)
        plain(doc, "Name and Signature of the " + ("Supervisor" if who == GUIDE else "Co-Supervisor"), bold=True,
              align=WD_ALIGN_PARAGRAPH.RIGHT, after=0, line=1.0)
        plain(doc, f"{who}, {desig}", align=WD_ALIGN_PARAGRAPH.RIGHT, after=8, line=1.0)
        plain(doc, "Place: Silchar", bold=True, after=2, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.0)
        plain(doc, "Date:", bold=True, after=40, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.0)


def acknowledgement(doc) -> None:
    front_title(doc, "ACKNOWLEDGEMENT")
    for t in (
        f"We thank our supervisor, {GUIDE}, Associate Professor in the Department of Electronics and Communication "
        "Engineering, for giving us this project and for his guidance through both semesters. His questions at "
        "every review made us check our results more carefully than we would have on our own.",
        f"We are grateful to our co-guide, {CO_GUIDE}, PhD Scholar in the department, who spent many hours with us "
        "on the CST models, the simulation settings and the two papers. Much of what we learned about antenna "
        "simulation, we learned from him.",
        "We also thank the Department of Electronics and Communication Engineering, NIT Silchar, for the facilities "
        "and the evaluation panels for their comments at the mid-semester review, which shaped the second half of "
        "the work. Finally, we thank our families and friends for their patience and support.",
    ):
        plain(doc, t, after=10)
    plain(doc, "Chanswarang Boro, Nishit Baishya, Anushka Dam, Sanjana", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
          before=24, line=1.0)


def abstract(doc, c: Ctx) -> None:
    front_title(doc, "ABSTRACT")
    lo, hi = TW["band_ghz"]
    texts = [
        "Printed monopoles cover very wide bands but radiate on both sides of the board, so their gain is low, and "
        "when two of them share a board for multiple-input multiple-output (MIMO) use they couple to each other. "
        "This project studies whether a thin metasurface placed close to such antennas can help with both problems. "
        "All the work is full-wave simulation in CST Studio Suite.",
        f"We first designed a coplanar-waveguide (CPW) fed decagonal monopole on a 50 × 50 × 1.6 mm FR-4 board. By "
        "sweeping the position of the ground edge and then the patch radius, one parameter at a time, we reached "
        f"S_{{11}} below −10 dB from {lo:.2f} to {hi:.2f} GHz. A copper-backed 6 × 5 split-ring metasurface {GAP} mm "
        f"behind it raised the peak directivity from {TW['dir_peak_alone'][0]} to {TW['dir_peak_ms'][0]} dBi over "
        "1–6 GHz, but opened three narrow mismatch bands between 3.0 and 5.6 GHz. A check with a second solver "
        "showed why: a copper-backed surface this close shorts out the low band, and the match only comes back "
        "when the gap is about 30 mm.",
        "In the second stage, two decagonal monopoles of 13 mm circumradius were placed side by side on a "
        "100 × 50 mm board to form a two-port MIMO antenna, and an 11 × 10 grid of rectangular copper patches, with "
        "no copper behind it, was added 3.4 mm away. Both ports stay matched from 1.74 to 15 GHz except 5.47–5.76 GHz (from 1.80 GHz without "
        "the metasurface). Above 4.5 GHz the metasurface raises the worst isolation from 13.3 to 16.3 dB, and isolation "
        "of 20 dB or more now holds at 57 % of the matched frequencies instead of 4 %. Near the bottom of the band, "
        "though, the coupling gets slightly worse. The envelope correlation coefficient stays at or below "
        "0.040, and the largest realised gain over 3.1–15 GHz averages 5.8 dBi with the metasurface against "
        "4.7 dBi without it.",
        "A paper on a tri-band octagonal monopole with a 4 × 4 patch metasurface has been accepted, and a second "
        "paper on the two-port antenna has been drafted. Fabrication and measurement are the main work left.",
    ]
    for t in texts:
        plain(doc, nb(t), after=8)
    plain(doc, "**Keywords:** wideband antenna, CPW-fed monopole, metasurface, MIMO antenna, isolation, envelope "
               "correlation coefficient.", after=0, before=6)


def timeline(doc, c: Ctx) -> None:
    front_title(doc, "TIMELINE")
    plain(doc, "The table below lists our work in the order it was done. The dates are those of the results and "
               "drafts saved in our project repository; work before October 2026 is grouped in the first row.",
          after=8)
    rows = [
        ["Up to early Oct 2026", "Literature survey; CST model of the CPW-fed decagonal monopole; L_{g} and R sweeps; "
         "optimised single antenna", "Done"],
        ["5–7 Oct 2026", "6 × 5 split-ring metasurface at 2 mm; S_{11} and directivity with and without it; "
         "mid-semester report and evaluation (7 Oct)", "Done"],
        ["6 Oct 2026 onward", "Air-gap check with a second solver (openEMS): gap sweep from 3.9 to 40 mm, metal-plate "
         "control, realised gain at 30 mm", "Done"],
        ["Nov 2026", "First draft of a MIMO paper", "Replaced"],
        ["Dec 2026 (data of 5 Dec)", "Two-port decagonal MIMO antenna with an 11 × 10 rectangular-patch metasurface: "
         "S-parameters, ECC, patterns and gain; paper 2 draft (6 Dec)", "Done"],
        ["Dec 2026", "End-semester report and presentation", "Done"],
        ["Next phase", "Fabrication of the MIMO antenna and the metasurface; VNA and anechoic chamber "
         "measurements", "Planned"],
    ]
    tab_n = c.tab_n  # the timeline table is listed but not counted in the chapter tables
    dh.table(doc, ["Period", "Work", "Status"], [[nb(x) for x in r] for r in rows], [1.45, 3.75, 0.8], size=TAB)
    c.tab_n = tab_n
    plain(doc, "Paper 1 (tri-band octagonal monopole with a 4 × 4 patch metasurface) was accepted during this "
               "period; its dates are not recorded in the repository, so they are not shown.", size=TAB,
          before=6, line=1.15)


# ============================================================================= chapter 1
def ch_introduction(c: Ctx) -> None:
    c.chapter(1, "Introduction")
    c.h2("1.1 Background and Motivation")
    c.p("A wireless link becomes faster in two ways. It can use more bandwidth, or it can send several streams at "
        "once over several antennas. The second idea is MIMO. Its benefit was worked out in the late 1990s: in a "
        "rich multipath channel the capacity grows roughly with the number of antennas at the two ends, with no "
        "extra spectrum or power [@foschini, telatar]. For a small terminal this means two or more antennas on one "
        "board, each of them wideband.")
    c.p("The usual wideband radiator on a printed board is the planar monopole. A disc or a polygon fed against a "
        "ground has several resonances close together, and they merge into one wide band [@agrawall, ray]. In the "
        "United States the band from 3.1 to 10.6 GHz was opened for low-power ultra-wideband (UWB) use in 2002 "
        "[@fcc], and most UWB antennas in the literature are monopoles of this kind. We feed ours with a coplanar "
        "waveguide (CPW). In a CPW the signal strip and its two ground strips lie on the same face of the board, "
        "so the back of the board is bare and no vias are needed [@simons].")
    c.p("The monopole has two weak points for our purpose. It radiates nearly equally from both faces, so its gain "
        "stays at a few dBi [@balanis]. And when two monopoles sit side by side on one board, some of the power fed "
        "to one is picked up by the other. This coupling lowers the efficiency of each port and makes the signals "
        "of the two ports more alike, which is the opposite of what MIMO needs [@sharawi].")
    c.p("A metal plate behind a monopole sends the backward wave to the front, but a plain plate must be about a "
        "quarter wavelength away to do this in phase. At 3.1 GHz that is 24.2 mm. A metasurface is a thin sheet of "
        "small, repeated metal cells whose size and shape decide how it reflects and transmits a wave [@holloway]. "
        "With the right cells it can sit much closer to the antenna. That is the idea we started from. Fig. "
        f"{c.nf()} sketches what we hoped for.")
    c.fig(FIGS / "concept_pattern.png",
          "Sketch of the idea (not a simulation): a printed monopole alone radiates to both sides (dashed), while "
          "a reflecting surface behind it should push the radiation to the front (solid).",
          "Sketch of the effect of a reflector on a monopole's pattern", width=2.6)

    c.h2("1.2 Problem Definition")
    c.p("The project title asks for a wideband MIMO antenna with a metasurface. We broke this into one question per "
        "stage. First, can a CPW-fed monopole on cheap FR-4 cover the whole 3.1–10.6 GHz band with margin on both "
        "sides? Second, does a metasurface placed only a few millimetres behind it raise its gain without spoiling "
        "the match? Third, when two such monopoles share one board, how does a nearby metasurface change their "
        "matching, the port-to-port coupling, the diversity figures and the radiation?")
    c.p("Everything in this report is simulated. We had no fabricated board by the end of the semester, so we say "
        "clearly where a claim rests on a single solver and where we checked it a second way.")

    c.h2("1.3 Objectives")
    c.numbered([
        "To design a CPW-fed decagonal monopole on FR-4 whose reflection coefficient stays below −10 dB over at "
        "least 3.1–10.6 GHz.",
        "To find the ground position and patch size that give the widest matched band, by sweeping one parameter at "
        "a time.",
        "To place a metasurface close behind the antenna and compare the match and the directivity with and "
        "without it, and to understand how the air gap affects the result.",
        "To build a two-port MIMO version, add a metasurface, and compare the S-parameters, isolation, envelope "
        "correlation coefficient (ECC), patterns and gain with and without it.",
        "To report the results in papers, and to prepare the design for fabrication and measurement.",
    ])

    c.h2("1.4 Project Overview and Specifications")
    n = c.nt()
    c.p(f"The work has two stages. In the first (up to the mid-semester review) we designed one antenna and a "
        "split-ring metasurface for it. In the second we moved to a two-port MIMO antenna with a different "
        f"metasurface made of rectangular patches. Table {n} collects the main specifications of both. The "
        "electromagnetic simulations were done in CST Studio Suite 2019 with its frequency-domain solver. One "
        "check of the air gap used the open-source FDTD solver openEMS [@openems], and the plots made from "
        "exported data were drawn in Python. We mention the tools only here, as the format asks.")
    c.table("Main specifications of the two designs.", "Main specifications of the two designs",
            ["Item", "Stage 1: single antenna", "Stage 2: two-port MIMO"],
            [
                ["Radiator", "CPW-fed regular decagon, R = 15 mm", "Two CPW-fed regular decagons, R = 13 mm"],
                ["Antenna board", "FR-4 (ε_{r} = 4.3, tan δ = 0.025), 50 × 50 × 1.6 mm",
                 "FR-4 (same), 100 × 50 × 1.6 mm, common ground"],
                ["Metasurface", "6 × 5 double split rings on 1.6 mm FR-4, copper back",
                 "11 × 10 rectangular patches on 1.6 mm FR-4, no copper back"],
                ["Air gap", f"{GAP} mm", "3.4 mm"],
                ["Target band", "3.1–10.6 GHz with margin", "Wideband, simulated up to 15 GHz"],
                ["Solver and range", "CST, frequency domain, 0–18 GHz", "CST, frequency domain, 1–15 GHz"],
            ],
            [1.35, 2.35, 2.3])

    c.h2("1.5 Organisation of the Report")
    c.p("Chapter 2 reviews the papers that shaped our design and ends with the gap we tried to address. Chapter 3 "
        "describes how we designed the single antenna, the split-ring metasurface, the air gap and the two-port "
        "antenna. Chapter 4 gives and discusses the results. Chapter 5 lists our publications, and Chapter 6 "
        "gives our conclusions and what we would do next. The appendices hold dimension tables and the full "
        "air-gap sweep.")


# ============================================================================= chapter 2
def ch_literature(c: Ctx) -> None:
    c.chapter(2, "Literature Survey")
    c.p("We read the literature in three groups: how wideband printed monopoles and their feeds work, how a surface "
        "behind an antenna changes its radiation, and how MIMO antennas with and without such surfaces have been "
        "built. The search used Google Scholar and the IEEE Xplore, ScienceDirect, Wiley, Nature and MDPI sites. "
        "For some papers we could only get the abstract and the publisher's page; where a value could not be "
        "confirmed we have left it out of the tables.")

    c.h2("2.1 Wideband Printed Monopoles and the CPW Feed")
    c.p("Agrawall, Kumar and Ray showed that a flat monopole of a simple shape, standing on a ground plane, can be "
        "treated as a thick cylindrical monopole, and that its lowest usable frequency follows from its height and "
        "its area [@agrawall]. Ray later extended the same estimate to printed monopoles on a substrate, adding a "
        "factor for the dielectric [@ray]. We used this estimate twice, once for each stage, as a sanity check of "
        "the simulated band edge. Simons' book on coplanar waveguides explains why the CPW suits such antennas: the "
        "line and its grounds sit on one face, the impedance is set by the strip and slot widths, and the ground "
        "beside the patch takes part in the radiation [@simons]. That last point is why the position of the ground "
        "edge became our first tuning parameter.")

    c.h2("2.2 Reflectors, Metasurfaces and the In-Phase Condition")
    c.p("Suppose a reflector lies a distance h behind an antenna. The wave that leaves the back of the antenna "
        "travels to the reflector and back, a path of 2h, and picks up the reflection phase φ_{R} on the way. It "
        f"adds to the wave leaving the front when the total phase is a whole number of cycles, as in ({c.ne()}).")
    c.eq("phase")
    c.p("Here k_{0} = 2π/λ_{0} and n is an integer. A metal plate reflects with φ_{R} = 180°, so the gap must be a "
        "quarter wavelength, and a fixed gap meets this at only one frequency. Sievenpiper and co-workers made a "
        "textured metal surface whose reflection phase passes through zero near its resonance, so it behaves like "
        "a magnetic wall there [@sievenpiper]. Yang and Rahmat-Samii took the range in which the phase stays "
        "between −90° and +90° as the useful band of such a surface [@yang]. Inside that range an antenna can be "
        "placed very close to the surface without its radiation being cancelled.")
    c.p("Metasurfaces are the two-dimensional form of metamaterials. Holloway and co-authors describe them as "
        "sheets of small scatterers whose geometry sets the amplitude and phase of the reflected and transmitted "
        "fields [@holloway]. The split-ring resonator, proposed by Pendry and colleagues, is one of the oldest "
        "such cells [@pendry]. The ring acts as an inductance and the split as a capacitance, so the cell has an LC "
        "resonance whose frequency is set by its dimensions; arrays of these rings were used in the first "
        "negative-index medium [@smith]. A much simpler cell is a plain square or rectangular patch. Luukkonen and "
        "co-workers showed that a dense array of patches acts, at low frequency, as a capacitive sheet whose value "
        "depends mainly on the gaps between the patches [@luukkonen2008].")

    c.h2("2.3 Single Wideband Antennas with a Surface Behind Them")
    c.p("Sen and colleagues put a sheet of double split rings behind a circular UWB monopole. They changed the "
        "angle of the split from one column to the next, which spreads the resonances and keeps the reflection in "
        "phase over a wider band, and they report a gain rise of about 5.5 dB [@sen2017]. This was the only paper "
        "we found with split-ring cells behind a UWB monopole, and it is why we chose split rings for stage 1.")
    c.p("Al-Gburi and co-workers started from a 15 mm disc on 1.6 mm FR-4 and turned it into a CPW-fed ring "
        "monopole, which is very close to our first antenna. Below it they placed a 19 × 19 frequency selective surface (FSS) backed by a ground "
        "plane. The measured gain rose from 6.7 to 11.5 dB, but the whole stack is 10 mm thick and the radiation "
        "efficiency dropped from 97 % to 89 % at 9.8 GHz [@algburi2022]. Hussain et al. backed a stub-loaded "
        "CPW hexagon on a Rogers substrate with a 5 × 5 FSS on a 9 mm foam spacer. With the FSS the matched "
        "band grew to 3–18 GHz (it was 5–17 GHz without it), and the peak gain went up by 4 dB, to 10.5 dBi "
        "[@hussain2023]. Hammache et al. kept a 30 × 30 mm "
        "CPW hexagon 20 mm above a 7 × 7 FSS and measured a realised gain of 8.4 dBi against 2.2 dBi for the "
        "antenna alone [@hammache2024]. AboEl-Hassan et al. used an artificial magnetic conductor (AMC) of 5 × 5 "
        "cells under a CPW octagonal monopole with an air gap, but only over 3.5–6.5 GHz [@aboelhassan2025].")
    c.p("The pattern in these papers is clear. A surface behind a wideband antenna can add 4 to 6 dB, but in most "
        "cases it sits 9 to 20 mm away, which is a large part of a wavelength at the bottom of the band. The one "
        "close-spaced design covers a narrow band only.")

    c.h2("2.4 Wideband MIMO Antennas without a Surface")
    c.p("For MIMO the main concern is isolation between the ports. Most four-port UWB designs get it by turning "
        "the neighbouring elements by 90°, so that they are cross-polarised. Yin et al. did this with CPW-fed "
        "elements on a 38 mm square board and kept the isolation above 17 dB from 3 to 20 GHz [@yin2021]. Wu et al. "
        "used a 45 mm board whose element grounds are joined and kept a similar isolation between 3.1 and "
        "13.1 GHz [@wu2022]. Zhang et al. put cross-shaped branches between the elements of a flexible CPW design "
        "and kept the isolation above 22 dB between 2.9 and 10.86 GHz [@zhang2022]; Ahmad et al. give above "
        "20 dB between 3 and 11 GHz [@ahmad2022]. A "
        "uniplanar four-port array with a notch band has also been published [@gomez2019]. All of these keep the "
        "ECC below 0.1.")
    c.p("ECC is usually computed from the S-parameters with the formula of Blanch, Romeu and Corbella "
        "[@blanch2003]. That formula assumes a lossless antenna. Hallbjörner and Sharawi both point out that on a "
        "lossy board it can give too low a value, and that the far-field method is the reliable one "
        "[@hallbjorner2005, sharawi2017, vaughan1987]. We kept this in mind when reading our own ECC numbers.")

    c.h2("2.5 MIMO Antennas with a Metasurface or Reflector")
    c.p("Hasan et al. put four orthogonal patches over a copper-backed 10 × 10 array of split rings, 12 mm away, "
        "on an 80 mm board. Between 3.08 and 7.75 GHz the realised gain went from 5.4 dBi up to 8.3 dBi, and the "
        "ports stayed more than 15.5 dB apart [@hasan2022]. Sufian et al. combined a patch metasurface with ground slots and "
        "shorting pins and got more than 32 dB of isolation, but only over 3.3–3.87 GHz [@sufian2021]. Din et al. "
        "used an FSS layer with a four-port design working at 3.8–6 GHz [@din2023]. For wider bands we found three "
        "kinds of loading: a reflector below a four-port antenna for 2.08–10.4 GHz [@mohanty2022], an AMC made of "
        "split rings below a quad-port hexagonal antenna for 2–12 GHz, with gain reaching 9.6 dBi [@alekya2026], "
        "and FSS layers behind four-port UWB antennas in two papers from this year [@nirmala2026, kumar2026]. Sehrai et al. and Wu et al. "
        "show other uses: a metasurface behind a millimetre-wave array for gain [@sehrai2021], and a "
        "polarisation-converting metasurface on a two-port wearable antenna [@wu2023].")

    c.h2("2.6 Comparison")
    n1, n2 = c.nt(), c.nt(2)
    c.p(f"Table {n1} compares the single-antenna designs with our stage 1 antenna, and Table {n2} compares the "
        "multi-port designs with our stage 2 antenna. The values are as the papers give them; a dash means the "
        "paper (or the part of it we could read) does not give the value.")
    c.table("Single wideband antennas with a surface behind them, and our stage 1 design.",
            "Single antennas with a surface behind them",
            ["Work", "Antenna", "Surface behind", "Gap", "Peak gain (dBi), without → with"],
            [
                ["Sen et al. [@sen2017]", "Circular UWB monopole", "Double split rings, graded splits", "-",
                 "rise of about 5.5 dB"],
                ["Al-Gburi et al. [@algburi2022]", "CPW ring monopole, FR-4", "19 × 19 FSS + ground plane",
                 "10 mm stack", "6.7 → 11.5"],
                ["Hussain et al. [@hussain2023]", "CPW hexagon, Rogers", "5 × 5 FSS", "9 mm", "6.5 → 10.5"],
                ["Hammache et al. [@hammache2024]", "CPW hexagon", "7 × 7 FSS", "20 mm", "2.2 → 8.4 (realised)"],
                ["AboEl-Hassan et al. [@aboelhassan2025]", "CPW octagon, 3.5–6.5 GHz", "5 × 5 AMC + ground",
                 "air gap", "up to 9.9–11.5"],
                ["**Stage 1 (ours)**", "CPW decagon, FR-4", "6 × 5 split rings + copper back", f"**{GAP} mm**",
                 f"directivity {TW['dir_peak_alone'][0]} → {TW['dir_peak_ms'][0]} (1–6 GHz)"],
            ],
            [1.45, 1.25, 1.35, 0.75, 1.2], highlight_last=True)
    c.table("Multi-port wideband antennas, and our stage 2 design.", "Multi-port wideband antennas",
            ["Work", "Band (GHz)", "Isolation (dB)", "ECC", "Ports", "Board (mm)", "Surface added"],
            [
                ["Yin et al. [@yin2021]", "3–20", "> 17", "< 0.08", "4 (90° apart)", "38 × 38", "none"],
                ["Wu et al. [@wu2022]", "3.1–13.1", "> 17", "< 0.02", "4 (90° apart)", "45 × 45", "none"],
                ["Zhang et al. [@zhang2022]", "2.9–10.86", "> 22", "< 0.01", "4 (90° apart)", "65 × 65", "none"],
                ["Ahmad et al. [@ahmad2022]", "3–11", "> 20", "< 0.02", "4 (90° apart)", "60 × 60", "none"],
                ["Hasan et al. [@hasan2022]", "3.08–7.75", "> 15.5", "< 0.004", "4 (90° apart)", "80 × 80",
                 "copper-backed split rings at 12 mm"],
                ["Alekya et al. [@alekya2026]", "2–12", "> 25", "-", "4 (hexagons)", "60 × 60", "split-ring AMC"],
                ["**Stage 2 (ours)**", "1.74–15 (break at 5.47–5.76)", "> 12.8 above 3.1 GHz", "≤ 0.040",
                 "2 (parallel)", "100 × 50", "patch grid at 3.4 mm"],
            ],
            [1.2, 0.9, 0.85, 0.6, 0.75, 0.65, 1.05], size=10.0, highlight_last=True)

    c.h2("2.7 Research Gap")
    c.p("From this reading we drew three points. First, the surfaces that raise the gain of a wideband antenna "
        "almost always sit 9 mm or more behind it [@algburi2022, hussain2023, hammache2024, hasan2022]; designs "
        "with a gap of a few millimetres over a band as wide as 2–15 GHz are rare in what we read. Second, the "
        "split-ring cell has been used behind a UWB monopole only with graded splits [@sen2017], and we found no "
        "comparison of a split-ring sheet with a plain metal plate at the same gap. Third, most wideband MIMO "
        "papers get their isolation from orthogonal elements, and the ones with a metasurface either cover a "
        "narrower band or use four orthogonal ports [@hasan2022, sufian2021, alekya2026].")
    c.p("We do not claim to be the first to put a metasurface near a wideband MIMO antenna; the papers above show "
        "that several groups have. What we set out to study is narrower: a CPW decagon with a surface only a few "
        "millimetres away, and, in the second stage, two parallel, co-polarised elements on a shared ground. The "
        "parallel layout is the hard case for isolation, so it shows clearly what the metasurface itself does.")


# ============================================================================= chapter 3
def ch_method(c: Ctx) -> None:
    lo, hi = TW["band_ghz"]
    c.chapter(3, "Design Methodology")
    c.h2("3.1 Design Flow")
    n = c.nf()
    c.p(f"Fig. {n} shows the steps in the order we did them. Steps 1 to 6 were finished before the mid-semester "
        "review. Step 7 came out of the questions at that review. Steps 8 to 10 are the second stage, and step 11, "
        "fabrication and measurement, is still to be done.")
    c.fig(FIGS / "endsem_design_flow.png", "Design flow of the project. Filled boxes are done in simulation; the "
          "dashed box is the remaining step.", "Design flow of the project", crop=(60, 60, 2340, 1000))

    c.h2("3.2 Substrate, Solver and Simulation Settings")
    c.p("Both stages use FR-4 with a relative permittivity of 4.3 and a loss tangent of 0.025, 1.6 mm thick, with "
        "copper on one face. FR-4 is lossy at these frequencies, but it is cheap and it is what we can get "
        "fabricated, so we kept it. Both antennas were modelled in CST Studio Suite 2019, and we used its "
        "frequency-domain solver throughout. The single antenna was run from 0 to 18 GHz with a waveguide port "
        "referenced to 50 Ω. For the MIMO antenna each element got its own port and the run covered 1–15 GHz; we "
        "then deleted the metasurface board, kept every other setting, and ran it again, so the only difference "
        "between the two runs is the metasurface.")
    c.p("Our computer was slow. A single run of the antenna with the metasurface took a long time, so we could "
        "not afford a joint optimisation of several parameters. We changed one parameter at a time and kept the "
        "rest fixed. The price of this, which we come back to in Chapter 4, is that a sweep only shows the best "
        "point along one line through the design space.")

    c.h2("3.3 Single Antenna Geometry")
    n = c.nf()
    c.p(f"The radiator is a regular decagon of circumradius R with a flat side facing the feed (Fig. {n}). Its "
        "centre is fixed 8 mm along the feed axis. The CPW has a 3.0 mm signal strip and 0.5 mm slots, and the two "
        "ground planes run from the bottom edge of the board up to a coordinate L_{g} on the feed axis. A more "
        "negative L_{g} means a shorter ground and a larger gap between the ground and the patch. Because the "
        "patch centre is fixed, this feed gap is p = (8 − R cos 18°) − L_{g} in millimetres, so it changes when "
        "either R or L_{g} changes. Appendix 1 lists all the dimensions.")
    c.fig_pair(FIGS / "cst_single_geometry.png", FIGS / "cst_initial_antenna.png",
               "Single antenna in CST: (a) front and back of the 50 × 50 mm board (back bare), and (b) the initial "
               "design with R = 15 mm and L_{g} = −20 mm, which leaves a long feed line between the ground and the "
               "patch.", "Single antenna geometry and the initial design",
               w1=3.55, w2=2.15, crop2=br.CROP_INITIAL_ANTENNA, s1="(a) Front and back", s2="(b) Initial design")

    c.h2("3.4 Initial Antenna")
    n = c.nf()
    c.p("We started with R = 15 mm and L_{g} = −20 mm. The feed gap is then 13.73 mm. The match was poor (Fig. "
        f"{n}): between 2 and 7.7 GHz the reflection coefficient stayed between about −2.3 and −7.5 dB, and above "
        "7.7 GHz it dipped below −10 dB only in a few narrow notches, the deepest about −45 dB at 8.56 GHz. With "
        "such a long bare feed line between the ground and the patch, the line itself becomes part of the "
        "radiator, and the transition from the CPW to the patch is not smooth.")
    c.fig(FIGS / "cst_initial_ground_s11.png", "Simulated S_{11} of the initial antenna (R = 15 mm, L_{g} = "
          "−20 mm), from CST. Horizontal axis: frequency, 0–18 GHz; vertical axis: S_{11} in dB.",
          "S11 of the initial antenna", crop=br.CROP_S11_BASELINE)

    c.h2("3.5 Parametric Study 1: Ground Position L_{g}")
    n = c.nf()
    c.p(f"We swept L_{{g}} from −20 to −7 mm in ten steps with R fixed at 15 mm (Fig. {n}). Our rule for the "
        "best curve was simple. It had to stay below −10 dB over all of 3.1–10.6 GHz, and among the curves that "
        "did, we took the one with the widest continuous band. Bringing the ground up towards the patch shortens "
        "the bare feed line and strengthens the coupling between the ground edge and the patch, and the low end "
        "of the band improved step by step. Only L_{g} = −7 mm kept the whole band below −10 dB, so we took it. "
        "The feed gap is then only 0.73 mm.")
    c.fig(FIGS / "cst_single_Lg_best.png", "S_{11} for L_{g} from −20 to −7 mm with R = 15 mm. The blue curve "
          "is L_{g} = −7 mm; the other values are grey. The jumps near 4.0 and 6.2 GHz in some grey curves are "
          "sampling artefacts of the solver's frequency sweep.", "S11 sweep over the ground position Lg",
          crop=br.CROP_LG_BEST)
    c.p("Some grey curves jump at about 4.0 and 6.2 GHz, and one of them even goes above 0 dB. A passive antenna "
        "cannot reflect more than it receives, so that curve is not physical. The jumps appear at the same "
        "frequencies in several curves, which points to the interpolated frequency sweep of the solver rather "
        "than to the antenna. We did not have time to re-run every case with more samples, so we only use the "
        "smooth final run for numbers.")

    c.h2("3.6 Parametric Study 2: Patch Size R")
    n = c.nf()
    c.p(f"With L_{{g}} = −7 mm fixed, we swept R from 4 to 15 mm in 13 steps (Fig. {n}). Every size gave a first "
        "dip somewhere near 2.3–2.7 GHz, but the small patches left most of 3–12 GHz between about −3 and −9 dB. "
        "As R grew, the dips moved closer together and the gaps between them filled in, and only R = 15 mm joined "
        "them into one band. We should be honest about what this sweep measured. Since the patch centre does not "
        "move, a bigger R also brings the lower edge of the patch closer to the ground: the feed gap falls from "
        "about 11.2 mm at R = 4 mm to 0.73 mm at R = 15 mm. So this was partly a second sweep of the feed gap.")
    c.fig(FIGS / "cst_single_R_best.png", "S_{11} for R from 4 to 15 mm with L_{g} = −7 mm. The brown curve is "
          "R = 15 mm; the other values are grey.", "S11 sweep over the patch radius R", crop=br.CROP_R_BEST)
    c.p("Both best values sit at the end of their sweep range. A larger R would not fit: at R = 15 mm the top of "
        "the patch is 2.7 mm from the board edge. A larger L_{g} would close the 0.73 mm gap altogether. So the "
        "values we chose are the best within what the 50 mm board allows, not a true optimum.")

    c.h2("3.7 Estimate of the Lower Band Edge")
    n = c.ne()
    c.p(f"To check that the simulated band edge is reasonable we used the estimate of Ray [@ray], given in ({n}). "
        "The planar patch is replaced by a cylindrical monopole of the same height l and the same area A.")
    c.eq("fl")
    c.p("Here l is the height of the patch, r = A/(2πl) is the radius of the equivalent cylinder, p is the feed "
        "gap, all in centimetres, and k is a correction for the substrate. For a regular decagon l = 2R cos 18° "
        "and A = 5R^{2} sin 36°. In the mid-semester work we used the free-space form, k = 1. For R = 15 mm and "
        "p = 0.73 mm this gives about 2.18 GHz, close to the simulated 2.16 GHz. That agreement is closer than such "
        "a rough formula deserves, so we treat it only as a sanity check. For the MIMO element (R = 13 mm, p = "
        "1.1 mm) we used k = 1.15 for FR-4, which gives l = 24.7 mm, A = 497 mm^{2}, r = 3.2 mm and f_{L} ≈ "
        "2.16 GHz.")

    c.h2("3.8 Split-Ring Metasurface: Unit Cell and Array")
    n = c.nf()
    c.p(f"For the first metasurface we chose the double split ring, following Sen et al. [@sen2017]. Each cell has "
        f"two concentric rings with their splits on opposite sides (Fig. {n}(a)). In our model the outer ring has "
        "a radius of 7.0–7.5 mm and the inner ring 5.0–5.5 mm, so each strip is 0.5 mm wide. The cells form a "
        "6 × 5 array on 1.6 mm FR-4, and the back of that board is fully covered with copper (Fig. "
        f"{c.nf(2)}). The copper back was a deliberate choice: a bare sheet of thin rings reflects weakly at the "
        "low end of the band, and we wanted the backward wave sent forward.")
    c.fig_pair(FIGS / "cst_metasurface_cell.png", FIGS / "cst_metasurface_top.png",
               "Split-ring metasurface in CST: (a) one double split-ring cell, and (b) the 6 × 5 array, top view.",
               "Split-ring unit cell and array", w1=2.4, w2=2.65)
    c.fig(FIGS / "cst_ms_array.png", "The two faces of the split-ring metasurface board: (a) front, with the "
          "6 × 5 cells, and (b) back, fully covered with copper.", "Front and back of the split-ring metasurface",
          width=5.4)
    c.p("We did not simulate the reflection phase of a single cell with periodic boundaries before the "
        "mid-semester review, and we have not done it since, because we moved to a different surface for the "
        "MIMO stage. This is a real gap in the stage 1 work. Without the cell's phase we can only judge the "
        "metasurface by what it does to the antenna.")

    c.h2("3.9 Choosing the Air Gap")
    n_fig = c.nf()
    c.p(f"We placed the metasurface {GAP} mm behind the antenna board (Fig. {n_fig}), which makes the whole stack "
        "about 5.2 mm thick. At this gap the round trip 2k_{0}h in (1) is only 15° at 3.1 GHz and 51° at 10.6 GHz. "
        "A plain metal plate at the same place would return the backward wave 165° out of step at 3.1 GHz and "
        "would mostly cancel the forward wave. Fig. "
        f"{c.nf(2)} plots this. The metal plate stays outside the ±90° window over all of 2–16 GHz and only "
        "enters it above about 18.7 GHz. So the reflection phase of the surface is what must make a gap this "
        "small work.")
    c.fig(FIGS / "fig_stackup.png", f"Side view of the stage 1 structure: antenna board, {GAP} mm air gap and the "
          "copper-backed split-ring metasurface (schematic, not to scale).", "Stack-up of the stage 1 structure",
          width=4.8, crop=br.CROP_STACKUP)
    c.fig(FIGS / "fig_gap_phase.png", f"Reflection phase a surface needs at a {GAP} mm gap (2k_{{0}}h, solid "
          "line), the ±90° window around it (shaded), and the 180° of a metal plate (dashed). Computed from (1), "
          "not simulated.", "Required reflection phase at the 2 mm gap", width=5.6)
    c.p("This ray picture leaves out the near field. At a few millimetres the metasurface is in the reactive near "
        "field of the monopole, so it also loads the antenna and changes its input impedance. That is why we "
        "simulated the full structure rather than relying on the phase argument.")

    c.h2("3.10 Checking the Gap with a Second Solver")
    c.p("At the mid-semester review the S_{11} with the metasurface showed narrow mismatch bands, and we were "
        "asked whether a different gap would remove them. Running a gap sweep in CST on our computer was too "
        "slow, so we built the same antenna and metasurface in openEMS, a free FDTD solver [@openems], and swept "
        "the gap there. The model used half the structure with a symmetry wall on the feed axis, an FR-4 model "
        "fitted to ε_{r} = 4.3 and tan δ = 0.025, and cells of 0.25 mm over the antenna. Before trusting it we "
        "compared it with CST for the antenna alone (Chapter 4). We then swept the gap from 3.9 to 40 mm, ran a "
        "control case with a plain copper-backed board and no rings, and computed the realised gain at one gap. "
        "The board size of the metasurface is not certain from our CST screenshot, so we also ran a smaller "
        "50 × 50 mm version. The results are in Section 4.5 and Appendix 2.")

    c.h2("3.11 Two-Port MIMO Antenna")
    n = c.nf()
    c.p("For the second stage we placed two decagonal monopoles side by side on one 100 × 50 mm FR-4 board, both "
        "fed from the same long edge (Figs. "
        f"{n} and {n + 1}). The circumradius is 13 mm, the feed strip about 3.0 mm and the slots about 0.25 mm, "
        "and the gap between each patch and its ground is about 1.1 mm. The two elements are parallel and have "
        "the same polarisation. The feed lines are about 50 mm apart; at 1.75 GHz "
        "that is just 0.29 λ_{0}. The inner ground planes of the two elements are connected, so both ports work "
        "against one common ground. We chose this layout on purpose. It is the simplest one to fabricate, and since "
        "there is no orthogonal placement and no decoupling structure, any change in isolation comes from the "
        "metasurface. Table A1.2 in Appendix 1 lists the dimensions.")
    c.fig(p2(P2_MODEL), "Assembled two-port antenna with the patch metasurface, seen from the metasurface side "
          "(CST model).", "Assembled two-port antenna with the metasurface", width=4.3)
    c.fig_pair(p2(P2_ANT), p2(P2_MS), "Front views of the stage 2 model in CST: (a) the two-port antenna board "
               "with its common ground, and (b) the 11 × 10 rectangular-patch metasurface.",
               "Front views of the MIMO antenna and the patch metasurface", w1=2.86, w2=2.86,
               s1="(a) Antenna board", s2="(b) Metasurface")

    c.h2("3.12 Rectangular-Patch Metasurface")
    c.p("The stage 2 surface is simpler. It is a grid of 110 rectangular copper patches, 11 in the long direction "
        "and 10 in the short one, printed on another FR-4 board with the same outline and thickness as the antenna "
        "board. Each patch measures about 8.1 × 4.1 mm and neighbouring patches are about 0.7 and 0.8 mm apart, "
        "giving cell periods of 8.8 and 4.9 mm. The two boards are parallel with 3.4 mm of air between them, and "
        "the patches face outwards, away from the antenna. There is no copper on the back of either board. In "
        "terms of wavelength the gap is 0.020 λ_{0} at 1.75 GHz and 0.12 λ_{0} at 10.6 GHz.")
    c.p("We changed the surface for two reasons that came out of stage 1 and the gap check. A copper-backed "
        "surface a few millimetres away shorted the low band of the monopole (Section 4.5), and a plain copper "
        "board did as well or better than the rings. Removing the copper back avoids the short. Patches are "
        "also easier to model than split rings. Luukkonen et al. treat such a grid, when the patches are much "
        "smaller than the wavelength, as a shunt capacitance whose size depends mostly on the gaps "
        "[@luukkonen2008]; this holds near the bottom of our band. We did "
        "not optimise the patch size or the gap in this stage. The model was run once with these values and once "
        "without the metasurface.")

    c.h2("3.13 MIMO Performance Metrics")
    n = c.ne()
    c.p(f"Apart from S_{{11}}, S_{{22}} and the isolation (−S_{{21}} in dB), we computed three diversity metrics "
        f"from the complex S-parameters exported from CST. The ECC follows ({n}) [@blanch2003], where the bar "
        "means the complex conjugate.")
    c.eq("ecc")
    c.p("From the ECC we took the apparent diversity gain as in (4) [@kildal2004], and from the full S-matrix the "
        "channel capacity loss as in (5) [@shin2003], where I is the 2 × 2 identity matrix and the superscript H "
        "means the conjugate transpose.")
    c.eq("dg")
    c.eq("ccl")
    c.p("The formula in (3) is exact only for an antenna with no loss, in surroundings where multipath arrives "
        "evenly from all directions. FR-4 is lossy, so the real "
        "correlation may be somewhat higher than (3) suggests [@hallbjorner2005, sharawi2017]. The far-field ECC "
        "[@vaughan1987] would settle this, and we have not computed it yet. For the radiation we used three CST "
        "quantities and kept them apart: directivity, which ignores all losses; gain, which includes the "
        "dielectric and conductor losses; and realised gain, which also includes the mismatch at the port.")


def _bar(base):
    """Overbar (complex conjugate) over a math expression."""
    acc = dh._m("bar")
    pr = dh._m("barPr")
    pos = dh._m("pos")
    pos.set(qn("m:val"), "top")
    pr.append(pos)
    acc.append(pr)
    e = dh._m("e")
    e.append(base)
    acc.append(e)
    return acc


# ============================================================================= chapter 4
def ch_results(c: Ctx) -> None:
    lo, hi = TW["band_ghz"]
    (l1, h1), (l2, h2) = TW["dir_ms_lower_ghz"]
    c.chapter(4, "Results and Discussion")
    c.p("This chapter gives the results in the order of the design flow: the single antenna, the single antenna "
        "with the split-ring metasurface, the air-gap check, and then the two-port antenna with and without the "
        "patch metasurface. All results are simulated.")

    c.h2("4.1 Optimised Single Antenna: Reflection Coefficient")
    n = c.nf()
    c.p(f"Fig. {n} shows S_{{11}} of the optimised antenna (R = 15 mm, L_{{g}} = −7 mm). It stays below −10 dB from "
        f"{lo:.2f} to {hi:.2f} GHz, which is 13.6 GHz wide. As a fractional bandwidth this is 151.7 %, from (6), "
        "and the band covers 3.1–10.6 GHz with about 0.9 GHz to spare at the bottom and about 5.1 GHz at the top.")
    c.eq("fbw")
    c.fig(FIGS / "cst_single_final_s11_bandwidth.png", f"Simulated S_{{11}} of the optimised single antenna "
          f"(R = 15 mm, L_{{g}} = −7 mm), with markers at the −10 dB edges, {lo:.2f} and {hi:.2f} GHz.",
          "S11 of the optimised single antenna", crop=br.CROP_S11_BANDWIDTH)
    n = c.nt()
    c.p(f"The curve has four clear dips, listed in Table {n}. The deepest is −32.65 dB at 2.73 GHz. Between the "
        "dips there are two places where the margin is thin: about −10.3 dB near 6.45 GHz and about −10.5 dB near "
        "12.2 GHz. These are the valleys where one resonance has faded and the next has not yet taken over. A "
        "small error in fabrication could push them above −10 dB, so we treat them as weak points.")
    c.table("Resonances of the optimised single antenna (CST markers).", "Resonances of the optimised antenna",
            ["Resonance", "Frequency (GHz)", "S_{11} (dB)"],
            [[str(k), f"{f:.2f}", f"{s:.2f}".replace("-", "−")] for k, (f, s) in enumerate(TW["resonances"], 1)],
            [1.5, 1.8, 1.8])

    c.h2("4.2 Gain of the Single Antenna")
    n = c.nf()
    c.p(f"Fig. {n} is the CST gain, the largest value over all directions at each frequency. It already includes "
        "the FR-4 and copper losses but not the mismatch. Read from the plot to about ±0.1 dB, it is about 1 dBi "
        "at 2 GHz, between about 2.9 and 4.9 dBi over 3.1–10.6 GHz, with the lowest value near 6.3 GHz and the "
        "highest near 8.5 GHz, and it peaks at about 5.1 dBi near 13.5 GHz. A two-sided printed monopole is "
        "expected to sit in this range. The low point near 6.3 GHz is close to the weak match at 6.45 GHz; we think "
        "the current pattern changes there, but we have not checked the surface currents.")
    c.fig(FIGS / "cst_single_final_gain_ieee.png", "Simulated gain (largest value over all directions) of the "
          "optimised single antenna against frequency, from CST.", "Gain of the optimised single antenna",
          crop=(8, 64, 2180, 950))

    c.h2("4.3 Single Antenna with the Split-Ring Metasurface: Match")
    n = c.nf()
    c.p(f"With the metasurface {GAP} mm behind it, S_{{11}} stays below −10 dB from about 2.0 GHz to 18 GHz, the "
        "end of the run, except in three narrow bands (Fig. "
        f"{n}): 3.0–3.4 GHz, where the worst value is about −6.6 dB near 3.14 GHz; 4.5–4.7 GHz, worst about "
        "−9.7 dB; and 5.1–5.6 GHz, worst about −8.8 dB near 5.34 GHz. The surface clearly loads the antenna. The "
        "bands are narrow, but they sit inside 3.1–10.6 GHz, so as it stands this design does not meet our first "
        "objective.")
    c.fig(FIGS / "cst_single_final_s11.png", "Simulated S_{11} of the single antenna alone (CST), for "
          "comparison with the next figure.", "S11 of the single antenna alone", crop=br.CROP_S11_SINGLE)
    c.fig(FIGS / "cst_single_ms_s11.png", f"Simulated S_{{11}} of the single antenna with the split-ring "
          f"metasurface {GAP} mm behind it (CST). The three mismatch bands lie between 3.0 and 5.6 GHz.",
          "S11 of the single antenna with the split-ring metasurface", crop=br.CROP_S11_SINGLE)

    c.h2("4.4 Directivity with and without the Split-Ring Metasurface")
    n = c.nf()
    c.p(f"Fig. {n} compares the directivity of the two cases. CST gave it as the largest directivity in the "
        "φ = 0° plane at each frequency, and the run with the metasurface only had far-field monitors from 1 to "
        "6 GHz, so the comparison is limited to that range. We read both curves off the CST plots with a "
        "digitising script, to about ±0.05 dB.")
    c.fig(FIGS / "fig_directivity_compare.png", "Largest directivity in the φ = 0° plane of the single antenna "
          f"alone and with the metasurface {GAP} mm behind it, redrawn from the CST plots. Shading shows which case "
          "is higher.", "Directivity with and without the split-ring metasurface", crop=br.CROP_DIRECTIVITY)
    c.p(f"The peak rises from {TW['dir_peak_alone'][0]} dBi near {TW['dir_peak_alone'][1]:g} GHz to "
        f"{TW['dir_peak_ms'][0]} dBi at {TW['dir_peak_ms'][1]} GHz. Over 2–6 GHz, where the antenna is matched, the "
        f"curve with the metasurface is higher on about {TW['dir_ms_higher_pct']} % of the frequencies, and the "
        f"mean of the dB values rises from {TW['dir_mean_2_6'][0]} to {TW['dir_mean_2_6'][1]} dBi. The antenna "
        f"alone is higher only near {l1}–{h1} GHz, by up to {TW['dir_worst_drop'][0]} dB at "
        f"{TW['dir_worst_drop'][1]} GHz, right next to the first mismatch band, and near {l2}–{h2} GHz.")
    c.p("We want to be careful with this result. Directivity is not gain: it leaves out the losses and the "
        "mismatch, and any reflector placed close behind the antenna will make it more one-sided, even a plain "
        "metal plate. So the figure shows that the copper-backed metasurface sends more of the radiated power "
        "forward, but it does not show that the metasurface beats a plate, and it says nothing about the band "
        "above 6 GHz. The realised gain over the whole band is the number that would settle it, and we did not "
        "get it from CST for this structure. The gap study in the next section answers part of the question.")

    c.h2("4.5 Air-Gap Study")
    n = c.nf()
    c.p(f"Fig. {n} compares the openEMS model of the antenna alone with the CST result. The two solvers agree on "
        "the shape and on where the resonances are. The lower −10 dB edge is 2.16 GHz in CST and 2.08–2.09 GHz in "
        "openEMS. They differ most between 11 and 13 GHz, where CST gives about −10.5 dB and openEMS between −7.5 "
        "and −8.9 dB. So the 0.5 dB margin CST shows there is not reliable, and that part of the band should be "
        "treated as marginal.")
    c.fig(SIM / "bare_validation.png", "S_{11} of the single antenna alone: CST (digitised) against two openEMS "
          "models, half model with a 100 Ω slot port and full model with a de-embedded CPW port.",
          "Antenna alone: openEMS against CST")
    n = c.nf()
    c.p(f"Fig. {n} shows the worst S_{{11}} over the band as the gap grows. At 3.9 mm, the gap of our CST model "
        "at the time, the low band is lost: S_{11} is −1.5 dB at 2 GHz and the antenna is unmatched from about 2.0 "
        "to 4.3 GHz. The match at 2 GHz improves slowly with the gap, and it jumps between 27.5 and 30 mm. At 30 mm "
        "the band starts at 1.9 GHz with −14.4 dB at 2.0 GHz; 32.5, 35 and 40 mm behave the same. No gap fixes "
        "11–13 GHz, because that weakness belongs to the antenna itself.")
    c.fig(SIM / "figures" / "gap_sweep_worst.png", "Worst S_{11} in the band against the air gap h (openEMS), "
          "for the split-ring metasurface over 2–15 GHz (solid) and 2–10.9 GHz (open circles), for a plain "
          "copper-backed board without rings, and for the antenna alone (dashed).",
          "Worst in-band S11 against the air gap")
    c.p("The control case is the most telling result. A plain copper-backed board without rings gives the same "
        "match as the rings at 30 mm (they differ by 0.76 dB rms over 2–15 GHz), and at 20 mm it is better than "
        "the rings: the plain board fails only at 2.00–2.08 GHz, while the rings fail at 2.00–2.26 and "
        "3.03–3.49 GHz. Close to the antenna the rings resonate in its near field and detune it. In other words, "
        "for matching our split-ring cell was at best neutral and at moderate gaps harmful, and the copper back did "
        "most of the work. The physical picture is image theory: a conductor a few millimetres behind a planar "
        "monopole carries an image current that nearly cancels the radiating current at low frequency, and the "
        "low band only returns when the copper is about a quarter wavelength away at the bottom of the band, which "
        "is about 33 mm at 2.26 GHz.")
    n = c.nf()
    c.p(f"Fig. {n} shows the realised gain at 30 mm. Straight out of the front of the board it rises at the bottom "
        "of the band, to 7.2 dBi at 2 GHz against 1.2 dBi for the antenna alone, but it has deep nulls near 5 GHz "
        "(−15.2 dBi) and 9 GHz (−12.2 dBi). These are where the copper is half a wavelength and one wavelength "
        "behind the radiator. The smaller 50 × 50 mm metasurface gave the same picture at small gaps: 3.9 and "
        "10 mm still lost 2–4 GHz.")
    c.fig(SIM / "figures" / "gain_bare_vs_h30.png", "Realised gain of the single antenna alone and with the "
          "split-ring metasurface at h = 30 mm (openEMS): (left) straight out of the front, away from the "
          "metasurface, and (right) towards the metasurface.", "Realised gain at a 30 mm gap")
    c.p("So the gap that fixes the match is not a thin design, and it does not raise the gain across the band. "
        "This was the main lesson of the first stage, and it is why the metasurface of the second stage has no "
        "copper back.")

    # ---------------------------------------------------------------- MIMO
    c.h2("4.6 Two-Port Antenna: Reflection Coefficients")
    n, t = c.nf(), c.nt()
    c.p(f"We plotted S_{{11}} and S_{{22}} ourselves from the Touchstone files that CST exported (Fig. {n}), and "
        f"read the band edges from the same data (Table {t}). Without the metasurface there is no break at all: "
        "both reflection coefficients stay at or under −10 dB from 1.80 GHz up to 15 GHz, where the run stops. "
        "Port 1's deepest dip in that case is −25.0 dB, at 2.36 GHz.")
    c.fig(FIGS / "endsem_mimo_s11_s22.png", "S_{11} (top) and S_{22} (bottom) of the two-port antenna, bare and "
          "with the patch metasurface, drawn from the CST Touchstone files. Dotted line: −10 dB.",
          "Reflection coefficients of the two-port antenna")
    c.table("Matching of the two ports, read from the Touchstone data (GHz unless marked).",
            "Matching of the two-port antenna",
            ["Quantity", "Bare antenna", "With patch metasurface"],
            [
                ["Port 1 at or under −10 dB", "1.80 to 15", "1.74 to 5.49, then 5.73 to 15"],
                ["Port 2 at or under −10 dB", "1.80 to 15", "1.74 to 5.47, then 5.76 to 15"],
                ["Worst value inside the break", "no break", "port 1: −9.7 dB; port 2: −9.5 dB"],
                ["Deepest dip", "port 1: −25.0 dB (2.36)", "10.67, port 1: −29.7 dB; port 2: −30.6 dB"],
            ],
            [1.9, 1.7, 2.4])
    c.p("So the patch surface pulls the lower edge down by 0.06 GHz and opens one break about 0.3 GHz wide near "
        "5.5–5.8 GHz, where the worst value is still within half a decibel of the limit. Next to the three gaps "
        "the split-ring surface caused in stage 1 this is a small price, and it fits the gap study: with no "
        "copper behind the patches, nothing shorts the low band. From here on, the matched range means the "
        "frequencies at which both ports are under −10 dB. One more remark: both lower edges, 1.80 and 1.74 GHz, "
        "come out 17–19 % below the estimate from (2), which was derived for a single monopole on its own.")

    c.h2("4.7 Isolation between the Ports")
    n, t = c.nf(), c.nt()
    c.p(f"Fig. {n} plots S_{{21}}. The two ports couple most strongly near the low edge of the band, with or "
        "without the metasurface. The worst value is −6.7 dB at 1.76 GHz with the metasurface and −7.7 dB at "
        "1.80 GHz without it, and S_{21} only drops under −10 dB above 2.44 GHz and 2.13 GHz respectively. At the "
        "bottom of the band, then, the metasurface costs us about 1 dB of isolation.")
    c.fig(FIGS / "endsem_mimo_s21.png", "Port-to-port transmission S_{21}, bare antenna and with the patch "
          "metasurface, drawn from the CST Touchstone files. Dotted line: −15 dB.", "Coupling between the two ports")
    c.p(f"Higher in frequency the picture reverses (Table {t}). From 4.5 GHz upward the worst isolation improves "
        "from 13.3 dB to 16.3 dB. We also averaged |S_{21}|^{2} in linear terms over each sub-band and converted "
        "the result to dB; this mean coupled power drops by 5.8 dB in 6–10.6 GHz and by 4.0 dB in 10.6–15 GHz, but "
        "hardly moves in 3.1–6 GHz. Counted over the matched range, frequencies with 15 dB or more of isolation "
        "go up from 73 % to 80 %, and those with 20 dB or more from 4 % to 57 %. The one stretch that does not "
        "benefit is 3.1–4.5 GHz, where the worst isolation is actually 0.5 dB lower with the metasurface "
        "(12.8 dB against 13.3 dB).")
    c.table("Port-to-port isolation, computed from the Touchstone data.", "Isolation of the two-port antenna",
            ["Quantity", "Bare antenna", "With patch metasurface"],
            [
                ["Strongest coupling, S_{21}", "−7.7 dB at 1.80 GHz", "−6.7 dB at 1.76 GHz"],
                ["Worst isolation, 3.1–15 GHz", "13.3 dB", "12.8 dB"],
                ["Worst isolation, 4.5–15 GHz", "13.3 dB", "16.3 dB"],
                ["Mean |S_{21}|^{2}, 3.1–6 GHz", "−15.7 dB", "−15.9 dB"],
                ["Mean |S_{21}|^{2}, 6–10.6 GHz", "−15.9 dB", "−21.8 dB"],
                ["Mean |S_{21}|^{2}, 10.6–15 GHz", "−16.7 dB", "−20.7 dB"],
                ["Share of matched range, isolation ≥ 15 dB", "73 %", "80 %"],
                ["Share of matched range, isolation ≥ 20 dB", "4 %", "57 %"],
            ],
            [2.7, 1.6, 1.7])
    c.p("We expected weak isolation at the bottom of the band from the layout alone. The two elements are "
        "parallel and co-polarised, they stand closer than λ_{0}/3 at the low edge, their grounds are joined, and "
        "there is no decoupling structure between them. Why the patch grid reduces the coupling higher up, we "
        "cannot yet say. We have not simulated how the patch array alone reflects and transmits a plane wave, and "
        "without that any mechanism we gave would only be a guess.")

    c.h2("4.8 Diversity Performance")
    n = c.nf()
    c.p(f"Fig. {n} shows the ECC from (3), plotted only where both ports are matched, on a log scale. It is "
        "highest right at the lower band edge, 0.040 with the metasurface and 0.037 for the bare antenna. Between "
        "3.1 and 10.6 GHz it never goes above 0.0065 (with) or 0.0077 (without), and in both cases 98 % of the "
        "matched frequencies have an ECC under 0.01. The limit usually quoted is 0.5 [@sharawi], so there is a lot "
        "of room. From (4), the diversity gain never falls below 9.8 dB. The capacity loss from (5) "
        "peaks at 0.93 bit/s/Hz for the bare antenna and at 1.11 bit/s/Hz once the metasurface is added, and 96 % (with) and 98 % "
        "(without) of the matched frequencies stay under 0.4 bit/s/Hz.")
    c.fig(FIGS / "endsem_mimo_ecc.png", "ECC of ports 1 and 2 from (3), shown only where both ports are matched, "
          "bare antenna and with the patch metasurface; computed from the CST Touchstone files. Dotted line: "
          "ECC = 0.5.", "Envelope correlation coefficient")
    c.p("The bare antenna is already this good, so the metasurface has nothing to improve here. And since (3) "
        "ignores loss (Section 3.13), the true values on FR-4 may be a little higher. A far-field ECC is still "
        "on our list.")

    c.h2("4.9 Radiation Patterns at 8 GHz")
    n, t = c.nf(), c.nt()
    c.p(f"Figs. {n} and {n + 1} are the CST directivity cuts in the φ = 90° plane at 8 GHz, one per port, for "
        f"the bare antenna and with the metasurface. Table {t} lists the main lobe of each. For the bare antenna "
        "a second lobe, almost as strong (about 2.7 dBi, read from the plot), points to θ ≈ 133° on the far side "
        "of the board. That is normal for printed monopoles with nothing behind them.")
    c.fig_pair(p2(P2_PAT_NO[0]), p2(P2_PAT_NO[1]), "Directivity cut (dBi) in the φ = 90° plane at 8 GHz for the "
               "bare antenna, from CST: (a) port 1 driven, (b) port 2 driven. Blue lines: main-lobe direction and "
               "the two half-power points.", "Directivity patterns at 8 GHz, bare antenna",
               w1=2.86, w2=2.86, s1="(a) Port 1", s2="(b) Port 2")
    c.fig_pair(p2(P2_PAT_MS[0]), p2(P2_PAT_MS[1]), "Directivity cut (dBi) in the φ = 90° plane at 8 GHz with the "
               "patch metasurface, from CST: (a) port 1 driven, (b) port 2 driven. Note the radial scale differs "
               "from the bare-antenna plots.", "Directivity patterns at 8 GHz with the metasurface",
               w1=2.86, w2=2.86, s1="(a) Port 1", s2="(b) Port 2")
    c.table("Main lobe of each port at 8 GHz, φ = 90° cut, from the CST plots. Values at θ = 0° with the metasurface are read from "
            "the plot, about ±0.5 dB.", "Main lobe at 8 GHz",
            ["Port, case", "Lobe at θ", "Peak (dBi)", "Half-power width", "At θ = 0° (dBi)"],
            [
                ["Port 1, bare", "52°", "2.77", "57.0°", "−2.59"],
                ["Port 2, bare", "52°", "2.88", "55.3°", "−2.42"],
                ["Port 1, with metasurface", "39°", "4.19", "42.5°", "about −5.6"],
                ["Port 2, with metasurface", "38°", "4.28", "42.6°", "about −4.9"],
            ],
            [1.9, 0.9, 0.95, 1.15, 1.1])
    c.p("With the metasurface the main lobe of each port is 1.4 dB stronger, 13–15° "
        "narrower and tilted 13–14° towards θ = 0°. Yet broadside itself, at θ = 0°, gets weaker by about 2.5–3 dB. The lobe that grows is "
        "on the side where the metasurface is. A reflector would do the opposite, so in this plane the patch grid "
        "is clearly not acting as a mirror; it reshapes the pattern in some other way.")

    c.h2("4.10 Directivity and Gain against Frequency")
    n, t = c.nf(), c.nt()
    c.p(f"Fig. {n} tracks, for port 1, the largest directivity in θ = 90°, which is the plane containing both "
        f"boards. Table {t} gives the change band by band, with values we read off the plots (accuracy about ±0.1 dB). The metasurface "
        "helps a little below 6 GHz, but over 6–10.6 GHz it costs 2.2 dB on average, and near 8.9 GHz as much as "
        "about 4.5 dB. The two curves bottom out around 3.1–3.3 GHz, at 0.1 dBi bare and 0.8 dBi with the "
        "metasurface, and they top out close to the upper band edge: 7.77 dBi at 13.8 GHz bare and 7.65 dBi at "
        "14.8 GHz with the metasurface.")
    c.fig(p2(P2_DIR_F), "Port 1: highest directivity (dBi) found in the θ = 90° plane at each frequency (GHz), "
          "from CST. Upper plot bare, lower plot with the metasurface; the two have different vertical scales.",
          "Directivity in the θ = 90° plane against frequency", width=5.3)
    c.p("At 8 GHz the curve reads 5.3 dBi for the bare antenna and 3.2 dBi with the metasurface. The bare-antenna "
        "figure is above the 2.77 dBi main lobe we found in the φ = 90° cut, which only means that at 8 GHz the "
        "strongest direction lies in neither of the two cuts. The two results are consistent.")
    n = c.nf()
    c.p(f"Figs. {n} and {n + 1} show realised gain and gain for port 1, each taken as the maximum over the whole "
        "sphere. Gain exceeds realised gain by just 0.2 dB on average above 3.1 GHz (0.6 dB at most), which is the "
        "small mismatch loss. Averaged over 3.1–15 GHz, the realised gain is 4.7 dBi for the bare antenna and "
        "5.8 dBi with the metasurface; the peaks are 5.7 dBi (9.8 GHz) and 7.5 dBi (12.3 GHz).")
    c.fig(p2(P2_RGAIN_F), "Port 1: realised gain (dBi), maximum over all directions, against frequency (GHz), "
          "from CST. Upper plot bare, lower plot with the metasurface; vertical scales differ.",
          "Realised gain against frequency", width=5.3)
    c.fig(p2(P2_GAIN_F), "Port 1: gain (dBi), maximum over all directions, against frequency (GHz), from CST. "
          "Upper plot bare, lower plot with the metasurface; vertical scales differ.",
          "Gain against frequency", width=5.3)
    c.p("The realised-gain improvement grows with frequency (Table "
        f"{t}). Above 3.1 GHz the metasurface curve is the higher one at 88 % of the frequencies, and where it "
        "falls behind, it does so by 0.8 dB at worst, around 9.0 GHz. At 8 GHz, for example, the realised gain is "
        "4.4 dBi bare and 6.8 dBi with the metasurface.")
    c.table("Average change caused by the patch metasurface, port 1 (read from the CST plots, about ±0.1 dB).",
            "Change in directivity and realised gain by band",
            ["Band (GHz)", "Highest directivity in θ = 90°", "Realised gain, maximum over all directions"],
            [["1.75–3.1", "+0.6 dB", "+0.3 dB"], ["3.1–6", "+0.9 dB", "+0.8 dB"],
             ["6–10.6", "−2.2 dB (down to about −4.5 dB near 8.9 GHz)", "+1.2 dB"],
             ["10.6–15", "−0.8 dB", "+1.3 dB"]],
            [1.3, 2.35, 2.35])
    c.p("These two columns do not agree over 6–10.6 GHz, and we have to point that out. The maximum over all "
        "directions goes up while the maximum in the plane of the boards goes down. Both can be true only if, "
        "with the metasurface, the strongest direction moves out of that plane. Our plots do not show where it "
        "goes; full 3D patterns at a few frequencies would. It is also the band where the coupling drops most, "
        "but our data cannot tell whether one causes the other or both share a cause.")

    c.h2("4.11 Comparison with Reported Work")
    c.p("Against the designs in Table 2 our two-port antenna is not the best on any single number. The antennas "
        "without a surface keep their ports more than 17 dB apart [@yin2021, wu2022, zhang2022, ahmad2022], mostly "
        "because their elements are orthogonal, while ours are parallel and reach only 12.8 dB in the worst place "
        "above 3.1 GHz. The designs with a copper-backed surface or an FSS report gains of about 8 to 10 dBi "
        "[@hasan2022, alekya2026, kumar2026], above our 7.5 dBi peak. The other works also do not always say "
        "which kind of gain they quote, and ours is simulated, so the comparison is only a rough guide. What our "
        "result adds is a clean comparison: the same antenna with and without the surface, a gap of only 3.4 mm, "
        "and a band from 1.74 to 15 GHz.")

    c.h2("4.12 Limitations")
    c.p("All results come from simulation, and only the stage 1 antenna alone was checked with a second solver. "
        "We have not fabricated or measured anything. For the two-port antenna the patterns are compared in one "
        "plane at one frequency only, the gain and realised gain only as the maximum over the sphere, "
        "and the directivity against frequency only in one plane. We have not computed the radiation efficiency "
        "or the far-field ECC, and we have not separated the effect of the patches from that of the FR-4 board "
        "that carries them. Some dimensions of the MIMO model are known only to about ±0.3 mm. For the split-ring "
        "surface of stage 1 we never simulated the unit-cell reflection phase, and the gain comparison in CST was "
        "directivity over 1–6 GHz only.")


# ============================================================================= chapters 5, 6
def ch_publications(c: Ctx) -> None:
    c.chapter(5, "Publications")
    c.p("Two papers have come out of this project so far.")
    c.h2("5.1 Paper 1 (Accepted)")
    c.p("Authors: the four of us (C. Boro, N. Baishya, A. Dam, Sanjana) with our guides S. Bhattacharya and "
        "U. Chakraborty. Title: “A compact tri-band CPW-fed "
        "octagonal monopole antenna loaded with a 4 × 4 square-patch metasurface,” accepted for publication "
        "[@boro_paper1].", align=WD_ALIGN_PARAGRAPH.LEFT)
    c.p("This paper is on a single CPW-fed octagonal monopole that works in three bands, loaded with a 4 × 4 "
        "metasurface of square patches. It is related to the main project in its feed, its substrate and the use "
        "of a patch metasurface, which we later scaled up for the MIMO antenna. The final paper is not part of "
        "our repository, so we do not repeat its numbers here.")
    c.h2("5.2 Paper 2 (Draft)")
    c.p("Authors: the four of us (C. Boro, N. Baishya, A. Dam, Sanjana) with our guides S. Bhattacharya and "
        "U. Chakraborty. Title: “A wideband two-port decagonal "
        "monopole MIMO antenna with a rectangular-patch metasurface: A simulation study,” manuscript in "
        "preparation [@boro_paper2].", align=WD_ALIGN_PARAGRAPH.LEFT)
    c.p("This paper reports the stage 2 work of Sections 3.11 to 3.13 and 4.6 to 4.12. The draft of 6 December "
        "2026 is complete and is being revised before submission.")


def ch_conclusion(c: Ctx) -> None:
    lo, hi = TW["band_ghz"]
    c.chapter(6, "Conclusions and Recommendations")
    c.h2("6.1 Conclusions")
    c.p(f"We designed a CPW-fed decagonal monopole on FR-4 that is matched from {lo:.2f} to {hi:.2f} GHz in "
        "simulation, by sweeping first the ground position and then the patch size. Both best values sit at the "
        "edge of what the 50 mm board allows. A copper-backed 6 × 5 split-ring metasurface 2 mm behind this "
        f"antenna raised the peak directivity from {TW['dir_peak_alone'][0]} to {TW['dir_peak_ms'][0]} dBi over "
        "1–6 GHz but opened three narrow mismatch bands. The gap study with a second solver explained this: a "
        "copper back a few millimetres behind a planar monopole shorts out its low band, a plain copper board does "
        "as well as the rings, and the match returns only at about 30 mm, where the broadside gain has deep nulls. "
        "This was a negative result, but an important one for us, because it changed the direction of the second "
        "stage.")
    c.p("In the second stage we put two parallel decagonal monopoles on one board and added an 11 × 10 "
        "rectangular-patch metasurface with no copper back, 3.4 mm away. The match is almost unchanged: both ports "
        "work from 1.74 to 15 GHz except 5.47–5.76 GHz, where they miss −10 dB by less than 0.5 dB. The worst "
        "isolation above 4.5 GHz goes from 13.3 to 16.3 dB, and over 6–10.6 GHz the average power leaking to the "
        "other port is 5.8 dB lower. At the bottom of the band the coupling gets about 1 dB worse, and between 3.1 and 4.5 GHz there is "
        "no improvement. The ECC stays at or below 0.040 in both cases. Over 3.1–15 GHz the "
        "realised gain, maximum over all directions, averages 5.8 dBi instead of 4.7 dBi and peaks at 7.5 dBi, but in the plane of the "
        "boards the directivity falls over 6–10.6 GHz, and in the φ = 90° plane at 8 GHz the stronger lobe is on "
        "the metasurface side. So the patch array does not work as a simple reflector. It changes the coupling "
        "and the pattern in ways we can measure but do not yet fully explain.")
    c.h2("6.2 Recommendations and Future Work")
    c.p("The most important next step is to fabricate the two-port antenna and the metasurface and measure them, "
        "with a vector network analyser for the S-parameters and in an anechoic chamber for the patterns and "
        "the gain. Simulation alone, with one solver, is not enough to stand behind the numbers in Chapter 4.")
    c.p("In simulation, we would first find how the patch array alone reflects and transmits a plane wave, using "
        "periodic boundaries, which should explain why the coupling falls at higher frequencies. We would also run "
        "the case with a bare FR-4 board at the same gap, to separate the patches from the board. The far-field "
        "ECC, the radiation efficiency and full 3D patterns at several frequencies are needed to settle the "
        "questions in Sections 4.8 and 4.10.")
    c.p("The weak isolation at the bottom of the band needs a fix in the antenna itself. A decoupling structure "
        "between the elements, such as a slot or a stub in the shared ground, or an orthogonal layout, could be "
        "tried; the papers in Chapter 2 show that both work. For the single antenna, the thin margin near 12 GHz "
        "should be improved in the feed before any surface is added. Finally, a CST optimiser run over several "
        "parameters at once, on a faster computer, would tell us how far our one-at-a-time values are from a "
        "real optimum.")


# ============================================================================= appendices
def appendices(c: Ctx) -> None:
    heading(c.doc, "APPENDIX 1: DESIGN DIMENSIONS", 1)
    c.heads.append((1, "APPENDIX 1: DESIGN DIMENSIONS"))
    c.toc_names["APPENDIX 1: DESIGN DIMENSIONS"] = "Appendix 1: Design Dimensions"
    c.p("Table A1.1 gives the dimensions of the stage 1 single antenna and its metasurface, and Table A1.2 those "
        "of the stage 2 two-port antenna and its metasurface. The stage 2 values marked approximate are known to "
        "about ±0.3 mm.")
    _app_table(c, "Table A1.1", "Dimensions of the stage 1 single antenna and split-ring metasurface.",
               ["Parameter", "Meaning", "Value"],
               [
                   ["Board", "FR-4, ε_{r} = 4.3, tan δ = 0.025", "50 × 50 × 1.6 mm, copper on the front only"],
                   ["R", "Circumradius of the decagon, centre at 8 mm on the feed axis", "15 mm"],
                   ["L_{g}", "Coordinate of the ground edge on the feed axis", "−7 mm (initial −20 mm)"],
                   ["p", "Gap between the patch and the ground", "0.73 mm (initial 13.73 mm)"],
                   ["W_{f}", "CPW signal strip width", "3.0 mm"],
                   ["g", "CPW slot width", "0.5 mm"],
                   ["Ground planes", "Each plane", "18 mm long, 23 mm wide"],
                   ["Margin", "Top of the patch to the board edge", "2.7 mm"],
                   ["Metasurface", "Double split rings, outer ring radius 7.0–7.5 mm, inner 5.0–5.5 mm",
                    "6 × 5 cells on 1.6 mm FR-4, copper back"],
                   ["h", "Air gap, antenna board to metasurface", f"{GAP} mm"],
               ], [1.1, 2.9, 2.0])
    _app_table(c, "Table A1.2", "Dimensions of the stage 2 two-port antenna and patch metasurface (mm).",
               ["Parameter", "Meaning", "Value"],
               [
                   ["R", "Decagon circumradius (both elements)", "13"],
                   ["W_{f}, g", "Feed strip; slot beside it (approx.)", "3.0; 0.25"],
                   ["L_{g}, W_{g}", "Each outer ground plane: length; width (approx.)", "20.5; 23.2"],
                   ["p", "Patch-to-ground gap (approx.)", "1.1"],
                   ["D", "Distance between the two feed lines (approx.)", "50"],
                   ["L_{b} × W_{b}", "Board outline", "100 × 50"],
                   ["h_{s}, t", "Antenna board; metasurface board thickness", "1.6; 1.6"],
                   ["P_{x} × P_{y}", "One copper patch (approx.)", "8.1 × 4.1"],
                   ["s_{x}, s_{y}", "Spacing between neighbouring patches (approx.)", "0.7; 0.8"],
                   ["a_{x}, a_{y}", "Cell period in x; in y", "8.8; 4.9"],
                   ["h", "Air between the boards", "3.4"],
               ], [1.1, 3.4, 1.5])
    heading(c.doc, "APPENDIX 2: AIR-GAP SWEEP DATA", 1)
    c.heads.append((1, "APPENDIX 2: AIR-GAP SWEEP DATA"))
    c.toc_names["APPENDIX 2: AIR-GAP SWEEP DATA"] = "Appendix 2: Air-Gap Sweep Data"
    c.p("These are the openEMS results behind Section 4.5, for the antenna with the copper-backed split-ring "
        "metasurface of about 100 × 100 mm. The gap h is the air between the back of the antenna board and the "
        "ring layer, so the distance from the antenna copper to the metasurface copper is h + 3.2 mm.")
    _app_table(c, "Table A2.1", "S_{11} of the single antenna with the split-ring metasurface against the gap "
               "(openEMS).", ["h (mm)", "S_{11} at 2.0 GHz (dB)", "Bands above −10 dB within 2–15 GHz (GHz)"],
               [
                   ["no metasurface", "−8.5", "2.00–2.07, 11.02–13.03"],
                   ["3.9", "−1.5", "2.00–3.29, 3.49–4.32, 10.65–12.25"],
                   ["10", "−3.3", "2.00–3.28, 3.42–4.08, 10.87–12.39"],
                   ["15", "−5.8", "2.00–2.30, 2.97–3.75, 11.08–13.12"],
                   ["20", "−5.9", "2.00–2.26, 3.03–3.49, 11.11–13.04"],
                   ["25", "−6.4", "2.00–2.19, 11.06–12.88"],
                   ["27.5", "−6.8", "2.00–2.15, 11.02–12.88"],
                   ["30", "−14.4", "11.04–12.98"],
                   ["32.5", "−15.2", "11.04–13.07"],
                   ["35", "−15.3", "11.02–12.85"],
                   ["40", "−14.3", "11.02–12.94"],
               ], [1.4, 1.6, 3.0])
    c.p("The control runs with a plain copper-backed board (no rings) failed only at 2.00–2.08 GHz and "
        "11.05–13.05 GHz at h = 20 mm, and at 11.01–13.10 GHz at h = 30 mm.")


def _app_table(c: Ctx, label: str, caption: str, header, rows, widths) -> None:
    par = c.doc.add_paragraph()
    par.alignment = dh.CENTER
    par.paragraph_format.keep_with_next = True
    par.paragraph_format.space_before, par.paragraph_format.space_after = Pt(8), Pt(3)
    dh.add_runs(par, f"**{label}.** " + nb(caption), CAP)
    dh.table(c.doc, header, [[nb(v) for v in r] for r in rows], widths, size=TAB, cite=c.cite)
    c.doc.paragraphs[-1].paragraph_format.space_after = Pt(6)
    c.tabs.append((label, caption.rstrip(".")))


# ============================================================================= assembly
def build(pages: dict | None = None) -> tuple[Path, Ctx, dict]:
    """pages: page labels found by a previous render (keys: ('h', text), ('f', n), ('t', n), 'total')."""
    pages = pages or {}
    doc = Document(str(dh.TEMPLATE))
    body = doc.element.body
    for el in list(body):
        if el.tag != qn("w:sectPr"):
            body.remove(el)
    sec0 = doc.sections[0]
    _set_margins(sec0)
    c = Ctx(doc, dh.Citer(lit.ref_text))
    for st in ("Heading 1", "Heading 2", "Heading 3"):
        try:
            s = doc.styles[st]
            s.font.color.rgb = RGBColor(0, 0, 0)
            s.font.name = dh.FONT
        except KeyError:
            pass

    # ---- front matter (section 1: roman numbers; the title page shows none)
    title_page(doc)
    declaration(doc)
    certificate(doc)
    acknowledgement(doc)
    abstract(doc, c)
    front_marks = {"DECLARATION", "CERTIFICATE", "ACKNOWLEDGEMENT", "ABSTRACT"}

    # Contents and lists: filled in after the body has been built (anchors now, content later)
    front_title(doc, "TABLE OF CONTENTS")
    toc_anchor = doc.paragraphs[-1]
    front_title(doc, "LIST OF FIGURES")
    lof_anchor = doc.paragraphs[-1]
    front_title(doc, "LIST OF TABLES")
    lot_anchor = doc.paragraphs[-1]
    timeline(doc, c)

    # ---- main matter (section 2: Page X of N)
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    _set_margins(sec1)
    ch_introduction(c)
    first = [p for p in doc.paragraphs if p.text.startswith("1. INTRODUCTION")][0]
    first.paragraph_format.page_break_before = False  # the section break already starts a page
    ch_literature(c)
    ch_method(c)
    ch_results(c)
    ch_publications(c)
    ch_conclusion(c)
    c.chapter(None, "References")
    dh.references(doc, c.cite, size=11)
    for par in doc.paragraphs[-len(c.cite.order):]:
        par.paragraph_format.space_after = Pt(4)
    appendices(c)

    # ---- contents lists, with page labels from the previous render
    def pg(key) -> str:
        return str(pages.get(key, "")) if pages else ""

    front_entries = [(1, t.title() if t != "ABSTRACT" else "Abstract", pg(("h", t))) for t in
                     ("DECLARATION", "CERTIFICATE", "ACKNOWLEDGEMENT", "ABSTRACT")]
    front_entries = [(1, "Declaration", pg(("h", "DECLARATION"))), (1, "Certificate", pg(("h", "CERTIFICATE"))),
                     (1, "Acknowledgement", pg(("h", "ACKNOWLEDGEMENT"))), (1, "Abstract", pg(("h", "ABSTRACT"))),
                     (1, "List of Figures", pg(("h", "LIST OF FIGURES"))),
                     (1, "List of Tables", pg(("h", "LIST OF TABLES"))), (1, "Timeline", pg(("h", "TIMELINE")))]
    body_entries = []
    for level, text in c.heads:
        if level <= 2:
            body_entries.append((level, c.toc_names.get(text, text.title()) if level == 1 else text,
                                 pg(("h", text))))
    toc = [(lv, txt, p) for lv, txt, p in front_entries + body_entries]
    with dh.placed_after(doc, toc_anchor._p):
        _list(doc, toc, bold_level1=True)
    with dh.placed_after(doc, lof_anchor._p):
        _list(doc, [(1, f"Fig. {n}. {s}", pg(("f", n))) for n, s in c.figs])
    tabs = [(1, f"Table {n}. {s}", pg(("t", n))) for n, s in c.tabs if isinstance(n, int)]
    tabs += [(1, f"{n}. {s}", pg(("t", n))) for n, s in c.tabs if not isinstance(n, int)]
    with dh.placed_after(doc, lot_anchor._p):
        _list(doc, tabs)

    # ---- headers, footers and page numbers (re-read: add_section moved the body sectPr to the new section)
    sec0, sec1 = doc.sections[0], doc.sections[1]
    sec0.different_first_page_header_footer = True
    _pg_num(sec0, "lowerRoman", 1)
    _header(sec0.header)
    _footer(sec0.footer, None)
    sec1.header.is_linked_to_previous = False
    sec1.footer.is_linked_to_previous = False
    sec1.different_first_page_header_footer = False
    _pg_num(sec1, None, 1)
    _header(sec1.header)
    _footer(sec1.footer, pages.get("total", 99))

    doc.core_properties.title = f"{TITLE}: End-Semester Report"
    doc.core_properties.author = ", ".join(n for n, _ in STUDENTS)
    doc.core_properties.last_modified_by = doc.core_properties.author
    doc.save(str(OUT))
    _ = front_marks
    return OUT, c, pages


def _list(doc, entries, bold_level1: bool = False) -> None:
    for level, text, page in entries:
        par = doc.add_paragraph()
        pf = par.paragraph_format
        pf.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, dh.WD_TAB_LEADER.DOTS)
        pf.left_indent = Inches(0.35 * (level - 1)) if level > 1 else Inches(0)
        pf.space_after, pf.line_spacing = Pt(3), 1.15
        dh.add_runs(par, text + ("\t" + page if page else "\t"), 11.5 if level == 1 else 11,
                    bold=True if (bold_level1 and level == 1) else None)


# ============================================================================= render + page lookup
def render(docx: Path) -> Path | None:
    return br.render_pdf(docx)


def _norm(s: str) -> str:
    s = re.sub(r"[_^]\{([^}]*)\}", r"\1", s)  # mini-markup sub/superscripts, as they print
    s = s.replace(" ", " ").replace("ﬁ", "fi").replace("ﬂ", "fl")
    return re.sub(r"\s+", " ", s).strip().lower()


def page_labels(pdf: Path, c: Ctx) -> dict:
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                                                         text=True).stdout).group(1))
    texts = [_norm(subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), str(pdf), "-"], capture_output=True,
                                  text=True).stdout) for k in range(1, n + 1)]
    main_start = next(k for k, t in enumerate(texts) if re.search(r"page 1 of \d+", t))
    total = n - main_start
    lab = {"total": total}

    def label(k: int) -> str:
        return str(k - main_start + 1) if k >= main_start else roman(k + 1)

    # front headings: the first page (after the title page) that starts with the title
    for t in ("DECLARATION", "CERTIFICATE", "ACKNOWLEDGEMENT", "ABSTRACT", "TABLE OF CONTENTS", "LIST OF FIGURES",
              "LIST OF TABLES", "TIMELINE"):
        for k in range(1, main_start):
            if _norm(t) in texts[k][:400]:
                lab[("h", t)] = label(k)
                break
    for level, text in c.heads:
        key = _norm(text)
        for k in range(main_start, n):
            if key in texts[k]:
                lab[("h", text)] = label(k)
                break
    for num, short in c.figs:
        pat = f"fig. {num}. "
        for k in range(main_start, n):
            if pat in texts[k]:
                lab[("f", num)] = label(k)
                break
    for num, short in c.tabs:
        pat = (f"table {num}. " if isinstance(num, int) else f"{_norm(num)}. ")
        for k in range(main_start, n):
            if pat in texts[k]:
                lab[("t", num)] = label(k)
                break
    return lab


if __name__ == "__main__":
    out, c, _ = build()
    pdf = render(out)
    if pdf is None:
        print(f"Generated {out.relative_to(ROOT)}; LibreOffice (soffice) not found, so no PDF and no page numbers")
        raise SystemExit
    labels = page_labels(pdf, c)
    out, c, _ = build(labels)
    pdf = render(out)
    labels2 = page_labels(pdf, c)
    changed = {k: (labels.get(k), v) for k, v in labels2.items() if labels.get(k) != v}
    if changed:  # the cached page numbers moved something: one more pass
        out, c, _ = build(labels2)
        pdf = render(out)
        labels2 = page_labels(pdf, c)
    missing = [k for k in [("h", t) for _, t in c.heads] + [("f", n) for n, _ in c.figs] if k not in labels2]
    print(f"Generated {out.relative_to(ROOT)}: {c.fig_n} figures, {c.tab_n} chapter tables, "
          f"{len(c.cite.order)} references")
    print(f"Rendered {pdf.relative_to(ROOT)}: {labels2['total']} numbered pages after the front matter")
    if missing:
        print("WARNING: no page found for", missing)
