"""Build the short end-semester DOCX and PDF using the repository inputs."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from docx import Document
from docx.document import Document as DocxDocument
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from docx_helpers import (
    CENTER, JUSTIFY, TEMPLATE, field, heading, image, para, seq_caption,
    style_run, table, toc_field, two_images,
)

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
MIDSEM = REPORT / "endsem_inputs/MidSem_Report_submitted.pdf"
PAPER = ROOT / "paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx"
OUT = REPORT / "EndSem_Report.docx"
TITLE = "Wideband MIMO Antenna with Metasurface"
STUDENTS = [
    ("Chanswarang Boro", "2314143"),
    ("Nishit Baishya", "2314088"),
    ("Anushka Dam", "2314115"),
    ("Sanjana", "2314060"),
]
GUIDES = [
    ("Dr. Ujjal Chakraborty", "Associate Professor, Department of ECE"),
    ("Mr. Sovan Bhattacharya", "PhD Scholar, Department of ECE"),
]
from team_text import TEAM_TEXT  # noqa: E402  (paragraphs the team rewrote in their own words)

USED: set[str] = set()

CHAPTERS = [
    (1, "Introduction", 1),
    (1, "Literature Review", 1),
    (1, "Methodology / Proposed Work", 2),
    (1, "Work Done Till Mid-Semester", 8),
    (1, "Challenges Encountered and Addressed", 8),
    (1, "Work Plan for Next Phase", 8),
    (1, "Expected Outcomes", 8),
    (1, "Phase II: Two-Port MIMO with Metasurface", 9),
    (1, "Summary of Results", 16),
    (1, "Conclusion", 16),
    (1, "Future Work", 17),
    (1, "References", 18),
]


def paragraph(doc: DocxDocument, text: str) -> None:
    text = TEAM_TEXT.get(text, text)
    USED.add(text)
    p = para(doc, text, size=12, space_after=8)
    p.paragraph_format.line_spacing = 1.18


def chapter(doc: DocxDocument, index: int, page_break: bool = True) -> None:
    p = heading(doc, CHAPTERS[index][1], page_break=page_break)
    p.paragraph_format.space_after = Pt(10)


def exhibit(doc: DocxDocument, path: Path, width: float, number: int, caption: str) -> None:
    image(doc, path, width)
    seq_caption(doc, "Fig.", number, caption)


def page_numbers(doc: DocxDocument, start: int, fmt: str) -> None:
    props = doc.sections[-1]._sectPr
    mark = props.find(qn("w:pgNumType"))
    if mark is None:
        mark = OxmlElement("w:pgNumType")
        props.insert_element_before(mark, "w:cols")
    mark.set(qn("w:fmt"), fmt)
    mark.set(qn("w:start"), str(start))


def front_matter(doc: DocxDocument, logo: Path) -> None:
    para(doc, "B. Tech. PROJECT REPORT (End-Semester Evaluation)", size=12, align=CENTER, space_after=18)
    para(doc, "WIDEBAND MIMO ANTENNA WITH\nMETASURFACE", size=22, align=CENTER,
         space_after=18).runs[0].bold = True
    para(doc, "**A Project Report**\n*submitted towards the degree of*\n"
         "*Bachelor of Technology in Electronics and Communication Engineering*",
         size=12, align=CENTER, space_after=25)
    logo_paragraph = image(doc, logo, 1.35)
    logo_paragraph.paragraph_format.space_before = Pt(0)
    logo_paragraph.paragraph_format.space_after = Pt(15)
    para(doc, "**Submitted by**", size=12, align=CENTER, space_after=6)
    for name, roll in STUDENTS:
        para(doc, f"**{name.upper()} ({roll})**", size=14, align=CENTER, space_after=6)
    para(doc, "*Under the guidance of*", size=12, align=CENTER, space_after=6).paragraph_format.space_before = Pt(12)
    for (name, role), suffix in zip(GUIDES, ("", " (CO-GUIDE)")):
        para(doc, f"**{name.upper()}{suffix}**\n{role}", size=12, align=CENTER, space_after=13)
    para(doc, "**DEPARTMENT OF ELECTRONICS AND COMMUNICATION ENGINEERING**\n"
         "**NATIONAL INSTITUTE OF TECHNOLOGY SILCHAR,**\n"
         "**SILCHAR, ASSAM (INDIA)-788010**\n**DECEMBER 2026**", size=11, align=CENTER)

    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.different_first_page_header_footer = False
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    page_numbers(doc, 2, "lowerRoman")
    header = section.header.paragraphs[0]
    tabs = header.paragraph_format.tab_stops
    tabs.add_tab_stop(Inches(3), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Inches(6), WD_TAB_ALIGNMENT.RIGHT)
    style_run(header.add_run("B. Tech. (ECE)\tPROJECT REPORT\t2026-27"), 10, True)
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    for key, value in (("val", "single"), ("sz", "4"), ("space", "3")):
        bottom.set(qn(f"w:{key}"), value)
    border.append(bottom)
    header._p.get_or_add_pPr().append(border)
    footer = section.footer.paragraphs[0]
    footer.alignment = CENTER
    style_run(footer.add_run("NATIONAL INSTITUTE OF TECHNOLOGY SILCHAR, ASSAM, INDIA\n"), 9)
    field(footer, "PAGE", "ii", 9)

    def front_title(title: str, annexure: str = "", new_page: bool = True) -> None:
        if annexure:
            label = para(doc, f"**{annexure}**", size=10, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=16)
            label.paragraph_format.page_break_before = new_page
        p = para(doc, f"**{title}**", size=16, align=CENTER, space_after=20)
        p.paragraph_format.page_break_before = new_page and not annexure

    front_title("DECLARATION", "Annexure-2", False)
    paragraph(doc, f"We declare that we carried out the project titled “{TITLE}”. We have not submitted "
              "this work towards any other degree, diploma or fellowship. We have cited the sources we "
              "used and identified the results obtained from our simulations.")
    signature = doc.add_table(rows=0, cols=3)
    for row in [("Name of the Student", "Roll No.", "Signature"), *[(name, roll, "_" * 23) for name, roll in STUDENTS]]:
        for cell, value in zip(signature.add_row().cells, row):
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(8)
            style_run(p.add_run(value), 11, row[0] == "Name of the Student")
    para(doc, "**Place**  Silchar\n**Date**", size=11, align=WD_ALIGN_PARAGRAPH.LEFT).paragraph_format.space_before = Pt(30)

    front_title("CERTIFICATE", "Annexure-3")
    names = ", ".join(f"{name} ({roll})" for name, roll in STUDENTS)
    paragraph(doc, f"We certify that {names} completed the project “{TITLE}” under our guidance at "
              "NIT Silchar as part of their B. Tech. (ECE) studies in the 2026-27 academic year.")
    for (name, role), label in zip(GUIDES, ("Supervisor", "Co-Supervisor")):
        p = para(doc, f"____________________________\n**Name and Signature of the {label}**\n{name}, {role}",
                 size=11, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=8)
        p.paragraph_format.space_before = Pt(54)
        para(doc, "**Place**  Silchar\n**Date**", size=11, align=WD_ALIGN_PARAGRAPH.LEFT)

    front_title("ACKNOWLEDGEMENT")
    paragraph(doc, "We thank Dr. Ujjal Chakraborty for guiding us through the project. His questions during "
              "the reviews helped us decide which simulation results needed a closer look.")
    paragraph(doc, "We thank Mr. Sovan Bhattacharya for working through the CST models with us and "
              "helping us read the simulation results. We are grateful to the ECE department for the facilities "
              "and to the review panels for their feedback. We also thank our families and friends for "
              "supporting us through both semesters.")
    para(doc, ", ".join(name for name, _ in STUDENTS), size=11, align=WD_ALIGN_PARAGRAPH.RIGHT)

    front_title("ABSTRACT")
    paragraph(doc, "In CST the tuned decagon achieved 151.7% fractional bandwidth. Its −10 dB band "
              "was 2.16–15.73 GHz, and S₁₁ reached −32.65 dB. With a 2 mm air gap, "
              "the split-ring metasurface raised the peak directivity in the φ = 0° cut from about "
              "3.7 to 8.8 dBi over the shared 2–6 GHz window.")
    paragraph(doc, "Our two-port MIMO design is still in progress. In its current CST model, the rectangular patch board put 57% of the "
              "common match above or at 20 dB isolation, up from 4%. Above 4.5 GHz, the weakest isolation "
              "reached 16.3 dB versus 13.3 dB without the board. With patches, both ports matched over "
              "1.74–5.47 GHz and again from 5.76 GHz to the 15 GHz sweep endpoint. Both configurations "
              "gave S-parameter ECC below 0.01 at 98% of their respective jointly matched frequencies. "
              "At 8 GHz, port 1 reached 4.19 dBi in the φ = 90° cut and its half-power beamwidth "
              "narrowed from 57.0° to 42.5°.")
    para(doc, "**Keywords**  Printed monopole, coplanar waveguide, wideband MIMO, patch array, port isolation",
         size=11, align=JUSTIFY)

    front_title("TABLE OF CONTENTS")
    for label, page in zip(("Declaration", "Certificate", "Acknowledgement", "Abstract"),
                           ("ii", "iii", "iv", "v")):
        p = para(doc, f"{label}\t{page}", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    toc_field(doc, r'TOC \o "1-1" \h', CHAPTERS)
    doc.add_section(WD_SECTION.NEW_PAGE)
    page_numbers(doc, 1, "decimal")


def single_antenna(doc: DocxDocument, media: Path) -> None:
    chapter(doc, 2)
    heading(doc, "1. Overall Workflow and Methodology", level=2)
    paragraph(doc, "Fig. 1 lists the steps in the order we took them. Steps 1 to 7 are complete: the bare "
              "monopole, the two sweeps, the split-ring metasurface and the air-gap check. Steps 8 to 10, the "
              "two-port MIMO antenna with the rectangular-patch metasurface, are still in progress. We have a "
              "working CST model and first results for them, and we are now refining the design. Step 11, "
              "fabrication and measurement, will follow once that design is fixed.")
    exhibit(doc, ROOT / "report/figures/endsem_design_flow.png", 5.9, 1,
            "Project design flow. Dark boxes are done, light boxes are in progress, the dashed box is not started.")
    heading(doc, "2. CST Microwave Studio Simulation Setup", level=2)
    paragraph(doc, "In CST Studio Suite 2019 we swept 0–18 GHz in the frequency domain and let the "
              "tetrahedral mesh adapt. A waveguide port drove the nominal 50 Ω coplanar waveguide (CPW). "
              "The FR-4 model used εr = 4.3 and tan δ = 0.025.")
    heading(doc, "3. Initial Antenna Design and Baseline S₁₁ Performance", level=2)
    paragraph(doc, "Our starting decagon had a 15 mm circumradius. With the ground edge at −20 mm, "
              "the 13.73 mm clearance left the reflection mostly between −3 and −8 dB, as Fig. 2 shows.")
    two_images(doc, media / "mid-002.png", media / "mid-003.png", width1=1.5, width2=4.1)
    seq_caption(doc, "Fig.", 2, "Initial CST geometry and baseline reflection from the submission.")

    heading(doc, "4. Parametric Optimization of Ground Patch Length (Lᵍ Sweep)", level=2)
    paragraph(doc, "We held the radius at 15 mm and advanced the ground edge from −20 to −7 mm. "
              "As the gap shrank to 0.73 mm, the first resonance shifted from 1.6 to 2.73 GHz. "
              "The −7 mm position gave the best match across the sweep (Fig. 3).")
    exhibit(doc, media / "mid-004.png", 5.9, 3, "Submitted ground-edge sweep.")
    heading(doc, "5. Parametric Optimization of Radiating Patch Radius (R Sweep)", level=2)
    paragraph(doc, "With the edge fixed, we tested radii from 4 to 15 mm. The smaller patches "
              "with radii of 4–8 mm put the modes above 6 GHz. At 15 mm the dips linked up into "
              "a broad matched band (Fig. 4).")
    exhibit(doc, media / "mid-005.png", 5.9, 4, "Submitted patch-radius sweep.")

    heading(doc, "6. Optimized Monopole Antenna Performance", level=2)
    paragraph(doc, "The bare antenna met the −10 dB limit from 2.16 to 15.73 GHz. At 2.73 GHz S₁₁ reached −32.65 dB, "
              "the deepest of four dips. The other dips were at 4.78 GHz, 9.23 GHz and 14.32 GHz. Fig. 5 shows "
              "the final layout and trace, and Table 2 records the settings we used.")
    two_images(doc, ROOT / "report/figures/single_geometry_dims.png", media / "mid-007.png", width1=2.4, width2=3.35)
    seq_caption(doc, "Fig.", 5, "Final single-port antenna with its dimensions and the CST S₁₁ result.")
    seq_caption(doc, "Table", 2, "Final dimensions of the single antenna.", above=True)
    table(doc, ["Feature", "Dimension (mm)"], [
        ["FR-4 board (length × width × thickness)", "50 × 50 × 1.6"],
        ["Patch circumradius, R", "15"],
        ["Ground-edge coordinate along the feed, Lg", "−7"],
        ["Patch-to-ground gap, p", "0.73"],
        ["Feed strip width, Wf", "3.0"],
        ["CPW slot width, g", "0.5"],
        ["Patch centre on the feed axis", "8"],
        ["Copper thickness", "0.035"],
    ], [4.1, 1.8], size=11)

    heading(doc, "7. Metasurface Design", level=2)
    paragraph(doc, "The 6 × 5 array sat on 1.6 mm FR-4 with no copper on its back. Each cell held two concentric rings. The inner radius ranged from 5 to 5.5 mm and the outer from 7 to 7.5 mm. "
              "The ring traces are 0.5 mm wide and each split is 2 mm (Fig. 6).")
    array = media / "mid-008.png"
    two_images(doc, array, array, width1=1.05, width2=1.45, crop1=(172, 190, 340, 356))
    seq_caption(doc, "Fig.", 6, "Submitted split-ring array and a detail of one cell.")


def split_rings(doc: DocxDocument, media: Path) -> None:
    heading(doc, "8. Antenna with Metasurface Integration", level=2, page_break=True)
    paragraph(doc, "The assembled CST model used a 2 mm air gap (Fig. 7). The loaded trace reached "
              "−29.195 dB at 4.0155 GHz, with three intervals above the −10 dB line between about "
              "3.0 and 5.6 GHz (Fig. 8). In a separate openEMS gap study, low-band matching was poor at 3.9 mm "
              "and improved near 30 mm.")
    exhibit(doc, media / "mid-009.png", 3.3, 7, "Submitted CST assembly with the 2 mm spacing.")
    exhibit(doc, media / "mid-010.png", 5.9, 8, "Submitted reflection trace with the split-ring board.")

    heading(doc, "9. Antenna with Metasurface Integration", level=2, page_break=True)
    paragraph(doc, "Within the common 2–6 GHz window, the strongest directivity in the φ = 0° cut "
              "was about 3.7 dBi near 4 GHz for the bare antenna. With the rings it peaked at about "
              "8.8 dBi near 5.9 GHz. Fig. 9 retains the original scales so the two peak frequencies "
              "can be seen separately.")
    image(doc, media / "mid-011.png", 5.9)
    exhibit(doc, media / "mid-012.png", 5.9, 9,
            "CST cut directivity for the bare antenna (top) and split-ring stack (bottom).")


def mimo(doc: DocxDocument, media: Path) -> None:
    chapter(doc, 7)
    heading(doc, "Two-Port Design", level=2)
    paragraph(doc, "We moved to two parallel CPW-fed decagons with a circumradius of 13 mm on a "
              "100 × 50 mm FR-4 board. This part of the work is still in progress, so the results in this "
              "chapter come from our current CST model and may change as we refine it. The feeds are about 50 mm apart. They enter from the "
              "same edge and the ground between them is shared. Fig. 10 shows the assembled model.")
    image(doc, media / "image9.png", 5.0)
    exhibit(doc, ROOT / "report/figures/mimo_stackup.png", 5.0, 10,
            "Two-port model: (top) CST view from the patch side, (bottom) side view with the metasurface in front of the antenna.")
    paragraph(doc, "We patterned the second FR-4 board with 11 × 10 copper rectangles, about "
              "8.1 mm long and 4.1 mm wide. Both boards are 1.6 mm thick, with a 3.4 mm air gap and the "
              "patches facing away from the antenna. Both rear faces are bare. The open gaps between patches give the sheet "
              "a capacitive response when the cells are electrically small [9]. We ran the same "
              "CST frequency-domain setup with the sheet in place and with its board removed.")
    paragraph(doc, "Fig. 11 gives the dimensions of the antenna board and the patch board, taken from our current CST model.")
    image(doc, ROOT / "report/figures/mimo_geometry_dims.png", 5.6)
    exhibit(doc, ROOT / "report/figures/metasurface_dims.png", 5.6, 11,
            "Dimensions of (top) the two-port antenna and (bottom) the rectangular-patch metasurface.")

    heading(doc, "Matching at the Two Ports", level=2, page_break=True)
    paragraph(doc, "We applied the −10 dB criterion to both ports together. Without the sheet, "
              "the matched band started at 1.80 GHz and continued to the end of the simulation "
              "at 15 GHz. Fig. 12 shows that the patch array extends the low end to 1.74 GHz, "
              "with a small break from 5.47 to 5.76 GHz.")
    exhibit(doc, media / "image12.png", 5.9, 12,
            "Reflection at port 1 (top) and port 2 (bottom) in the two configurations.")
    paragraph(doc, "Within the break, the curves reach −9.7 dB at port 1 and −9.5 dB at port 2. "
              "15 GHz is the end of the sweep, so the upper matching edge remains open.")

    heading(doc, "Isolation and Correlation", level=2, page_break=True)
    paragraph(doc, "The coupling curves cross over in Fig. 13. The patch board increases the "
              "strongest coupling near the lower band edge. Above 4.5 GHz the isolation stays at or above 16.3 dB "
              "with the patch board and 13.3 dB with the board removed. The improvement does not extend to the "
              "minimum isolation between 3.1 and 4.5 GHz.")
    exhibit(doc, media / "image13.png", 5.1, 13, "Transmission from port 1 to port 2 with the patch board on and off.")
    paragraph(doc, "We estimated the envelope correlation coefficient (ECC) from complex "
              "S-parameters [10]. Both curves in Fig. 14 peak near the lower edge. We used this estimate as a first check of diversity [11].")
    exhibit(doc, ROOT / "report/figures/ecc_continuous.png", 5.1, 14, "ECC estimated from the simulated S-parameters, from the lower band edge to 15 GHz.")

    heading(doc, "Radiation", level=2)
    paragraph(doc, "At 8 GHz in the φ = 90° cut, the strongest lobe of port 1 grew from 2.77 to "
              "4.19 dBi and narrowed from 57.0° to 42.5°. It moved from 52° to 39°. Along θ = 0°, the patched port gave about −5.6 dBi "
              "compared with −2.59 dBi for the bare board. The board-plane maximum at "
              "8 GHz fell from 5.3 to 3.2 dBi.")
    paragraph(doc, 'Fig. 15 shows two lobes of nearly equal strength on opposite sides of the antenna board. At 8 GHz in the φ = 90° plane, the strongest lobe peaks at θ = 52° for both ports. Port 1 reaches 2.77 dBi with a half-power beamwidth of 57.0°, while port 2 reaches 2.88 dBi with a beamwidth of 55.3°. The lobe on the other side peaks at about 2.7 dBi near θ = 133°. The similar peak levels show that the printed monopole radiates about equally toward both sides of the board in this cut.')
    two_images(doc, media / "image15.png", media / "image16.png", width=2.85)
    seq_caption(doc, "Fig.", 15, "Directivity pattern without the metasurface, φ = 90° plane at 8 GHz: (a) port 1, "
                "(b) port 2 excited. Radial axis in dBi; blue lines mark the main lobe and its half-power width.")
    paragraph(doc, 'Adding the metasurface makes the strongest lobe about 1.4 dB stronger and 13–15° narrower for both ports. In the same 8 GHz cut, the peak moves 13–14° toward θ = 0°. For port 1, it reaches 4.19 dBi at θ = 39°, with a half-power beamwidth of 42.5°. For port 2, it reaches 4.28 dBi at θ = 38°, with a beamwidth of 42.6°.')
    paragraph(doc, 'Although the peak moves closer to θ = 0°, directivity along θ = 0° itself falls from −2.59 to about −5.6 dBi for port 1 and from −2.42 to about −4.9 dBi for port 2. The peak levels on the two sides of the board now differ by about 1.5 dB, with the stronger lobe on the metasurface side. This is opposite to the pattern expected from a reflector in the φ = 90° cut at 8 GHz.')
    two_images(doc, media / "image17.png", media / "image18.png", width=2.85)
    seq_caption(doc, "Fig.", 16, "Directivity pattern with the metasurface, φ = 90° plane at 8 GHz: (a) port 1, "
                "(b) port 2 excited. The radial scale differs from Fig. 15.")
    paragraph(doc, 'Fig. 17 shows how the maximum directivity in the plane of the antenna board (θ = 90°) varies with frequency for port 1. The metasurface raises the in-plane maximum by an average of 0.6 dB over 1.75–3.1 GHz and 0.9 dB over 3.1–6 GHz. Above 6 GHz, it lowers the in-plane maximum by an average of 2.2 dB over 6–10.6 GHz and 0.8 dB over 10.6–15 GHz. At 8 GHz, the in-plane maximum is 3.2 dBi with the metasurface and 5.3 dBi without it. The largest reduction is about 4.5 dB near 8.9 GHz.')
    paragraph(doc, 'Both curves reach a minimum between 3.1 and 3.3 GHz, at about 0.8 dBi with the metasurface and 0.1 dBi without it. The highest value with the metasurface is 7.65 dBi at 14.8 GHz. Without it, the highest value is 7.77 dBi at 13.8 GHz. The directivity values were read from the plots to within about ±0.1 dB.')
    exhibit(doc, media / "image19.png", 4.6, 17, "Largest directivity in the θ = 90° plane (the plane of the boards) "
            "against frequency, port 1 excited: (top) without and (bottom) with the metasurface. The vertical scales differ.")

    heading(doc, "Dimensions and Comparison", level=2)
    paragraph(doc, 'Table 3 lists the dimensions of the two-port antenna board and the metasurface patch board as they appear in the current CST model. Several dimensions are approximate to within about ±0.3 mm because the geometry is still being refined.')
    seq_caption(doc, "Table", 3, "Dimensions of the two-port antenna and the metasurface (mm), from the current CST model.", above=True)
    table(doc, ["Symbol", "Meaning", "Value"], [
        ["R", "Circumradius of each decagon", "13"],
        ["Wf", "Feed line width", "3.0"],
        ["g", "CPW gap", "0.25"],
        ["Lg, Wg", "Length and width of an outer ground plane", "20.5, 23.2"],
        ["p", "Gap between patch and ground", "1.1"],
        ["D", "Spacing of the two feed lines", "50"],
        ["Lb, Wb", "Board length and width", "100, 50"],
        ["hs, t", "Thickness of the antenna and metasurface boards", "1.6, 1.6"],
        ["Px, Py", "Patch sides", "8.1, 4.1"],
        ["sx, sy", "Gaps between patches", "0.7, 0.8"],
        ["ax, ay", "Cell periods", "8.8, 4.9"],
        ["h", "Air gap between the boards", "3.4"],
    ], [1.0, 3.6, 1.3], size=10)
    para(doc, "Wf, g, Lg, Wg, p, D and the patch dimensions are approximate (about ±0.3 mm).", size=9, space_after=10)
    paragraph(doc, 'Most of the designs in Table 4 use four ports arranged at right angles, while the present design uses two parallel antenna elements. The designs in [4], [5], [12], and [13] achieve more than 17 dB of isolation without an added surface. The designs in [8], [14], and [15] use a copper-backed surface or a frequency-selective surface (FSS) and report gains of about 8–10 dBi.')
    paragraph(doc, 'The present design operates from 1.74 to 15 GHz, with isolation above 6.7 dB across the full band and above 12.8 dB above 3.1 GHz. Its envelope correlation coefficient (ECC) is 0.040 or lower. Isolation is weakest at the lower end of the band, where coupling between the parallel elements is a likely contributor. The next step is to test an orthogonal arrangement and evaluate decoupling methods for the lower part of the band.')
    seq_caption(doc, "Table", 4, "Comparison with reported multi-port UWB antennas.", above=True)
    table(doc, ["Ref.", "Ports; element", "Size (mm)", "Added surface; gap (mm)", "Band (GHz)", "Isolation (dB)", "ECC"], [
        ["[4]", "4; CPW monopoles, orthogonal", "38 × 38", "none", "3–20", "> 17", "< 0.08"],
        ["[5]", "4; microstrip monopoles, orthogonal", "45 × 45", "none", "3.1–13.1", "> 17", "< 0.02"],
        ["[12]", "4; CPW monopoles, orthogonal", "65 × 65", "none", "2.9–10.86", "> 22", "< 0.01"],
        ["[13]", "4; CPW monopoles, orthogonal", "60 × 60", "none", "3–11", "> 20", "< 0.02"],
        ["[8]", "4; microstrip patches, orthogonal", "80 × 80", "10 × 10 split rings, copper-backed; 12", "3.08–7.75", "> 15.5", "< 0.004"],
        ["[14]", "4; hexagonal monopoles", "60 × 60", "split-ring AMC, 80 × 80", "2–12", "> 25", "–"],
        ["[15]", "4; slotted octagonal monopoles", "45 × 45", "FSS", "3.6–19.2", "–", "–"],
        ["This work", "2; CPW decagons, parallel", "100 × 50", "11 × 10 rectangular patches; 3.4", "1.74–15*", "> 6.7 (> 12.8 above 3.1 GHz)", "≤ 0.040"],
    ], [0.55, 1.25, 0.65, 1.25, 0.75, 0.85, 0.6], size=8.5)
    para(doc, "* With a break from 5.47 to 5.76 GHz; 15 GHz is the end of the sweep. Simulated values only.", size=9, space_after=10)


def body(doc: DocxDocument, media: Path) -> None:
    chapter(doc, 0, False)
    heading(doc, "Background and Motivation", level=2)
    paragraph(doc, "A printed monopole can cover a wide band, but its radiation spreads across both "
              "sides of the board. A patterned layer can redirect some of that radiation. "
              "Putting several antennas on a board also brings the feeds close enough to interact. "
              "We used port matching, isolation and correlation to track that interaction [2].")
    heading(doc, "Problem Statement and Objectives", level=2)
    paragraph(doc, "Table 1 tracks the objectives from mid-semester, including the UWB target of 3.1–10.6 GHz [1].")
    seq_caption(doc, "Table", 1, "Objectives and what we achieved.", above=True)
    table(doc, ["Mid-semester objective", "What we achieved"], [
        ["Tune a CPW decagon for S₁₁ below −10 dB from 2.1 to 15 GHz.",
         "2.16–15.73 GHz at −10 dB (151.7% fractional bandwidth). The lower edge is 0.06 GHz above target."],
        ["Model an SRR unit cell and establish in-phase AMC reflection near resonance.",
         "Modelled the double-ring cells in a 6 × 5 array. The reflection phase needs a separate check."],
        ["Fit the 6 × 5 reflector across a thin 3.9 mm gap and raise forward gain while keeping the match.",
         "Used a 2 mm gap. Cut directivity peaks rose from about 3.7 to 8.8 dBi. Loaded matching had breaks."],
        ["Build a MIMO antenna with high isolation and low ECC.",
         "Simulated a parallel two-port board. Minimum isolation above 4.5 GHz reached 16.3 dB. Peak estimated ECC was 0.040."],
        ["Fabricate FR-4 prototypes and verify matching, isolation and radiation.",
         "Completed CST comparisons for one-port and two-port designs. Prototype measurements are pending."],
    ], [2.4, 3.5], size=10.5)

    chapter(doc, 1, False)
    paragraph(doc, "Ray [3] links the lower matched frequency to the radiator dimensions and feed "
              "clearance. That gave us a starting point for the two sweeps. Yin et al. [4] and Wu et al. [5] "
              "used orthogonal elements to limit coupling in printed multiport layouts.")
    paragraph(doc, "Sievenpiper et al. [6] used a patterned surface to change reflection phase. "
              "Sen et al. [7] used split rings with a wideband monopole. Hasan et al. [8] reported "
              "simulated realised gain rising from 5.4 to 8.3 dBi with backed rings across a 12 mm air gap.")
    heading(doc, "Research Gap", level=2)
    paragraph(doc, "The literature we reviewed at mid-semester generally left more space behind the "
              "monopole than our 2 mm CST stack. We wanted to see how much a thin assembly could "
              "redirect radiation and what that would do to the input match. In Phase II we asked "
              "how much a separate patch board could change coupling between parallel feeds.")
    single_antenna(doc, media)
    split_rings(doc, media)

    chapter(doc, 3)
    paragraph(doc, "By the mid-semester review we had tuned the bare antenna and run the loaded "
              "comparison. The 13.57 GHz bare span gave 151.7% fractional bandwidth against "
              "the 109% target.")
    chapter(doc, 4, False)
    paragraph(doc, "The coarse sweeps showed steps around 4.0 and 6.2 GHz. We refined the mesh "
              "for the later runs. The close reflector also changed the feed impedance, so we revisited "
              "the ground edge. Cell runs with Floquet ports helped us keep the full-array runs manageable.")
    chapter(doc, 5, False)
    paragraph(doc, "At the review we proposed moving to orthogonal elements and then making "
              "prototypes. For Phase II we first tested two parallel elements on a shared ground "
              "and switched from split rings to a rectangular-patch board.")
    chapter(doc, 6, False)
    paragraph(doc, "The review set out a thin reflector and a multiport design with isolation and correlation checks. "
              "It also proposed a metal-plate benchmark at equal spacing. "
              "The next section gives the results of the two-port study.")

    mimo(doc, media)
    chapter(doc, 8, False)
    seq_caption(doc, "Table", 5, "Main simulated results.", above=True)
    table(doc, ["Quantity", "Result"], [
        ["Bare monopole, −10 dB match", "2.16–15.73 GHz, 13.57 GHz span, 151.7% fractional bandwidth"],
        ["Deepest bare monopole S₁₁", "−32.65 dB at 2.73 GHz"],
        ["Split-ring peak directivity (φ = 0°, 2–6 GHz)", "About 3.7 → 8.8 dBi, at different frequencies"],
        ["Both ports matched", "Bare 1.80–15 GHz. Patched 1.74–5.47 GHz, then 5.76 GHz to the 15 GHz sweep endpoint."],
        ["Minimum isolation above 4.5 GHz", "13.3 → 16.3 dB"],
        ["Jointly matched frequencies with ≥20 dB isolation", "4% → 57%"],
        ["Peak estimated ECC", "0.037 → 0.040 overall. 0.0077 → 0.0065 in 3.1–10.6 GHz."],
        ["Port 1 at 8 GHz (φ = 90°)", "Peak 2.77 → 4.19 dBi. Half-power width 57.0° → 42.5°."],
    ], [2.4, 3.5], size=9)
    chapter(doc, 9, False)
    paragraph(doc, "We achieved 151.7% fractional bandwidth with the bare monopole and reached "
              "about 8.8 dBi peak cut directivity with the split rings. The two-port patch board "
              "raised the minimum isolation above 4.5 GHz to 16.3 dB. Our strongest isolation "
              "result was the increase from 4% to 57% of jointly matched frequencies at or above 20 dB. "
              "The two-port work is still in progress, and these are results from our current model.")
    chapter(doc, 10, False)
    paragraph(doc, "We are continuing the two-port MIMO work (steps 8 to 10 in Fig. 1). Next we will reduce the low-band coupling (peak S₂₁ moved from −7.7 to −6.7 dB) "
              "and close the loaded match gaps. We will also test a blank FR-4 control and a same-gap metal "
              "plate for the split rings. After that we will build prototypes and check efficiency, realised "
              "gain, and far-field ECC, since FR-4 loss can bias the S-parameter estimate.")


def bibliography(doc: DocxDocument) -> None:
    paper = Document(PAPER)
    entries = {}
    for p in paper.paragraphs:
        match = re.fullmatch(r"\[(\d+)\]\s*(.+)", p.text.strip())
        if match:
            entries[int(match[1])] = match[2]
    ordered = [entries[key] for key in (2, 1, 4, 5, 6, 10, 11, 12, 20, 21, 24, 7, 8, 16, 18)]
    chapter(doc, 11)
    for n, entry in enumerate(ordered, 1):
        p = para(doc, f"[{n}]\t{entry}", size=10.5, space_after=5)
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(0.35))
        p.paragraph_format.keep_together = True


def build(work: Path) -> None:
    subprocess.run(["pdfimages", "-png", str(MIDSEM), str(work / "mid")], check=True)
    with ZipFile(PAPER) as package:
        for number in (9, 12, 13, 14, 15, 16, 17, 18, 19):
            name = f"image{number}.png"
            (work / name).write_bytes(package.read(f"word/media/{name}"))

    doc = Document(TEMPLATE)
    doc.element.body.clear_content()
    doc.styles["Heading 1"].font.color.rgb = RGBColor.from_string("365F91")
    doc.styles["Heading 2"].font.color.rgb = RGBColor.from_string("4F81BD")
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Inches(1.25)
    section.top_margin, section.bottom_margin = Inches(0.94), Inches(0.84)
    section.header_distance = section.footer_distance = Inches(0.42)
    doc.core_properties.title = TITLE
    doc.core_properties.author = ", ".join(name for name, _ in STUDENTS)
    front_matter(doc, work / "mid-000.png")
    body(doc, work)
    bibliography(doc)
    doc.save(OUT)
    subprocess.run([
        "soffice", f"-env:UserInstallation={(work / 'profile').as_uri()}", "--headless",
        "--convert-to", "pdf", "--outdir", str(REPORT), str(OUT),
    ], check=True)


if __name__ == "__main__":
    with TemporaryDirectory(prefix="endsem-") as directory:
        build(Path(directory))
    missing = set(TEAM_TEXT.values()) - USED
    assert not missing, f"team text not placed: {missing}"
