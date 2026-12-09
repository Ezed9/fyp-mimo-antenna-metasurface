"""Check the short report against local PDF and Word sources."""
from collections.abc import Iterable, Iterator
from pathlib import Path
import re
from statistics import mean, pstdev
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
TARGET = REPORT / "EndSem_Report.docx"
SUBMITTED_MIDSEM = REPORT / "endsem_inputs/MidSem_Report_submitted.pdf"
OUTPUT = REPORT / "review/EndSem_checks.md"
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
GRAM_SIZE = 8
BANNED = (
    "delve", "moreover", "furthermore", "additionally", "in conclusion",
    "it is worth noting", "crucial", "pivotal", "notably", "seamless", "robust",
    "leverage", "landscape", "comprehensive", "novel", "showcase", "underscore", "ensure", "utilize",
)
NAME = re.compile(
    r"Chanswarang Boro|Nishit Baishya|Anushka Dam|Sanjana|Ujjal Chakraborty|Sovan Bhattacharya",
    re.IGNORECASE,
)
FIXED = re.compile(
    r"Wideband MIMO Antenna with Metasurface|National Institute of Technology Silchar"
    r"|Department of Electronics and Communication Engineering|envelope correlation coefficient"
    r"|Bachelor of Technology in Electronics and Communication Engineering",
    re.IGNORECASE,
)
CHAPTERS = {
    "Introduction", "Literature Review", "Methodology / Proposed Work",
    "Work Done Till Mid-Semester", "Challenges Encountered and Addressed",
    "Work Plan for Next Phase", "Expected Outcomes",
    "Phase II: Two-Port MIMO with Metasurface", "Publications",
    "Summary of Results", "Conclusion", "Future Work",
}
METHOD_HEADING = re.compile(r"^[1-9]\. [A-Z]")
CAPTION = re.compile(r"^(?:Fig\.|Table) \d+\.")
WORDS = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)


def xml_paragraphs(data: bytes) -> Iterator[str]:
    for paragraph in ET.fromstring(data).findall(".//w:p", NS):
        yield "".join(node.text or "" if node.tag == f"{{{NS['w']}}}t" else "\n"
                      for node in paragraph.iter()
                      if node.tag.rsplit("}", 1)[-1] in {"t", "br", "tab"})


def word_paragraphs(path: Path, source: bool = False) -> Iterator[str]:
    with ZipFile(path) as package:
        parts = ["word/document.xml"]
        if source:
            parts.extend(name for name in package.namelist()
                         if re.fullmatch(r"word/(?:header|footer)\d+\.xml", name))
        for part in parts:
            yield from xml_paragraphs(package.read(part))


def words(text: str) -> list[str]:
    return WORDS.findall(text.casefold())


def grams(text: str) -> Iterator[tuple[str, ...]]:
    tokens = words(text)
    for index in range(len(tokens) - GRAM_SIZE + 1):
        yield tuple(tokens[index:index + GRAM_SIZE])


def source_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return "\n".join(word_paragraphs(path, source=True))
    if path == SUBMITTED_MIDSEM:
        with TemporaryDirectory(prefix="endsem-ocr-") as directory:
            pages = Path(directory)
            subprocess.run(["pdftoppm", "-r", "300", "-png", str(path), str(pages / "page")], check=True)
            text = "\n".join(
                subprocess.run(["tesseract", "stdin", "stdout"], input=page.read_bytes(),
                               capture_output=True, check=True).stdout.decode("utf-8")
                for page in sorted(pages.glob("page-*.png"))
            )
        if not text.strip():
            raise ValueError(f"OCR produced no text for {path}")
        return text
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True,
                          text=True, encoding="utf-8", check=True).stdout
    return re.sub(r"(?<=\w)-[ \t]*\n[ \t]*(?=\w)", "", text)


def prose(paragraphs: Iterable[str]) -> Iterator[tuple[str, str]]:
    chapter = "Front matter"
    in_contents = False
    for paragraph in paragraphs:
        text = paragraph.strip()
        if text == "TABLE OF CONTENTS":
            in_contents = True
        if text in CHAPTERS:
            chapter = text
            in_contents = False
            continue
        if text == "References":
            break
        if text and not in_contents and not CAPTION.match(text) and not METHOD_HEADING.match(text):
            yield chapter, text


