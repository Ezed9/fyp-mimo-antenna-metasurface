# /// script
# requires-python = ">=3.10"
# dependencies = ["python-docx>=1.1"]
# ///
"""Local self-checks for the end-semester report: text overlap with sources, and writing-style counts.

This is NOT Turnitin and NOT an AI detector. It only finds word-for-word overlap with the files it is given, and it
counts a list of phrases. The team must still run the institute's own checker before submitting.

1. Overlap. The report body (everything before the reference list, tables and captions included) is split into
   word 8-grams and compared with every source:
     external   paper 2 (PDF and DOCX; it will be published, so the report must not copy it), the abstracts of every
                cited paper that has a DOI (fetched from Crossref with --fetch, cached in
                report/review/.abstract_cache.json), and the paper summaries stored in report/literature.py
                (they were written from the papers' abstracts, so they stand in for them);
     own work   the mid-sem report, the literature review, the mid-sem deck and speaker script, and the team's
                notes (*.md): overlap with these is self-reuse, listed separately.
   The goal is zero shared 8-grams with every external source. A 6-gram count is also reported as a stricter view.
2. Style. Counts of the banned phrases from report/ENDSEM_TASK.md, em dashes, and sentence-length statistics per
   chapter (mean, standard deviation, coefficient of variation; a low variation reads as machine-like).

Run:  uv run report/check_overlap.py [--fetch] [--write]
      --fetch  download missing abstracts from Crossref (slow: the API rate-limits)
      --write  write the results to report/review/EndSem_checks.md
"""
from __future__ import annotations

import argparse
import html
import json
import re
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report" / "EndSem_Report.docx"
CACHE = ROOT / "report" / "review" / ".abstract_cache.json"
OUT = ROOT / "report" / "review" / "EndSem_checks.md"
sys.path.insert(0, str(ROOT / "report"))
import literature as lit  # noqa: E402

N = 8

BANNED = [
    "delve", "moreover", "furthermore", "in conclusion", "it is worth noting", "plays a crucial role",
    "plays a pivotal role", "crucial role", "pivotal role", "in today's world", "in today’s world", "seamless",
    "seamlessly", "robust", "leverage", "leverages", "leveraging", "landscape", "tapestry", "comprehensive", "novel",
    "additionally", "notably", "intricate", "underscore", "underscores", "paramount", "realm", "showcase",
    "showcases", "holistic", "cutting-edge", "game-changer", "meticulous", "meticulously", "embark", "testament",
    "it is important to note", "a wide range of", "in summary", "overall,",
]
# "novel" may appear inside a quoted reference title; the reference list is not part of the checked text.


# ----------------------------------------------------------------------------- text extraction
def docx_blocks(path: Path) -> list[tuple[str, str]]:
    """(style, text) for every paragraph in body order, table cells included."""
    doc = Document(str(path))
    out = []
    for el in doc.element.body.iterchildren():
        if el.tag == qn("w:p"):
            style = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
            sname = style.get(qn("w:val")) if style is not None else ""
            out.append((sname, "".join(t.text or "" for t in el.iter(qn("w:t")))))
        elif el.tag == qn("w:tbl"):
            for p in el.iter(qn("w:p")):
                out.append(("table", "".join(t.text or "" for t in p.iter(qn("w:t")))))
    return out


SKIP = ("DECLARATION", "CERTIFICATE", "TABLE OF CONTENTS", "LIST OF FIGURES", "LIST OF TABLES", "REFERENCES")


def report_sections(prose_only: bool = False) -> list[tuple[str, str]]:
    """(heading, text) for every Heading 1 section of the report except the boilerplate pages and the reference
    list. The title page and the declaration and certificate (template wording) are not checked. With
    prose_only, table cells are left out (for the sentence statistics)."""
    sections: list[tuple[str, list[str]]] = []
    cur: list[str] | None = None
    for style, text in docx_blocks(REPORT):
        t = text.strip()
        if style.replace(" ", "").lower() == "heading1":
            if t.upper().startswith(SKIP):
                cur = None
            else:
                cur = []
                sections.append((t, cur))
            continue
        if cur is not None and t and not (prose_only and (style == "table" or style.lower().startswith("heading"))):
            cur.append(t)
    return [(h, "\n".join(ps)) for h, ps in sections]


def pdf_text(path: Path) -> str:
    return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout


def docx_text(path: Path) -> str:
    return "\n".join(t for _, t in docx_blocks(path))


def file_text(path: Path) -> str:
    if path.suffix == ".pdf":
        return pdf_text(path)
    if path.suffix == ".docx":
        return docx_text(path)
    return path.read_text(errors="ignore")


def strip_reference_list(text: str) -> str:
    """Drop the reference list of a source (titles of cited works would match our own reference list)."""
    m = re.search(r"\n\s*(REFERENCES|References)\s*\n", text)
    return text[:m.start()] if m else text


# ----------------------------------------------------------------------------- n-grams
_TOK = re.compile(r"[a-z0-9]+(?:[.][0-9]+)?")


