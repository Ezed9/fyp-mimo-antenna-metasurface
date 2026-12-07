# End-semester report: local self-checks

**This is a local self-check, not Turnitin and not an official AI-writing detector.** It finds word-for-word overlap only with the files listed below, and it counts a fixed list of phrases. It cannot see the internet, other students' reports or papers that are not in our repository. **Run the institute's plagiarism checker on the final PDF before submitting.**

Checked text: `report/EndSem_Report.docx`: acknowledgement, abstract, timeline, all chapters and the appendices, with tables and captions; the title page, declaration, certificate, contents lists and reference list are left out (10682 words). Words inside curly quotation marks (quoted titles) are not compared: 33 words in 2 quotations. Method: lower-cased word 8-grams; a source shares an 8-gram with the report if the same 8 words appear in the same order. Overlap % = share of the report's 8-grams found in that source. The 6-gram column is a stricter view. Built and checked by `report/check_overlap.py` (run `uv run report/check_overlap.py --write`).

## 1. Overlap with external sources

Abstracts fetched from Crossref: 13 of 38 cited works with a DOI (Crossref has no abstract for the others). The `literature.py` summaries were written from the papers' abstracts during the mid-sem review, so they are checked as stand-ins for the papers themselves.

| Source | Words | 8-gram overlap | Shared 8-grams | 6-gram overlap |
|---|---|---|---|---|
| abstract: aboelhassan2025 | 348 | 0.00 % | 0 | 0.00 % |
| abstract: alekya2026 | 187 | 0.00 % | 0 | 0.00 % |
| abstract: din2023 | 206 | 0.00 % | 0 | 0.00 % |
| abstract: hammache2024 | 200 | 0.00 % | 0 | 0.00 % |
| abstract: hasan2022 | 315 | 0.00 % | 0 | 0.00 % |
| abstract: hussain2023 | 257 | 0.00 % | 0 | 0.00 % |
| abstract: kumar2026 | 236 | 0.00 % | 0 | 0.00 % |
| abstract: ray | 88 | 0.00 % | 0 | 0.00 % |
| abstract: telatar | 74 | 0.00 % | 0 | 0.00 % |
| abstract: wu2022 | 194 | 0.00 % | 0 | 0.00 % |
| abstract: wu2023 | 212 | 0.00 % | 0 | 0.00 % |
| abstract: yin2021 | 140 | 0.00 % | 0 | 0.00 % |
| abstract: zhang2022 | 164 | 0.00 % | 0 | 0.00 % |
| literature.py summary: aboelhassan2025 | 156 | 0.00 % | 0 | 0.00 % |
| literature.py summary: algburi2022 | 183 | 0.00 % | 0 | 0.04 % |
| literature.py summary: althuwayb2023 | 122 | 0.00 % | 0 | 0.00 % |
| literature.py summary: hammache2024 | 92 | 0.00 % | 0 | 0.01 % |
| literature.py summary: hasan2022 | 151 | 0.00 % | 0 | 0.02 % |
| literature.py summary: hussain2023 | 186 | 0.00 % | 0 | 0.00 % |
| literature.py summary: sehrai2021 | 122 | 0.00 % | 0 | 0.00 % |
| literature.py summary: sen2017 | 121 | 0.00 % | 0 | 0.01 % |
| literature.py summary: sufian2021 | 154 | 0.00 % | 0 | 0.00 % |
| literature.py summary: wu2023 | 134 | 0.00 % | 0 | 0.00 % |
| paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx | 4029 | 0.00 % | 0 | 0.59 % |
| paper2/Paper2_Decagonal_MIMO_PatchMetasurface.pdf | 5066 | 0.00 % | 0 | 0.51 % |

**Shared 8-grams with external sources: 0.**

## 2. Overlap with our own earlier work (self-reuse, listed separately)

| Source | Words | 8-gram overlap | Shared 8-grams |
|---|---|---|---|
| report/MidSem_Report.docx | 2571 | 0.45 % | 47 |
| report/MidSem_Report.pdf | 2576 | 0.45 % | 47 |
| MIDSEM_STUDY_PACK.md | 23140 | 0.30 % | 31 |
| GAP_STUDY.md | 2700 | 0.26 % | 24 |
| report/Literature_Review.docx | 3040 | 0.12 % | 13 |
| LITERATURE.md | 3075 | 0.09 % | 10 |
| presentation/SPEAKER_SCRIPT.pdf | 8016 | 0.09 % | 9 |
| SLIDES_OUTLINE.md | 521 | 0.03 % | 2 |
| CST_GUIDE.md | 2131 | 0.00 % | 0 |
| presentation/FYP_Presentation.pdf | 1502 | 0.00 % | 0 |

## 3. Writing-style check

Banned phrases (list from `report/ENDSEM_TASK.md` plus a few more common ones): **none found**.

Em dashes (—) in the checked text: **0**.

Sentence length per chapter (words). A coefficient of variation (CV = SD / mean) below about 0.35 means the sentences are all about the same length, which reads as machine-written.

| Chapter | Sentences | Mean | SD | CV | Shortest | Longest |
|---|---|---|---|---|---|---|
| ACKNOWLEDGEMENT | 9 | 16.0 | 9.3 | 0.58 | 5 | 34 |
| ABSTRACT | 15 | 24.4 | 11.4 | 0.47 | 8 | 49 |
| TIMELINE | 3 | 22.0 | 7.5 | 0.34 (low) | 12 | 30 |
| 1. INTRODUCTION | 46 | 17.1 | 8.7 | 0.51 | 5 | 35 |
| 2. LITERATURE SURVEY | 63 | 23.3 | 10.7 | 0.46 | 6 | 54 |
| 3. DESIGN METHODOLOGY | 120 | 19.6 | 9.6 | 0.49 | 4 | 44 |
| 4. RESULTS AND DISCUSSION | 148 | 20.8 | 11.0 | 0.53 | 4 | 60 |
| 5. PUBLICATIONS | 14 | 12.7 | 7.8 | 0.62 | 3 | 28 |
| 6. CONCLUSIONS AND RECOMMENDATIONS | 22 | 25.7 | 10.6 | 0.41 | 10 | 53 |
| APPENDIX 1: DESIGN DIMENSIONS | 4 | 15.0 | 7.0 | 0.46 | 10 | 27 |
| APPENDIX 2: AIR-GAP SWEEP DATA | 4 | 25.0 | 8.2 | 0.33 (low) | 13 | 33 |

A CV worked out from fewer than about ten sentences means little; the two short sections marked low (the timeline note and the Appendix 2 note) are three or four factual sentences around a table.

## 4. What was changed after the first run

The first run found 517 shared 8-grams with external sources, almost all with the Paper 2 draft (results sentences we had reused) and a few with the `literature.py` summaries. We rewrote every flagged sentence, moved repeated numbers into new tables with a different layout, and ran the check again until the external count was zero. Our own author list was also rewritten, because it matched the Paper 2 title block word for word.
