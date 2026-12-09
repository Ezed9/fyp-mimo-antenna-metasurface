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
from PIL import Image

from docx_helpers import (
    CENTER, JUSTIFY, TEMPLATE, field, heading, image, para, seq_caption,
    style_run, table, toc_field, two_images,
)

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
FIGURES = ROOT / "figures"
LONG_REPORT = REPORT / "endsem_inputs/EndSem_Report_long_53p.pdf"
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
CHAPTERS = [
    (1, "1. Introduction", 1),
    (1, "2. Literature and Gap", 1),
    (1, "3. Single Antenna Design", 2),
    (1, "4. Split-Ring Metasurface", 4),
    (1, "5. Two-Port MIMO with Metasurface", 6),
    (1, "6. Publications", 9),
    (1, "7. Conclusion and Future Work", 9),
    (1, "References", 10),
]


def paragraph(doc: DocxDocument, text: str) -> None:
    p = para(doc, text, size=12, space_after=8)
    p.paragraph_format.line_spacing = 1.35


def chapter(doc: DocxDocument, index: int, page_break: bool = True) -> None:
    p = heading(doc, CHAPTERS[index][1].upper(), page_break=page_break)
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
    para(doc, "WIDEBAND MIMO ANTENNA WITH\nMETASURFACE", size=22, align=CENTER,
         space_after=18).runs[0].bold = True
    para(doc, "**A Project Report**\n*submitted towards the degree of*\n"
         "*Bachelor of Technology in Electronics and Communication Engineering*",
         size=12, align=CENTER, space_after=25)
    para(doc, "**Submitted by**", size=12, align=CENTER, space_after=6)
    for name, roll in STUDENTS:
        para(doc, f"**{name.upper()} ({roll})**", size=14, align=CENTER, space_after=6)
    para(doc, "*Under the guidance of*", size=12, align=CENTER, space_after=6).paragraph_format.space_before = Pt(12)
    for (name, role), suffix in zip(GUIDES, ("", " (CO-GUIDE)")):
        para(doc, f"**{name.upper()}{suffix}**\n{role}", size=12, align=CENTER, space_after=13)
    logo_paragraph = image(doc, logo, 1.35)
    logo_paragraph.paragraph_format.space_before = Pt(18)
    logo_paragraph.paragraph_format.space_after = Pt(20)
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
              "helping us prepare the papers. We are grateful to the ECE department for the facilities "
              "and to the review panels for their feedback. We also thank our families and friends for "
              "supporting us through both semesters.")
    para(doc, ", ".join(name for name, _ in STUDENTS), size=11, align=WD_ALIGN_PARAGRAPH.RIGHT)

    front_title("ABSTRACT")
    paragraph(doc, "We used CST simulations to study what happens when a patterned surface is brought near "
              "a wideband printed antenna. We began with one decagonal monopole and adjusted the feed region "
              "and the patch size. The bare antenna met the −10 dB limit from 2.16 to 15.73 GHz. With a "
              "copper-backed split-ring array across a 2 mm air gap, the peak directivity in the plane we "
              "checked went from 3.7 to 8.8 dBi. The array also introduced gaps in the match.")
    paragraph(doc, "We then evaluated two parallel monopoles on a common board. An 11 × 10 copper patch "
              "array placed across a 3.4 mm gap brought the common band edge down to 1.74 GHz. With the board removed, it was 1.80 GHz. "
              "Both ports met the matching limit up to the 15 GHz simulation endpoint outside the "
              "5.47–5.76 GHz gap. Above 4.5 GHz the weakest isolation was 16.3 dB with the array and 13.3 dB without it. "
              "The strongest coupling near the low end increased. The highest correlation "
              "estimated from the S-parameters was 0.040 with the array. We still need prototype data "
              "and a comparison of realised gain.")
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


