# Prompt: end-sem presentation (HTML deck -> PDF + PPTX)

Paste everything below the line into Claude (on branch `endsem-report`).
Before pasting: fill in the Paper 1 block in "Content" (title, authors, venue, status). The repo has no
`paper1/` folder, so without it slide 14 can only show "Paper 1: accepted".
Best order: build the end-sem report first (`report/ENDSEM_TASK.md`) so the deck and report use the same facts.

---

We're a B.Tech ECE team at NIT Silchar presenting our final-year project "Wideband MIMO Antenna with
Metasurface" at the end-semester review (about 10-12 min + Q&A). Build the deck as an HTML site first, then
export it to PDF and PPTX. Put everything in `presentation/endsem/`.

Team: Chanswarang Boro (2314143), Nishit Baishya (2314088), Anushka Dam (2314115), Sanjana (2314060).
Supervisor: Dr. Ujjal Chakraborty, Associate Professor. Co-guide: Mr. Sovan Bhattacharya, PhD Scholar.
Dept. of ECE, NIT Silchar, B.Tech 2026-27. NIT Silchar logo: `figures/nits_logo.png`.

## Content (facts only from the repo, never invent numbers)
Sources: `report/EndSem_Report.docx` if it exists, else `report/MidSem_Report.docx`, `MIDSEM_STUDY_PACK.md`,
`GAP_STUDY.md`, `LITERATURE.md`, `SLIDES_OUTLINE.md`, `presentation/SPEAKER_SCRIPT.md`, `figures/`,
`exports/`, `paper2/` (draft `Paper2_Decagonal_MIMO_PatchMetasurface.pdf/.docx` and
`paper2/data/with_metasurface.s2p`, `paper2/data/without_metasurface.s2p`, both 1-15 GHz).
If a value is not in these files, leave it out. Do not round or "improve" numbers.

Paper 1 (not in the repo, use only what is written here):
- Title: <FILL IN>
- Authors: <FILL IN>
- Venue (journal/conference, year): <FILL IN>
- Status: accepted
- Design: tri-band octagonal monopole + 4x4 patch metasurface

The project has three designs. Keep them apart and label each slide with the one it shows:
- A. Single antenna (Phase I, mid-sem): CPW-fed decagon on FR-4 + 6x5 split-ring (SRR) metasurface with a
  copper back. Slides 5-10.
- B. Two-port MIMO (Phase II, paper 2): two parallel CPW-fed decagonal monopoles (13 mm circumradius) + an
  11x10 rectangular-patch metasurface with a 3.4 mm air gap. Slides 11-13.
- C. Paper 1: tri-band octagonal monopole + 4x4 patch metasurface. Slide 14 only.

Story: what we tried, what did not work, how we fixed it. Do not oversell. Examiners saw the mid-sem deck.
- The mid-sem deck showed peak directivity going from 3.7 to 8.8 dBi with the SRR metasurface at a small gap.
  `GAP_STUDY.md` later found that at the 3.9 mm CST gap the copper back shorts out the low band (unmatched
  2.0-4.3 GHz), that about 30 mm of air is needed to keep the low band, and that at that gap the SRR board
  acts like a plain copper plate. Say this plainly on slides 9-10 ("what we learned") and use it to lead into
  design B, which keeps a 3.4 mm gap with a patch metasurface.
- For design B, show the gains and the costs together (from the paper 2 abstract):
  gains: min isolation above 4.5 GHz 13.3 -> 16.3 dB; share of matched band with >= 20 dB isolation 4% -> 57%;
  mean coupled power over 6-10.6 GHz down 5.8 dB; at 8 GHz (phi = 90) directivity of the largest lobe
  2.77 -> 4.19 dBi (port 1) and 2.88 -> 4.28 dBi (port 2); average largest realised gain over 3.1-15 GHz
  4.7 -> 5.8 dBi (peaks 5.7 -> 7.5 dBi).
  costs: a mismatch notch at 5.47-5.76 GHz; no isolation improvement over 3.1-4.5 GHz; strongest low-end
  coupling worse (-7.7 -> -6.7 dB); directivity at theta = 0 down 2.5-3 dB; in the theta = 90 plane 2.2 dB lower
  over 6-10.6 GHz. Matched band with the metasurface: 1.74-15 GHz except the notch; without: from 1.80 GHz.
- Results are full-wave simulations only (no fabricated prototype). Say so on the conclusion slide.

