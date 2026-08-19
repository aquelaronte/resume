from pathlib import Path

from reportlab.lib.fonts import addMapping
from reportlab.pdfbase.pdfmetrics import (
    EmbeddedType1Face,
    Font,
    registerFont,
    registerTypeFace,
)

_CM_DIR = Path(__file__).resolve().parents[5] / "static/fonts"


def register_cm_fonts() -> bool:
    """Register Computer Modern Type1 fonts. Returns True on success."""
    try:
        specs = {
            "CMR": "cmr10",
            "CMBX": "cmbx10",
            "CMBX12": "cmbx12",
            "CMTI": "cmti10",
            "CMCSC": "cmcsc10",
            "CMBXT": "cmbxti10",
        }
        for name, base in specs.items():
            afm = _CM_DIR / f"{base}.afm"
            pfb = _CM_DIR / f"{base}.pfb"
            if not (afm.exists() and pfb.exists()):
                return False
            face = EmbeddedType1Face(afm, pfb)
            registerTypeFace(face)
            registerFont(Font(name, face.name, "WinAnsiEncoding"))
        addMapping("CMR", 0, 0, "CMR")
        addMapping("CMR", 1, 0, "CMBX")
        addMapping("CMR", 0, 1, "CMTI")
        addMapping("CMR", 1, 1, "CMBXT")
        for name in ("CMBX12", "CMCSC"):
            addMapping(name, 0, 0, name)
        return True
    except Exception:
        return False
