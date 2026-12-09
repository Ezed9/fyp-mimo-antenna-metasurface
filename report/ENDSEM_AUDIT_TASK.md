# Task: check the end-sem report and deck against the three source files, fix errors

The user says the friend's earlier work may contain errors. The ONLY trusted sources are these three files:
1. `report/endsem_inputs/MidSem_Report_submitted.pdf`: the mid-sem report as actually submitted (8 pages).
   It has no text layer: OCR it (`pdftoppm -r 300 -png` then `tesseract`), and look at the page images
   yourself to read numbers, tables and figure captions correctly.
2. `paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx`: latest paper 2 draft.
3. `report/endsem_inputs/EndSem_Report_long_53p.pdf`: the long end-sem report (use only where it agrees with
   1 and 2, or covers something they do not).
Priority when they disagree: mid-sem submitted (first-semester work) and paper 2 (second-semester work)
beat the long report.

## Do
1. Write `report/review/source_facts.md`: every design value and result in sources 1 and 2 (dimensions,
   frequencies, bandwidths, directivity, isolation, ECC, gaps, board sizes, unit cell sizes, etc.), with
   where each came from.
2. Check every number, dimension, figure and claim in `report/EndSem_Report.docx` (built by
   `report/build_endsem_report.py`) and in the deck `presentation/endsem/index.html` (plus
   `make_deck_figs.py`, `SPEAKER_NOTES.md`) against that list. Also check the first-semester figures used
   match the submitted mid-sem.
3. Fix every mismatch at its source (the builder scripts / deck files), rebuild the report DOCX+PDF and the
   deck PDF+PPTX. Keep the report at 16 pages or fewer and the deck at 13-14 slides. Keep the writing style
   rules in `report/ENDSEM_SHORT_TASK.md`; rerun `report/check_overlap.py` (add the submitted mid-sem OCR
   text as a source) and keep overlap about 0 %.
4. Write `report/review/Audit_fixes.md`: a table of each error found (where, wrong value, right value,
   source) and anything you could not resolve.

## Deck: make the results, advantages and applications stand out
After the fixes, improve the deck (deck may grow to 15-16 slides):
- Each result slide gets one big highlighted number or callout (e.g. the isolation, ECC, directivity or
  bandwidth value from the sources) next to the plot, with "with vs without" shown as a clear change
  (old -> new). Mark honestly where the metasurface makes things worse (e.g. low-band coupling).
- Add a "Key results" slide after the results: 4-5 big number cards (value + one-line meaning), all from
  the sources.
- Add an "Advantages" slide: what our design gives over a plain monopole / a MIMO without metasurface, each
  tied to a number we measured in simulation (wider band, higher directivity, better isolation, low ECC,
  compact board, low-cost FR-4, no copper behind the patch layer). Short phrases, with small icons.
- Add an "Applications" slide: where a wideband two-port MIMO antenna like ours fits, with simple icons or
  pictures: UWB/short-range high-rate links, sub-6 GHz 5G and Wi-Fi 6/6E (only bands inside our matched
  range), IoT/sensor nodes, indoor positioning, through-wall or ground-penetrating imaging, wearable / body
  area links. Mark only uses that our band covers; keep it to 5-6 tiles.
- Keep the same design system (paper background, deep-blue ink, frequency ruler, section numbers). Update
  speaker notes for the new slides in the same simple voice.

Do not commit or push.
