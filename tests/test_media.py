from pathlib import Path

import pytest
from metapurge.config import prefer_bin
from metapurge.handlers.media_handler import MediaHandler


def test_media_strip_if_ffmpeg_present(tmp_path: Path):
    # Skip if ffmpeg is not available in this environment
    if not prefer_bin("ffmpeg"):
        pytest.skip("ffmpeg not available")

    # Create a tiny WAV file using Python (no metadata), then run strip which should pass
    p = tmp_path / "tone.wav"
    import math
    import struct
    import wave

    with wave.open(str(p), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        frames = []
        for i in range(800):  # 0.1s of 440Hz tone
            val = int(32767 * math.sin(2 * math.pi * 440 * (i / 8000)))
            frames.append(struct.pack("<h", val))
        w.writeframes(b"".join(frames))

    res = MediaHandler.strip_metadata(
        p, preset="balanced", keep=set(), backup=False, forensic=False
    )
    assert res["sanitized"] is True
    out = Path(res["output"])
    assert out.exists()
