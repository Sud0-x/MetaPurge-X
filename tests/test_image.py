from pathlib import Path

import pytest
from metapurge.handlers.image_handler import ImageHandler

try:
    from PIL import Image
except Exception:
    Image = None


def _make_sample_jpeg(p: Path):
    if not Image:
        pytest.skip("Pillow required for image tests")
    im = Image.new("RGB", (16, 16), color=(255, 0, 0))
    im.save(p)


def test_image_inspect_and_strip(tmp_path: Path):
    img = tmp_path / "samples" / "sample.jpg"
    img.parent.mkdir(parents=True, exist_ok=True)
    _make_sample_jpeg(img)

    assert ImageHandler.supports(img)

    meta = ImageHandler.extract_metadata(img)
    assert isinstance(meta, dict)

    # Forensic strip
    res = ImageHandler.strip_metadata(
        img, preset="balanced", keep=set(), backup=False, forensic=True
    )
    assert res["forensic"] is True

    # Real strip
    res2 = ImageHandler.strip_metadata(
        img, preset="strict", keep=set(), backup=False, forensic=False
    )
    assert res2["sanitized"] is True
    out = Path(res2["output"])
    assert out.exists()