def single_antenna(doc: DocxDocument) -> None:
    chapter(doc, 2)
    paragraph(doc, "Fig. 1 shows the decagon and its feed. The flat lower edge of the patch faces "
              "the coplanar waveguide (CPW). We printed the signal strip beside its two grounds, all on the front copper layer. We used FR-4 with εr = 4.3 and tan δ = 0.025. Table 1 "
              "gives the dimensions of the final model.")
    exhibit(doc, FIGURES / "cst_single_geometry.png", 5.9, 1, "Geometry of the single CPW-fed decagon.")
    seq_caption(doc, "Table", 1, "Final dimensions of the single antenna.", above=True)
    table(doc, ["Feature", "Dimension (mm)"], [
        ["FR-4 board (length × width × thickness)", "50 × 50 × 1.6"],
        ["Patch circumradius, R", "15"],
        ["Ground-edge coordinate along the feed, Lg", "−7"],
        ["Patch-to-ground gap, p", "0.73"],
        ["Feed strip width, Wf", "3.0"],
        ["CPW slot width, g", "0.5"],
        ["Each ground plane (length × width)", "18 × 23"],
        ["Clearance above the patch", "2.7"],
    ], [4.1, 1.8], size=11)

    heading(doc, "Ground Edge and Patch Radius", level=2, page_break=True)
    paragraph(doc, "We moved the ground edge from −20 to −7 mm with R held at 15 mm (Fig. 2a). "
              "Only the −7 mm setting met the matching limit throughout 3.1–10.6 GHz.")
    paragraph(doc, "We then held Lg at −7 mm and tried radii from 4 to 15 mm (Fig. 2b). The "
              "15 mm patch joined the separate dips into a continuous matched band, with a smaller "
              "feed gap because the patch centre stayed fixed.")
    for panel, name in [("(a) Ground-edge sweep", "Lg"), ("(b) Patch-radius sweep", "R")]:
        para(doc, panel, size=10, align=CENTER, keep_next=True)
        image(doc, FIGURES / f"cst_single_{name}_sweep.png", 5.9)
    seq_caption(doc, "Fig.", 2, "CST reflection sweeps used to select the final geometry.")

    heading(doc, "Final Input Match", level=2, page_break=True)
    paragraph(doc, "In the final CST run, the bare antenna stayed below −10 dB between 2.16 and "
              "15.73 GHz (Fig. 3). We used this run for the band edges because several trial curves "
              "in the ground sweep showed abrupt jumps from the solver sampling.")
    exhibit(doc, FIGURES / "cst_single_final_s11_markers.png", 5.9, 3,
            "S₁₁ of the tuned bare antenna with frequency markers.")


def split_rings(doc: DocxDocument) -> None:
    chapter(doc, 3, False)
    paragraph(doc, "Fig. 4 shows the double split-ring cell and its 6 × 5 arrangement. We used a "
              "1.6 mm FR-4 board with a continuous copper layer on its back. We left 2 mm of air "
              "between the boards to keep the stack thin.")
    two_images(doc, FIGURES / "cst_metasurface_cell.png", FIGURES / "cst_metasurface_top.png", width=2.25)
    seq_caption(doc, "Fig.", 4, "Split-ring surface in CST. (a) Unit cell. (b) Array.")

    heading(doc, "Directivity and Input Match", level=2, page_break=True)
    paragraph(doc, "We compared the largest directivity in the φ = 0° cut at each frequency (Fig. 5). "
              "The bare curve peaked at 3.7 dBi near 4 GHz. The curve with the split rings peaked "
              "at 8.8 dBi at 5.9 GHz. Across 2–6 GHz, the mean rose from 2.3 to 3.9 dBi, with "
              "some frequencies favouring the bare antenna.")
    exhibit(doc, FIGURES / "fig_directivity_compare.png", 5.9, 5,
            "Largest directivity in the φ = 0° cut, for the bare antenna and the 2 mm stack.")
    paragraph(doc, "The thin stack opened three mismatch intervals between 3.0 and 5.6 GHz. "
              "An openEMS check also showed poor low-band matching with copper close behind the "
              "antenna and recovery as the gap approached 30 mm. We did not make a directivity "
              "comparison against a plain copper plate at the same spacing.")