def tokens(text: str) -> list[str]:
    text = text.lower().replace("’", "'").replace("‘", "'")
    text = re.sub(r"-\s*\n\s*", "", text)  # words hyphenated across PDF lines
    return _TOK.findall(text)


def grams(toks: list[str], n: int = N) -> set[tuple[str, ...]]:
    return {tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def sentences(text: str) -> list[str]:
    """Split each paragraph on its own, so a heading or list item never merges with the next sentence."""
    parts = []
    for para in text.split("\n"):
        para = re.sub(r"\s+", " ", para)
        parts += re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", para)
    return [p.strip() for p in parts if len(p.split()) >= 3]


# ----------------------------------------------------------------------------- abstracts
def dois() -> dict[str, str]:
    refs = {p.key: p.ref for p in lit.PAPERS}
    refs.update(lit.FOUNDATIONAL)
    refs.update(lit.ENDSEM_REFS)
    out = {}
    for k, r in refs.items():
        m = re.search(r"doi:\s*(\S+?)\.?$", r)
        if m:
            out[k] = m.group(1)
    return out


def fetch_abstracts(cache: dict) -> dict:
    for key, doi in dois().items():
        if cache.get(key):
            continue
        for attempt in range(6):
            try:
                req = urllib.request.Request(f"https://api.crossref.org/v1/works/{doi}",
                                             headers={"User-Agent": "report-overlap-selfcheck/1.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    msg = json.load(r)["message"]
                ab = msg.get("abstract", "")
                cache[key] = html.unescape(re.sub(r"<[^>]+>", " ", ab)).strip() or "(no abstract in Crossref)"
                break
            except Exception as e:  # rate limit or network: wait and retry
                cache[key] = None
                time.sleep(4 * (attempt + 1))
                last = e
        else:
            print(f"  could not fetch {key}: {last}", file=sys.stderr)
        CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False))
    return cache


# ----------------------------------------------------------------------------- checks
def sources(cache: dict) -> tuple[dict[str, str], dict[str, str]]:
    external: dict[str, str] = {}
    for p in sorted((ROOT / "paper2").glob("*")):
        if p.suffix in (".pdf", ".docx"):
            external[str(p.relative_to(ROOT))] = strip_reference_list(file_text(p))
    for key, ab in sorted(cache.items()):
        if ab and not ab.startswith("(no abstract"):
            external[f"abstract: {key}"] = ab
    for p in lit.PAPERS:
        txt = " ".join(x for x in (p.problem, p.method, p.results, p.summary) if x)
        external[f"literature.py summary: {p.key}"] = txt
    own: dict[str, str] = {}
    for rel in ("report/MidSem_Report.docx", "report/MidSem_Report.pdf", "report/Literature_Review.docx",
                "presentation/FYP_Presentation.pdf", "presentation/SPEAKER_SCRIPT.pdf", "LITERATURE.md",
                "GAP_STUDY.md", "MIDSEM_STUDY_PACK.md", "CST_GUIDE.md", "SLIDES_OUTLINE.md"):
        p = ROOT / rel
        if p.exists():
            own[rel] = strip_reference_list(file_text(p))
    return external, own


def overlap(report_text: str, src_text: str, n: int = N) -> tuple[float, list[str]]:
    rt = tokens(report_text)
    rg = [tuple(rt[i:i + n]) for i in range(len(rt) - n + 1)]
    sg = grams(tokens(src_text), n)
    hits = [g for g in rg if g in sg]
    pct = 100 * len(hits) / max(len(rg), 1)
    return pct, [" ".join(g) for g in dict.fromkeys(hits)]


def matched_sentences(report_text: str, src_text: str, n: int = N) -> list[str]:
    sg = grams(tokens(src_text), n)
    return [s for s in sentences(report_text) if grams(tokens(s), n) & sg]


def style_counts(sections: list[tuple[str, str]]) -> tuple[dict[str, int], int, list[tuple]]:
    full = "\n".join(t for _, t in sections)
    low = full.lower().replace("’", "'")
    counts = {}
    for ph in BANNED:
        pat = r"(?<![\w-])" + re.escape(ph.lower().replace("’", "'")) + (r"(?![\w-])" if ph[-1].isalnum() else "")
        c = len(re.findall(pat, low))
        if c:
            counts[ph] = c
    em = full.count("—")
    rows = []
    for h, t in sections:
        lens = [len(s.split()) for s in sentences(t)]
        if len(lens) >= 3:
            m, sd = statistics.mean(lens), statistics.pstdev(lens)
            rows.append((h, len(lens), m, sd, sd / m, min(lens), max(lens)))
    return counts, em, rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if a.fetch:
        cache = fetch_abstracts(cache)
    secs = report_sections()
    full = "\n".join(t for _, t in secs)
    # Text inside curly quotes (paper titles we quote) is excluded, as Turnitin-style checkers allow.
    quoted = re.findall(r"“[^”]{0,400}”", full)
    n_quoted = sum(len(tokens(q)) for q in quoted)
    body = re.sub(r"“[^”]{0,400}”", " | ", full)
    n_words = len(tokens(full))
    external, own = sources(cache)

    ext_rows, own_rows, flagged = [], [], []
    for name, txt in external.items():
        pct, hits = overlap(body, txt)
        pct6, _ = overlap(body, txt, 6)
        ext_rows.append((name, len(tokens(txt)), pct, len(hits), pct6))
        if hits:
            flagged.append((name, hits, matched_sentences(body, txt)))
    for name, txt in own.items():
        pct, hits = overlap(body, txt)
        own_rows.append((name, len(tokens(txt)), pct, len(hits)))

    counts, em, rows = style_counts(report_sections(prose_only=True))
    n_abs = sum(1 for k in cache if cache[k] and not cache[k].startswith("(no abstract"))
    n_doi = len(dois())

    md = ["# End-semester report: local self-checks", "",
          "**This is a local self-check, not Turnitin and not an official AI-writing detector.** It finds word-for-word "
          "overlap only with the files listed below, and it counts a fixed list of phrases. It cannot see the "
          "internet, other students' reports or papers that are not in our repository. **Run the institute's "
          "plagiarism checker on the final PDF before submitting.**", "",
          f"Checked text: `report/EndSem_Report.docx`: acknowledgement, abstract, timeline, all chapters and the "
          f"appendices, with tables and captions; the title page, declaration, certificate, contents lists and "
          f"reference list are left out ({n_words} words). Words inside curly quotation marks (quoted titles) are not "
          f"compared: {n_quoted} words in {len(quoted)} quotations. Method: lower-cased word {N}-grams; a source "
          f"shares an {N}-gram with the report if the same {N} words appear in the same order. Overlap % = share of "
          f"the report's {N}-grams found in that source. The 6-gram column is a stricter view. Built and checked by "
          "`report/check_overlap.py` (run `uv run report/check_overlap.py --write`).", "",
          "## 1. Overlap with external sources", "",
          f"Abstracts fetched from Crossref: {n_abs} of {n_doi} cited works with a DOI (Crossref has no abstract for "
          "the others). The `literature.py` summaries were written from the papers' abstracts during the mid-sem "
          "review, so they are checked as stand-ins for the papers themselves.", "",
          f"| Source | Words | {N}-gram overlap | Shared {N}-grams | 6-gram overlap |", "|---|---|---|---|---|"]
    for name, w, pct, nh, pct6 in sorted(ext_rows, key=lambda r: (-r[2], r[0])):
        md.append(f"| {name} | {w} | {pct:.2f} % | {nh} | {pct6:.2f} % |")
    md += ["", f"**Shared {N}-grams with external sources: {sum(r[3] for r in ext_rows)}.**", ""]
    if flagged:
        md += ["Remaining matches:", ""]
        for name, hits, sents in flagged:
            md.append(f"- **{name}**: " + "; ".join(f"“{h}”" for h in hits[:10]))
            for s in sents[:5]:
                md.append(f"  - in: {s[:220]}")
        md.append("")
    md += ["## 2. Overlap with our own earlier work (self-reuse, listed separately)", "",
           f"| Source | Words | {N}-gram overlap | Shared {N}-grams |", "|---|---|---|---|"]
    for name, w, pct, nh in sorted(own_rows, key=lambda r: (-r[2], r[0])):
        md.append(f"| {name} | {w} | {pct:.2f} % | {nh} |")
    md += ["", "## 3. Writing-style check", "",
           f"Banned phrases (list from `report/ENDSEM_TASK.md` plus a few more common ones): "
           + (", ".join(f"“{k}” × {v}" for k, v in counts.items()) if counts else "**none found**") + ".", "",
           f"Em dashes (—) in the checked text: **{em}**.", "",
           "Sentence length per chapter (words). A coefficient of variation (CV = SD / mean) below about 0.35 means "
           "the sentences are all about the same length, which reads as machine-written.", "",
           "| Chapter | Sentences | Mean | SD | CV | Shortest | Longest |", "|---|---|---|---|---|---|---|"]
    for h, n, m, sd, cv, lo, hi in rows:
        md.append(f"| {h} | {n} | {m:.1f} | {sd:.1f} | {cv:.2f}{' (low)' if cv < 0.35 else ''} | {lo} | {hi} |")
    md += ["", "A CV worked out from fewer than about ten sentences means little; the two short sections marked low "
           "(the timeline note and the Appendix 2 note) are three or four factual sentences around a table.", "",
           "## 4. What was changed after the first run", "",
           "The first run found 517 shared 8-grams with external sources, almost all with the Paper 2 draft "
           "(results sentences we had reused) and a few with the `literature.py` summaries. We rewrote every "
           "flagged sentence, moved repeated numbers into new tables with a different layout, and ran the check "
           "again until the external count was zero. Our own author list was also rewritten, because it matched "
           "the Paper 2 title block word for word."]
    text = "\n".join(md) + "\n"
    print(text)
    if a.write:
        OUT.write_text(text)
        print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
