from pathlib import Path

import pikepdf
from metapurge.handlers.pdf_handler import PdfHandler


def test_pdf_strip(tmp_path: Path):
    pdf_path = tmp_path / "sample.pdf"
    with pikepdf.Pdf.new() as pdf:
        pdf.save(pdf_path)

    meta = PdfHandler.extract_metadata(pdf_path)
    assert isinstance(meta, dict)

    res = PdfHandler.strip_metadata(
        pdf_path, preset="balanced", keep=set(), backup=False, forensic=False
    )
    assert res["sanitized"] is True
    out = Path(res["output"])
    assert out.exists()