def mimo(doc: DocxDocument, media: Path) -> None:
    chapter(doc, 4)
    paragraph(doc, "We moved to two parallel CPW-fed decagons with a circumradius of 13 mm on a "
              "100 × 50 mm FR-4 board. The feeds are about 50 mm apart. They enter from the "
              "same edge and the ground between them is shared. Fig. 6 shows the assembled model.")
    exhibit(doc, media / "image9.png", 5.7, 6,
            "Two-port CST model viewed from the rectangular-patch side.")
    paragraph(doc, "We patterned the second FR-4 board with 11 × 10 copper rectangles, about "
              "8.1 mm long and 4.1 mm wide. Both boards are 1.6 mm thick, with a 3.4 mm air gap and the "
              "patches facing away from the antenna. The open gaps between patches give the sheet "
              "a capacitive response when the cells are electrically small [9]. We ran the same "
              "CST frequency-domain setup with the sheet in place and with its board removed.")

    heading(doc, "Matching at the Two Ports", level=2, page_break=True)
    paragraph(doc, "We applied the −10 dB criterion to both ports together. Without the sheet, "
              "the matched band started at 1.80 GHz and continued to the end of the simulation "
              "at 15 GHz. Fig. 7 shows that the patch array extends the low end to 1.74 GHz, "
              "with a small break from 5.47 to 5.76 GHz.")
    exhibit(doc, media / "image12.png", 5.9, 7,
            "Reflection at port 1 (top) and port 2 (bottom) in the two configurations.")
    paragraph(doc, "Within the break, the curves reach −9.7 dB at port 1 and −9.5 dB at port 2. "
              "15 GHz is the end of the sweep, so the upper matching edge remains open.")

    heading(doc, "Isolation and Correlation", level=2, page_break=True)
    paragraph(doc, "The coupling curves cross over in Fig. 8. The patch board increases the "
              "strongest coupling near the lower band edge. Above 4.5 GHz the isolation stays at or above 16.3 dB "
              "with the patch board and 13.3 dB with the board removed. The improvement does not extend to the "
              "minimum isolation between 3.1 and 4.5 GHz.")
    exhibit(doc, media / "image13.png", 5.9, 8, "Transmission from port 1 to port 2 with the patch board on and off.")
    paragraph(doc, "We estimated the envelope correlation coefficient (ECC) from complex "
              "S-parameters [10]. Both curves in Fig. 9 peak near the lower edge. Loss in FR-4 "
              "can make the S-parameter estimate optimistic, so we still need a far-field check [11].")
    exhibit(doc, media / "image14.png", 5.9, 9, "S-parameter estimate of ECC over the matched frequencies.")

    heading(doc, "With and Without the Patch Board", level=2, page_break=True)
    paragraph(doc, "Table 2 brings the matching and coupling results together. The patch array "
              "improves isolation over much of the band where both ports are matched. The two "
              "configurations give similar ECC estimates.")
    seq_caption(doc, "Table", 2, "Comparison using the latest two-port manuscript [13].", above=True)
    table(doc, ["Quantity", "Without patch board", "With patch board"], [
        ["Common matched band (GHz)", "1.80–15", "1.74–5.47 and 5.76–15"],
        ["Strongest low-band S₂₁ (dB)", "−7.7", "−6.7"],
        ["Minimum isolation above 4.5 GHz", "13.3 dB", "16.3 dB"],
        ["Matched frequencies with isolation ≥ 20 dB", "4%", "57%"],
        ["Peak ECC in the matched range", "0.037", "0.040"],
        ["Realised gain", "Pending evaluation", "Pending evaluation"],
    ], [2.8, 1.45, 1.65], size=10.5)
    paragraph(doc, "At 8 GHz, the strongest lobe of port 1 in the φ = 90° cut rises from 2.77 "
              "to 4.19 dBi in directivity. The current manuscript calls for evaluating realised "
              "gain and efficiency in both configurations. We therefore leave the gain comparison open.")


