from pathlib import Path

from docx import Document
from metapurge.handlers.office_handler import OfficeHandler


def test_docx_strip(tmp_path: Path):
    p = tmp_path / "sample.docx"
    doc = Document()
    doc.core_properties.author = "Alice"
    doc.core_properties.title = "Secret"
    doc.save(p)

    meta = OfficeHandler.extract_metadata(p)
    assert isinstance(meta, dict)

    res = OfficeHandler.strip_metadata(
        p, preset="balanced", keep=set(), backup=False, forensic=False
    )
    assert res["sanitized"] is True
    out = Path(res["output"])
    assert out.exists()

    # Verify metadata parts removed from zip
    import zipfile

    with zipfile.ZipFile(out, "r") as z:
        names = set(z.namelist())
        assert "docProps/core.xml" not in names
        assert "docProps/custom.xml" not in names
        assert "word/vbaProject.bin" not in names
