# /// script
# requires-python = ">=3.10"
# dependencies = ["python-pptx"]
# ///
"""Build EndSem_Presentation.pptx (one full-slide image per slide, with speaker notes) and SPEAKER_NOTES.md
from the PNGs and notes.json that export.js writes. Run from the repo root after `node presentation/endsem/export.js`:
    uv run presentation/endsem/make_pptx.py
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Emu

D = Path(__file__).resolve().parent
notes = json.loads((D / "slides" / "notes.json").read_text())
prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)      # 16:9, 13.333 x 7.5 in
blank = prs.slide_layouts[6]
md = ["# End-sem presentation speaker notes", ""]
for i, n in enumerate(notes, 1):
    s = prs.slides.add_slide(blank)
    s.shapes.add_picture(str(D / "slides" / f"{i:02d}.png"), 0, 0, prs.slide_width, prs.slide_height)
    s.notes_slide.notes_text_frame.text = n["notes"].strip()
    transition = OxmlElement("p:transition")
    transition.set("spd", "fast")
    transition.append(OxmlElement("p:fade"))
    s._element.append(transition)
    md += [f"## {i}. {n['title']}", "", "\n\n".join(n["notes"].splitlines()), ""]
prs.save(D / "EndSem_Presentation.pptx")
(D / "SPEAKER_NOTES.md").write_text("\n".join(md))
print(f"wrote EndSem_Presentation.pptx ({len(notes)} slides) and SPEAKER_NOTES.md")
