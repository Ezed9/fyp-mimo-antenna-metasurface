# Task: end-sem report as an upgrade of the submitted mid-sem; results-first deck

Sources and rules as before: `report/endsem_inputs/MidSem_Report_submitted.pdf` (OCR in
/tmp/endsem-audit/ or redo it), `paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx`,
`report/endsem_inputs/EndSem_Report_long_53p.pdf`, and the verified facts in `report/review/source_facts.md`.
Keep every fix listed in `report/review/Audit_fixes.md`. Every number must come from the sources.
Python: `uv run --with python-docx --with python-pptx ...`, or the bundled runtime if uv fails.

## 1. Report = the submitted mid-sem, upgraded
- Use the SAME chapter order, headings and style as the submitted mid-sem report (read its pages), so an
  examiner sees it is the continuation. Keep the first-semester chapters (tightened, same figures), then add
  the second-semester chapters after them (two-port MIMO with patch metasurface: design, S-parameters,
  isolation, ECC, radiation), then publications, conclusion, future work, references.
- Add near the start a short "Objectives and what we achieved" table: each objective from the mid-sem in one
  column, what we achieved with the number in the next column, and status (Achieved / Partly / Next step).
- Add a "Summary of results" table before the conclusion with the main numbers (bandwidth and fractional
  bandwidth, deepest S11, directivity peaks, MIMO matched band, isolation above 4.5 GHz, share of band with
  isolation >= 20 dB if the sources give it, ECC, radiation peak and beamwidth change, publications).
- Abstract and conclusion must state the achievements clearly and with numbers, first. Limitations go in one
  short paragraph inside future work.
- Length: front matter + a body of about 10-12 pages. Writing style rules from `report/ENDSEM_SHORT_TASK.md`
  still apply; rerun `report/check_overlap.py` and keep 8-gram overlap about 0 % against all sources,
  including the submitted mid-sem OCR (the upgraded chapters must be reworded, not copied).

## 2. Deck: lead with what we achieved
- Strongest framing that the data supports. Every result slide: a big headline that states the gain
  ("Isolation up 3 dB above 4.5 GHz", "Directivity peak 3.7 -> 8.8 dBi", "151.7 % fractional bandwidth"),
  the plot, and one highlighted number card. Pick the most favourable TRUE comparison the sources give
  (e.g. share of band with isolation >= 20 dB, peak radiation gain in the main cut, bandwidth %).
- Open the deck with an "At a glance: what we achieved" slide (4-5 big numbers) right after the title, and
  keep the Key results, Advantages and Applications slides.
- Remove drawbacks from the result slides. Put all limitations together as one short line set on the
  "Next steps" / future-work slide, phrased as next steps (e.g. "low-band coupling: next design iteration").
- Do NOT inflate, round up, or invent any number, and do not call simulated results measured. Exaggeration
  here means emphasis and framing only.
- 15-17 slides, same design system. Update speaker notes in the same simple voice, achievement-first.
- Rebuild PDF + PPTX, render each slide and fix layout problems.

## 3. Write `report/review/Upgrade_notes.md`
What changed in the report structure, the objectives table, and every headline number on the slides with
its source.

Do not commit or push.
