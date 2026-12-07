# Task: build the End-Semester FYP report

Project: "Wideband MIMO Antenna with Metasurface", B.Tech 7th Sem 2026-27, Dept. of ECE, NIT Silchar.
Team: Chanswarang Boro (2314143), Nishit Baishya (2314088), Anushka Dam (2314115), Sanjana (2314060).
Supervisor: Dr. Ujjal Chakraborty, Associate Professor. Co-guide: Mr. Sovan Bhattacharya, PhD Scholar.

## What to make
1. `report/build_endsem_report.py` that writes `report/EndSem_Report.docx`, reusing `report/docx_helpers.py`,
   `report/literature.py` and the structure of `report/build_report.py` (the mid-sem report builder) and the
   college template `report/UG_Project_Report_Template.docx`. Then export a PDF next to it
   (`soffice --headless --convert-to pdf` if LibreOffice is installed; otherwise say so).
2. The end-sem report extends the mid-sem one (`report/MidSem_Report.docx`, its review notes in `report/review/`)
   with the work done since. Read these first for the facts: `MIDSEM_STUDY_PACK.md`, `GAP_STUDY.md`,
   `LITERATURE.md`, `CST_GUIDE.md`, `analysis/`, `figures/`, `exports/`, and `paper2/` (the two-port decagonal
   MIMO + rectangular-patch metasurface paper draft `Paper2_Decagonal_MIMO_PatchMetasurface.docx`).
   Paper 1 (tri-band octagonal monopole + 4x4 patch metasurface) is accepted; mention it as an outcome.
3. Suggested chapters: Abstract; Introduction and motivation; Literature review and research gap; Design
   methodology (single antenna, parametric study Lg then R, MIMO layout, metasurface unit cell and array,
   air gap); Results (S11/bandwidth, directivity/gain with vs without metasurface, MIMO results from paper 2:
   S-parameters, isolation, ECC/DG if available in the paper); Publications; Conclusion and future work;
   References. Use the existing figures in `figures/` and `paper2/`, big and well formatted, each with a
   numbered caption and referred to in the text.
4. Do not invent numbers. Every value must come from the repo files. If a value is missing, leave it out.

## Writing style (must read like the students wrote it)
- Plain, direct student-engineer English, first person plural ("we simulated..."). Mix short and long sentences.
- Avoid stock AI phrasing: no "delve", "moreover", "furthermore", "in conclusion", "it is worth noting",
  "plays a crucial/pivotal role", "in today's world", "seamless", "robust", "leverage", "landscape", "tapestry",
  "comprehensive", "novel" (unless quoting), no em dashes, no bullet lists inside running prose, no
  three-item rhetorical lists everywhere.
- Explain the reasoning behind choices the way the team actually did (one parameter at a time, widest
  -10 dB coverage of 3.1-10.6 GHz as "best", slow PC so few sweeps, etc.).
- All literature discussion must be paraphrased in our own words and cited [n]. No sentence copied from any paper.

## Checks (write results to `report/review/EndSem_checks.md`)
1. Plagiarism self-check: write `report/check_overlap.py` that extracts the report text and computes 8-word
   n-gram overlap against every PDF/DOCX in the repo that is a source (paper2/*.pdf, any paper PDFs, the
   mid-sem report is our own so list it separately). Rewrite any sentence that shares an 8-gram with an
   external source until overlap is zero (quoted equations/standard terms excepted). Report the % per source.
2. AI-style check: in the same script, count the banned phrases above, em dashes, and sentence-length
   variance per section; fix anything flagged and report the final counts.
3. State clearly in the checks file that this is a local self-check, not Turnitin or an official AI detector,
   and the team should run the institute's checker before submitting.

Do not commit or push. Do not modify the mid-sem report files.