def body(doc: DocxDocument, media: Path) -> None:
    chapter(doc, 0, False)
    paragraph(doc, "Putting two wideband monopoles on the same board can save space, but the ports "
              "can couple strongly. A nearby patterned sheet also changes how a monopole radiates "
              "and can upset its input match. We wanted to see how much these effects varied with "
              "frequency before settling on a design.")
    paragraph(doc, "We tuned a single CPW-fed decagon to cover the 3.1–10.6 GHz ultra-wideband "
              "(UWB) range [1]. We then looked at its radiation with a split-ring surface and "
              "ran a separate comparison of a two-port board with and without a rectangular-patch "
              "array. For the two-port study, we followed the matching and diversity measures "
              "used for printed MIMO antennas [2].")
    chapter(doc, 1, False)
    paragraph(doc, "Ray [3] relates the low band edge of a printed monopole to its size and "
              "feed gap. That guided our first tuning runs. In multiport arrays, Yin et al. [4] "
              "and Wu et al. [5] used perpendicular elements to reduce coupling.")
    paragraph(doc, "Sievenpiper et al. [6] showed how a patterned surface can change the phase "
              "of a reflected field. Sen et al. [7] applied split rings behind a wideband monopole, "
              "and Hasan et al. [8] used a backed split-ring surface to improve radiation from "
              "a multiport array.")
    paragraph(doc, "These studies led us to a different comparison. We kept the two feeds parallel "
              "on a shared ground and removed only the unbacked patch board between runs. This "
              "let us see where the added board helped the isolation and where it hurt it.")
    single_antenna(doc)
    split_rings(doc)
    mimo(doc, media)
    chapter(doc, 5, False)
    paragraph(doc, "Paper 1 was accepted for publication [12]. It covers a tri-band octagonal "
              "monopole paired with a square-patch surface. Paper 2 is our draft on the "
              "parallel decagonal pair and the rectangular patch board [13].")
    chapter(doc, 6, False)
    paragraph(doc, "We got a continuous wide match from the tuned single antenna. The split-ring "
              "stack made the peak in the selected radiation cut stronger, with a cost in matching. "
              "On the two-port board the patch array helped higher-frequency isolation. The "
              "coupling near the lower edge remains the main issue.")
    paragraph(doc, "Next we would try a low-band decoupling change and a run with an unpatterned "
              "FR-4 sheet to isolate the effect of the copper patches. We also want to compare "
              "full radiation patterns, realised gain and far-field ECC, then build prototypes "
              "and measure the port responses and radiation.")


def bibliography(doc: DocxDocument) -> None:
    paper = Document(PAPER)
    entries = {}
    for p in paper.paragraphs:
        match = re.fullmatch(r"\[(\d+)\]\s*(.+)", p.text.strip())
        if match:
            entries[int(match[1])] = match[2]
    ordered = [entries[key] for key in (2, 1, 4, 5, 6, 10, 11, 12, 20, 21, 24, 19)]
    ordered.append("C. Boro, N. Baishya, A. Dam, Sanjana, S. Bhattacharya, and U. Chakraborty, "
                   "“" + paper.paragraphs[0].text.strip() + ",” manuscript in preparation.")
    chapter(doc, 7)
    for n, entry in enumerate(ordered, 1):
        p = para(doc, f"[{n}]\t{entry}", size=10.5, space_after=5)
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(0.35))
        p.paragraph_format.keep_together = True


def build(work: Path) -> None:
    prefix = work / "cover"
    subprocess.run(["pdfimages", "-f", "1", "-l", "1", "-png", str(LONG_REPORT), str(prefix)], check=True)
    logo = work / "logo.png"
    with Image.open(work / "cover-000.png") as rgb, Image.open(work / "cover-001.png") as mask:
        rgb.putalpha(mask)
        rgb.save(logo)
    with ZipFile(PAPER) as package:
        for number in (9, 12, 13, 14):
            name = f"image{number}.png"
            (work / name).write_bytes(package.read(f"word/media/{name}"))

    doc = Document(TEMPLATE)
    doc.element.body.clear_content()
    for name in ("Heading 1", "Heading 2"):
        doc.styles[name].font.color.rgb = RGBColor(0, 0, 0)
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Inches(1.25)
    section.top_margin, section.bottom_margin = Inches(0.94), Inches(0.84)
    section.header_distance = section.footer_distance = Inches(0.42)
    doc.core_properties.title = TITLE
    doc.core_properties.author = ", ".join(name for name, _ in STUDENTS)
    front_matter(doc, logo)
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
