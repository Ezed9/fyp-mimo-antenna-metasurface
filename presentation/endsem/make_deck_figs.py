"""Extract the source figures used in the end-semester slides."""

from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).resolve().parent / "assets"


def extract_midsem() -> None:
    source = ROOT / "report/endsem_inputs/MidSem_Report_submitted.pdf"
    figures = {
        "img/logo": 0,  # cover
        "img/decagon": 6,  # Fig. 5(a), p. 5
        "plots/single_s11": 7,  # Fig. 5(b), p. 5
        "img/rings": 8,  # Fig. 6, p. 5
        "img/rings_stack": 9,  # first Fig. 7, p. 6
        "plots/directivity_final": 11,  # last Fig. 7, p. 6
        "plots/directivity_ms": 12,  # Fig. 9, p. 7
    }
    with TemporaryDirectory() as temp:
        prefix = Path(temp) / "midsem"
        run(["pdfimages", "-png", str(source), str(prefix)], check=True)
        for name, number in figures.items():
            copyfile(prefix.with_name(f"midsem-{number:03}.png"), ASSETS / f"{name}.png")


def extract_paper() -> None:
    source = ROOT / "paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx"
    figures = {
        "img/assembly": 9,  # Fig. 1
        "img/ports": 10,  # Fig. 2(a)
        "img/patches": 11,  # Fig. 2(b)
        "plots/mimo_reflection": 12,  # Fig. 3
        "plots/mimo_coupling": 13,  # Fig. 4
        "plots/mimo_polar_without": 15,  # Fig. 6(a)
        "plots/mimo_polar_with": 17,  # Fig. 7(a)
    }
    with ZipFile(source) as paper:
        for name, number in figures.items():
            (ASSETS / f"{name}.png").write_bytes(paper.read(f"word/media/image{number}.png"))


if __name__ == "__main__":
    for folder in ("img", "plots"):
        (ASSETS / folder).mkdir(parents=True, exist_ok=True)
    extract_midsem()
    extract_paper()
    copyfile(ROOT / "report/figures/ecc_continuous.png", ASSETS / "plots/mimo_correlation.png")
