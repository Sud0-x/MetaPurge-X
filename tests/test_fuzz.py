import random
from pathlib import Path

import pytest
from metapurge.handlers.image_handler import ImageHandler
from metapurge.handlers.office_handler import OfficeHandler
from metapurge.handlers.pdf_handler import PdfHandler

try:
    from PIL import Image
except Exception:
    Image = None


def _make_img(p: Path):
    if not Image:
        pytest.skip("Pillow required")
    Image.new("RGB", (8, 8), color=(0, 255, 0)).save(p)


def _mutate_bytes(b: bytes) -> bytes:
    if not b:
        return b
    ba = bytearray(b)
    for _ in range(min(3, len(ba))):
        idx = random.randrange(0, len(ba))
        ba[idx] ^= 0xFF
    return bytes(ba)


def test_fuzz_handlers(tmp_path: Path):
    # Create samples
    img = tmp_path / "fuzz.jpg"
    _make_img(img)

    pdf = tmp_path / "fuzz.pdf"
    try:
        import pikepdf

        with pikepdf.Pdf.new() as d:
            d.save(pdf)
    except Exception:
        pytest.skip("pikepdf required")

    docx = tmp_path / "fuzz.docx"
    try:
        from docx import Document

        Document().save(docx)
    except Exception:
        pytest.skip("python-docx required")

    for p, handler in [
        (img, ImageHandler),
        (pdf, PdfHandler),
        (docx, OfficeHandler),
    ]:
        data = p.read_bytes()
        mutated = tmp_path / (p.name + ".mut")
        mutated.write_bytes(_mutate_bytes(data))
        # Inspect should not crash
        handler.extract_metadata(mutated)
        # Strip in forensic mode should not crash
        res = handler.strip_metadata(
            mutated, preset="balanced", keep=set(), backup=False, forensic=True
        )
        assert res["forensic"] is True
