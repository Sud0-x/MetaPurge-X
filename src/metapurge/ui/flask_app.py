from __future__ import annotations

from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request

from ..config import ensure_token
from ..handlers.image_handler import ImageHandler
from ..handlers.media_handler import MediaHandler
from ..handlers.office_handler import OfficeHandler
from ..handlers.pdf_handler import PdfHandler

SUPPORTED = [ImageHandler, PdfHandler, OfficeHandler, MediaHandler]


def _select_handler(path: Path):
    for h in SUPPORTED:
        if h.supports(path):
            return h
    return None


def _require_token(app_token: str) -> None:
    token = (
        request.headers.get("X-Auth-Token")
        or request.args.get("token")
        or request.cookies.get("mpx_token")
    )
    if token != app_token:
        abort(401)


def run_flask(host: str, port: int) -> None:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app_token = ensure_token()

    @app.before_request
    def _auth():  # type: ignore
        # Protect all routes except static and index
        if request.endpoint in {"static", "index"}:
            return None
        _require_token(app_token)
        return None

    @app.get("/")
    def index():  # type: ignore
        return render_template("index.html", token=app_token)

    @app.post("/api/inspect")
    def api_inspect():  # type: ignore
        if "file" not in request.files:
            return jsonify({"error": "file required"}), 400
        f = request.files["file"]
        tmp_path = Path("/tmp") / f.filename
        f.save(tmp_path)
        h = _select_handler(tmp_path)
        if not h:
            return jsonify({"error": "unsupported file"}), 400
        meta = h.extract_metadata(tmp_path)
        tmp_path.unlink(missing_ok=True)
        return jsonify({"metadata": meta})

    @app.post("/api/strip")
    def api_strip():  # type: ignore
        if "file" not in request.files:
            return jsonify({"error": "file required"}), 400
        consent = request.form.get("consent", "")
        if consent != "I_OWN_THIS_FILE_OR_HAVE_PERMISSION":
            return jsonify({"error": "consent required"}), 400
        preset = request.form.get("preset", "balanced")
        keep_fields = set(request.form.getlist("keep"))
        f = request.files["file"]
        tmp_path = Path("/tmp") / f.filename
        f.save(tmp_path)
        h = _select_handler(tmp_path)
        if not h:
            tmp_path.unlink(missing_ok=True)
            return jsonify({"error": "unsupported file"}), 400
        result = h.strip_metadata(
            tmp_path, preset=preset, keep=keep_fields, backup=True, forensic=False
        )
        return jsonify(result)

    app.run(host=host, port=port, debug=False)
