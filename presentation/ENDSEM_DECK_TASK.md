# Task: rebuild the end-sem deck (short, simple, unique, HTML -> PDF + PPTX)

A first deck exists in `presentation/endsem/` (index.html, make_deck_figs.py, export.js, make_pptx.py,
assets/). It has 23 slides and follows the long 53-page report. Rework it, reusing its scripts and assets
where they help.

## Sources (only these, never invent numbers)
1. `report/EndSem_Report.pdf` / `.docx`: the SHORT 16-page end-sem report. This is the main source: the deck
   must tell the same story with the same numbers.
2. `paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx`: latest paper 2 draft (figures in word/media).
3. `report/MidSem_Report.pdf` for the first-semester part.
If a number in the old deck is not in these three, remove it. Realised gain is pending in paper 2: do not show
gain numbers for the MIMO antenna.

## Slides: 13-14, one idea each
Title; Problem and aim; Design flow; Single antenna geometry + key dimensions; Single antenna S11;
Metasurface unit cell + array + air gap; Directivity with vs without; Two-port MIMO layout with metasurface;
S11 with vs without; Isolation (S21) with vs without; ECC; Publications (paper 1 accepted, paper 2 drafted);
Conclusion and future work; Thank you / Q&A.

## Design (simple but unique, not a template)
- Light warm paper background, deep-blue ink as the one accent, one clean sans for text plus a monospace for
  small parameter tags (e.g. `h = 3.4 mm`). Fonts as local files or Google Fonts embedded for offline use.
- Signature element: a thin frequency ruler along the bottom of every content slide (1 ... 16 GHz) with the
  band the slide talks about highlighted. Section number in a corner ("03"). These two details make it ours.
- Each slide: headline of at most 8 words, one or two large images filling most of the slide, at most 2-3
  short labels or lines. No bullet walls, no paragraphs, no equations.
- With-vs-without slides: two plots side by side, same axes and size, clear labels. Plots regenerated from
  data in the deck's colours (make_deck_figs.py), not default matplotlib looks.
- Only simple fade transitions. Text readable from the back of a classroom (body at least 28 px at 1920x1080).

## Exports
- `presentation/endsem/EndSem_Presentation.pdf` (one page per slide, 1920x1080, backgrounds on).
- `presentation/endsem/EndSem_Presentation.pptx`: one full-slide image per slide plus speaker notes.
- `presentation/endsem/SPEAKER_NOTES.md`: 3-4 lines per slide in simple spoken English written fresh, in the
  team's own voice ("we"), no sentences copied from the report or paper. Avoid AI stock words (delve,
  moreover, furthermore, crucial, pivotal, robust, seamless, leverage, comprehensive, novel, showcase,
  ensure, utilize) and em dashes.
- Delete exported assets the new deck no longer uses. Render every slide to PNG and look at each one: fix any
  overflow, overlap, tiny text or blurry image before finishing.

Do not change the report. Do not commit or push.
