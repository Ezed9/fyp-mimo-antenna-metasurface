# Prompt: end-sem presentation (simple, image heavy)

Paste everything below the line into Claude (on branch `endsem-report`).

---

We're a B.Tech ECE team at NIT Silchar presenting our final-year project "Wideband MIMO Antenna with
Metasurface" at the end-semester review (about 10 min + Q&A). Make a SIMPLE, clean deck: 12-14 slides,
one idea per slide, mostly pictures. Put everything in `presentation/endsem/`.

Team: Chanswarang Boro (2314143), Nishit Baishya (2314088), Anushka Dam (2314115), Sanjana (2314060).
Supervisor: Dr. Ujjal Chakraborty, Associate Professor. Co-guide: Mr. Sovan Bhattacharya, PhD Scholar.
Dept. of ECE, NIT Silchar, 2026-27. Logo: `figures/nits_logo.png`. If the college PPT template is in the
repo, follow its title slide; otherwise keep the style below.

## Content (only from the repo, never invent numbers)
Main source: `report/EndSem_Report.docx` / `.pdf` (the short end-sem report) and its figures. Also
`paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx` and `figures/`.
Slides:
1. Title
2. Problem and aim (one picture, one sentence)
3. Design flow (one simple diagram)
4. Single antenna: geometry + final dimensions
5. Single antenna: S11 result
6. Metasurface: unit cell + array
7. Directivity with vs without metasurface
8. Two-port MIMO layout with metasurface
9. S-parameters / isolation with vs without
10. ECC and gain (one slide, one small table)
11. Publications
12. Conclusion and future work
13. Thank you / Q&A

## Style (simple)
- White or warm off-white background, one accent colour (deep blue), one sans font. No busy backgrounds,
  no animations beyond simple fades.
- Each slide: a short headline (max 8 words), one or two big images filling most of the slide, and at most
  2-3 short lines of text or labels on the image. No bullet walls, no paragraphs, no equations.
- "With vs without" slides: two images side by side, same size, clear labels.
- Text large enough to read from the back of a classroom.

## Build
Make it as an HTML deck (`presentation/endsem/index.html`, 1920x1080 slides, arrow keys to move), then:
- PDF: Playwright / headless Chrome `page.pdf` -> `presentation/endsem/EndSem_Presentation.pdf`
- PPTX: render each slide to PNG and place one per slide with python-pptx ->
  `presentation/endsem/EndSem_Presentation.pptx`, with short speaker notes (3-4 lines per slide, simple
  spoken English). Also save the notes as `presentation/endsem/SPEAKER_NOTES.md`.
Use uv for Python deps. Show me screenshots of 3-4 slides before finishing. Do not commit or push.
