# Prompt: end-sem presentation (HTML deck -> PDF + PPTX)

Paste everything below the line into Claude (on branch `endsem-report`).

---

We're a B.Tech ECE team at NIT Silchar presenting our final-year project "Wideband MIMO Antenna with
Metasurface" at the end-semester review (about 10-12 min + Q&A). Build the deck as an HTML site first, then
export it to PDF and PPTX. Put everything in `presentation/endsem/`.

Team: Chanswarang Boro (2314143), Nishit Baishya (2314088), Anushka Dam (2314115), Sanjana (2314060).
Supervisor: Dr. Ujjal Chakraborty, Associate Professor. Co-guide: Mr. Sovan Bhattacharya, PhD Scholar.
Dept. of ECE, NIT Silchar, B.Tech 2026-27. NIT Silchar logo: `figures/nits_logo.png`.

## Content (facts only from the repo, never invent numbers)
Sources: `report/EndSem_Report.docx` if it exists, else `report/MidSem_Report.docx`, `MIDSEM_STUDY_PACK.md`,
`GAP_STUDY.md`, `LITERATURE.md`, `SLIDES_OUTLINE.md`, `presentation/SPEAKER_SCRIPT.pdf`, `figures/`,
`exports/`, `paper2/` (two-port decagonal MIMO + rectangular-patch metasurface, with `.s2p` data),
`paper1/` if present (tri-band octagonal monopole + 4x4 patch metasurface, accepted).
Story arc, roughly 16-20 slides:
1. Title  2. Why wideband MIMO + why a metasurface (one visual idea)  3. Literature map and our gap
4. Design flow  5. Single antenna geometry  6. Parametric study (Lg then R)  7. Final single-antenna S11
8. Metasurface unit cell + reflection phase  9. Array + air-gap stack-up  10. Directivity/gain with vs without
11. MIMO layout (paper 2)  12. S-parameters/isolation from the .s2p files  13. Diversity metrics if available
14. Publications (paper 1 accepted, paper 2)  15. Conclusion  16. Future work  17. Thank you / Q&A.
Plot the .s2p data yourself (scikit-rf or numpy + matplotlib) in the deck's colours, not default matplotlib.

## Look and feel (image heavy, creative, not a template)
Inspiration (Awwwards science category): editorial "engineering notebook" style. Think big serif headlines
over warm off-white paper, thin blue line-art/wireframe drawings like a technical sketch, generous white
space, small monospace labels for parameters (e.g. `Lg = ...`, `h = 3.4 mm`), and one bold accent colour.
- Every slide is mostly image: CST screenshots and plots fill 60-80% of the slide, text is a short headline
  plus at most 2-3 short lines or callout labels pointing at the image. No bullet walls.
- Recurring motif: a faint field-line / radiation-pattern line drawing in the background, and a thin
  frequency ruler (1 ... 11 GHz) along the bottom that highlights the band each slide talks about.
- Treat CST screenshots well: crop, consistent rounded frame or paper-card shadow, annotate with leader lines.
- Before/after slides use a split view (without metasurface | with metasurface) with the same axes.
- Section divider slides with a big number ("02 / Metasurface") and one full-bleed image.
- Fonts: one serif display font + one clean sans + one mono (Google Fonts, embedded or local copies).
- 16:9, 1920x1080 per slide. Keep text readable from the back of a classroom (body >= 24 px).

## Build
1. `presentation/endsem/index.html`: one section per slide, keyboard arrows to move, subtle transitions
   (fade / slide-up, no gimmicks), print CSS so each slide is one page.
2. PDF: export with headless Chrome or Playwright (`page.pdf`, 1920x1080, printBackground) ->
   `presentation/endsem/EndSem_Presentation.pdf`.
3. PPTX: render each slide to a 1920x1080 PNG with Playwright, then build
   `presentation/endsem/EndSem_Presentation.pptx` with python-pptx (one full-slide image per slide, speaker
   notes from a short script you write per slide). Also keep a short `SPEAKER_NOTES.md`.
4. Use uv for Python deps. Show me screenshots of 4-5 key slides before finishing so I can give feedback.

Do not commit or push; tell me what to check.