def report_grams(paragraphs: Iterable[str]) -> dict[tuple[str, ...], list[str]]:
    result: dict[tuple[str, ...], list[str]] = {}
    for paragraph in paragraphs:
        # An exemption is a boundary, so it cannot create a new phrase across the removed words.
        cleaned = FIXED.sub("\n", NAME.sub("\n", paragraph))
        for piece in cleaned.splitlines():
            for gram in grams(piece):
                result.setdefault(gram, []).append(paragraph)
    return result


def sentences(text: str) -> list[str]:
    text = re.sub(r"\b(?:Fig|Dr|Mr|B|Tech|et al)\.", lambda match: match[0][:-1], text)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n", text)
            if re.search(r"[.!?]$", s.strip()) and words(s)]


def source_paths() -> list[Path]:
    outputs = {TARGET, TARGET.with_suffix(".pdf")}
    return sorted(path for path in ROOT.rglob("*")
                  if path.suffix.lower() in {".pdf", ".docx"} and path.is_file()
                  and path not in outputs and ".git" not in path.relative_to(ROOT).parts)


def build_check() -> str:
    paragraphs = list(word_paragraphs(TARGET))
    sections = list(prose(paragraphs))
    target = report_grams(text for _, text in sections)
    lines = [
        "# End-semester report checks", "",
        "This is a local self-check. It is neither Turnitin nor an official AI detector.", "",
        "## Eight-word overlap", "",
        "Percentages use distinct eligible eight-word sequences in the report as the denominator. "
        "The check folds case and disregards punctuation. It compares sequences within individual "
        "report paragraphs against locally extracted source text. The bibliography, contents, "
        "retained numbered methodology headings, captions, names and specified fixed terms are exempt. Images are outside the text check.", "",
        "| Source | Shared sequences | Eligible report sequences | Overlap |",
        "| --- | ---: | ---: | ---: |",
    ]
    examples = []
    for path in source_paths():
        shared = target.keys() & set(grams(source_text(path)))
        label = path.relative_to(ROOT).as_posix()
        if path == SUBMITTED_MIDSEM:
            label += " (300 dpi OCR)"
        percent = 100 * len(shared) / len(target)
        lines.append(f"| `{label}` | {len(shared)} | {len(target)} | {percent:.2f}% |")
        for gram in sorted(shared):
            examples.append(f"- `{label}` · “{' '.join(gram)}” in “{target[gram][0]}”")
    if examples:
        lines.extend(["", "### Shared text to review", "", *examples])

    references_start = paragraphs.index("References")
    text = "\n".join(paragraphs[:references_start])
    lines.extend(["", "## Word and phrase counts", "",
                  "Counts cover report text, including captions and tables. Bibliographic entries are exempt.", "",
                  "| Term or pattern | Count |", "| --- | ---: |"])
    for term in BANNED:
        count = len(re.findall(rf"(?<!\w){re.escape(term)}(?!\w)", text, re.IGNORECASE))
        lines.append(f"| {term} | {count} |")
    contrast = len(re.findall(r"\bnot\s+only\b[^.!?]*\bbut\s+also\b", text, re.IGNORECASE))
    lines += [f"| Em dash | {text.count(chr(8212))} |",
              f"| not only … but also | {contrast} |",
              f"| Question marks | {text.count('?')} |", "",
              "Rhetorical questions were screened by checking question marks. Repeated three-item "
              "lists were reviewed in the prose, since a comma count cannot identify them reliably.", "",
              "## Sentence length", "",
              "Counts use complete punctuated sentences in prose. Spread is the population standard "
              "deviation in words, with the observed range shown separately.", "",
              "| Section | Sentences | Mean words | SD | Range |", "| --- | ---: | ---: | ---: | ---: |"]
    lengths: dict[str, list[int]] = {}
    for chapter, paragraph in sections:
        lengths.setdefault(chapter, []).extend(len(words(s)) for s in sentences(paragraph))
    for chapter, values in lengths.items():
        if values:
            lines.append(f"| {chapter} | {len(values)} | {mean(values):.1f} | "
                         f"{pstdev(values):.1f} | {min(values)}–{max(values)} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    OUTPUT.write_text(build_check(), encoding="utf-8")
    print(OUTPUT)
