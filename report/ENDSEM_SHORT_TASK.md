# Task: short End-Semester report (replace the 53-page version)

## Inputs
- `report/endsem_inputs/EndSem_Report_long_53p.pdf`: the long end-sem report. Its FORMAT is the one to keep
  (college template look: cover page, Annexure-2 Declaration, Annexure-3 Certificate, Acknowledgement,
  Abstract, Contents, header/footer "B. Tech. (ECE) PROJECT REPORT 2026-27" / "NATIONAL INSTITUTE OF
  TECHNOLOGY SILCHAR, ASSAM, INDIA", fonts, caption style). Its content is the source of facts and numbers.
  Extract text with `pdftotext -layout` and figures with `pdfimages -png` (keep only the useful ones).
- `paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx`: the LATEST paper 2 draft. Where it and the long
  report disagree, the paper wins. Its figures can be extracted from the docx (`word/media/`).
- `report/MidSem_Report.pdf` (7 pages) is the length reference. `report/UG_Project_Report_Template.docx`,
  `report/docx_helpers.py`, `report/build_report.py`, `report/literature.py` are the existing builders.
- `figures/` has the CST figures from the first semester.

## Output
- `report/build_endsem_report.py` -> `report/EndSem_Report.docx` and `report/EndSem_Report.pdf`
  (`soffice --headless --convert-to pdf --outdir report report/EndSem_Report.docx`).
- Length: front matter (cover, declaration, certificate, acknowledgement, abstract, contents: one page each)
  plus a BODY of 9-11 pages including figures and references. No list of figures / list of tables /
  abbreviations pages. Check the final page count with `pdfinfo` and trim until it fits.

## What to keep (only the important things, nothing complex)
Body chapters, each short:
1. Introduction (half a page): problem, aim, what we did.
2. Literature and gap (half a page, about 6-8 key references, no long survey table).
3. Single antenna design: geometry figure, one table of final dimensions, the two sweeps in one or two
   sentences each with ONE combined figure, final S11 result.
4. Metasurface: unit cell + array in one figure, the air gap, directivity with vs without (one figure).
5. Two-port MIMO with metasurface (paper 2): layout figure, S-parameters with vs without, isolation,
   ECC, realised gain: 3-4 figures max and ONE summary table with vs without.
6. Publications (paper 1 accepted, paper 2 drafted): a few lines.
7. Conclusion and future work (half a page).
References: 10-15 entries, IEEE style, all cited in the text.
Drop: equations derivations, long parametric tables, second-solver check details (one sentence is enough),
repeated plots, theory background beyond a few lines. Max about 10 figures in total, each large and readable,
numbered and referred to in the text.

## Facts
Every number must come from the inputs. Do not invent or round differently from the sources.

## Writing (must read like the students wrote it)
- Plain, direct student-engineer English, "we". Mix short and long sentences. Write it fresh, do NOT copy
  sentences from the long report or from paper 2: rewrite everything in new words (the long report and the
  paper will be in the plagiarism database / compared by the checker).
- Avoid: delve, moreover, furthermore, additionally, in conclusion, it is worth noting, crucial, pivotal,
  notably, seamless, robust, leverage, landscape, comprehensive, novel, showcase, underscore, ensure, utilize,
  em dashes, "not only ... but also", triple lists everywhere, rhetorical questions.
- Paraphrase all literature in our own words with [n] citations.

## Checks (write `report/review/EndSem_checks.md`)
Write `report/check_overlap.py` (Python 3.10+, pathlib, type hints) that:
1. Extracts the text of `report/EndSem_Report.docx`.
2. Computes 8-word n-gram overlap against: the long report PDF, the paper 2 docx, the mid-sem report, and
   any other PDF/DOCX source in the repo. Rewrite every sentence that shares an 8-gram (references list,
   names, figure labels and standard terms like "envelope correlation coefficient" excepted) until overlap is
   about 0 %. Report % per source.
3. Counts the banned words/phrases above and em dashes, and the mean and spread of sentence length per
   chapter. Fix and report final counts.
4. States that this is a local self-check, not Turnitin or an official AI detector.

Do not commit or push. Do not delete the long PDF input.