Story arc, 17 slides:
1. Title  2. Why wideband MIMO + why a metasurface (one visual idea)  3. Literature map and our gap
4. Design flow  5. Single antenna geometry (A)  6. Parametric study, Lg then R (A)  7. Final single-antenna S11 (A)
8. SRR metasurface unit cell + reflection phase (A)  9. Air-gap stack-up and what the gap study found (A)
10. Directivity/gain with vs without, and why we changed the metasurface (A -> B)
11. MIMO layout + patch metasurface (B)  12. S-parameters/isolation from the .s2p files (B)
13. ECC and diversity gain (B)  14. Publications (paper 1 accepted, paper 2 draft)  15. Conclusion
16. Future work (fabrication and measurement, fixing the 5.47-5.76 GHz notch and the 3.1-4.5 GHz isolation)
17. Thank you / Q&A.

Plots: plot the .s2p data yourself (scikit-rf or numpy + matplotlib) in the deck's colours, not default
matplotlib: |S11|, |S22| and |S21| with vs without on the same axes, x axis 1-15 GHz, -10 dB line and the
5.47-5.76 GHz notch shaded. Compute ECC from the complex S-parameters
(ECC = |S11* S12 + S21* S22|^2 / ((1-|S11|^2-|S21|^2)(1-|S22|^2-|S12|^2))) and DG = 10 sqrt(1-ECC^2).
Check your ECC max over the matched range against the paper's 0.040; if it does not match, stop and tell me.
Label the slide "from S-parameters, assumes a lossless antenna". Save plotting code in
`presentation/endsem/make_plots.py`.

## Look and feel (image heavy, creative, not a template)
First check: `presentation/UG_Project_PPT_Template.pptx` is the college template. Use it for the title slide
details (logo position, wording) but keep the custom design for the rest; I will confirm with the supervisor.

Inspiration (Awwwards science category): editorial "engineering notebook" style. Think big serif headlines
over warm off-white paper, thin blue line-art/wireframe drawings like a technical sketch, generous white
space, small monospace labels for parameters (e.g. `Lg = ...`, `gap = 3.4 mm`), and one bold accent colour.
- Every slide is mostly image: CST screenshots and plots fill 60-80% of the slide, text is a short headline
  plus at most 2-3 short lines or callout labels pointing at the image. No bullet walls.
- Recurring motif: a faint field-line / radiation-pattern line drawing in the background (keep it very light,
  it must not compete with the plots), and a thin frequency ruler (1 ... 15 GHz) along the bottom that
  highlights the band each slide talks about.
- Treat CST screenshots well: crop, consistent rounded frame or paper-card shadow, annotate with leader lines.
  Do not upscale a screenshot past ~1.5x its pixel size; if it is too small, use it smaller.
- Before/after slides use a split view (without metasurface | with metasurface) with the same axes.
- Section divider slides with a big number ("02 / Metasurface") and one full-bleed image (these do not count
  toward the 17).
- Fonts: one serif display font + one clean sans + one mono. Download the font files once into
  `presentation/endsem/fonts/` and load them locally, so the deck works offline on the college PC.
- 16:9, 1920x1080 per slide. Readable from the back of a classroom: headlines >= 64 px, body >= 32 px,
  plot labels and callouts >= 24 px, axis tick labels >= 22 px.

## Speaker notes
Write a short script per slide (about 40 s each, total 10-12 min) in plain student English, first person
plural, using `presentation/SPEAKER_SCRIPT.md` as the tone reference. No "delve", "moreover", "furthermore",
"crucial/pivotal", "seamless", "robust", "leverage", "landscape", "comprehensive", no em dashes. Add 6-8 likely
examiner questions with short answers at the end of `SPEAKER_NOTES.md`, including "why did the mid-sem gain
result change?", "why is there a notch at 5.5 GHz?" and "is this measured or simulated?".

## Build
1. `presentation/endsem/index.html`: one section per slide, keyboard arrows to move, subtle transitions
   (fade / slide-up, no gimmicks), print CSS so each slide is one page.
2. PDF: export with Playwright (`page.pdf`, 1920x1080, printBackground) ->
   `presentation/endsem/EndSem_Presentation.pdf`. This is the file we present from.
3. PPTX (backup): render each slide to a 1920x1080 PNG with Playwright, then build
   `presentation/endsem/EndSem_Presentation.pptx` with python-pptx (one full-slide image per slide, speaker
   notes from the script). It will not be editable text, which is fine for a backup. Also keep
   `presentation/endsem/SPEAKER_NOTES.md`.
4. A `presentation/endsem/build.sh` that reruns plots -> HTML screenshots -> PDF -> PPTX in one go.
5. Use uv for Python deps. Show me screenshots of 4-5 key slides (title, 10, 12, 13, conclusion) before
   finishing so I can give feedback.
6. After I approve, commit and push to `endsem-report` (the cloud session is deleted when it ends, so
   anything not pushed is lost). Then tell me what to check.
