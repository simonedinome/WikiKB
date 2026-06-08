"""Offline end-to-end checks for the BWH HTML hook in convert_document.

``convert_document`` only converts a document to Markdown — it never calls the
LLM — so these run without any API key. They do require openkb's conversion
stack (pymupdf + markitdown); the module skips cleanly if those aren't present.
"""
import pytest

pytest.importorskip("pymupdf")
pytest.importorskip("markitdown")

import yaml

from openkb.converter import convert_document

BASE_URL = "https://www.bestwestern.it/kb/img/screenshots"


def _write_config(kb_dir, extra):
    """Overwrite the test KB's config.yaml with *extra* (merged with defaults at load)."""
    (kb_dir / ".openkb" / "config.yaml").write_text(
        yaml.safe_dump(dict(extra)), encoding="utf-8"
    )


def test_bwh_html_image_urls_rewritten(kb_dir):
    _write_config(kb_dir, {"bwh_domain": True, "bwh_screenshots_base_url": BASE_URL})

    # Source dir name has a space → underscored run name in the URL.
    run_dir = kb_dir / "Procedura HPS"
    run_dir.mkdir()
    html = '<html><body><h1>HPS</h1><img src="screenshots/step1.png"></body></html>'
    src = run_dir / "guida.html"
    src.write_text(html, encoding="utf-8")

    result = convert_document(src, kb_dir)

    assert result.source_path is not None
    md = result.source_path.read_text(encoding="utf-8")
    assert f"{BASE_URL}/Procedura_HPS/step1.png" in md


def test_non_bwh_html_not_rewritten(kb_dir):
    _write_config(kb_dir, {})  # bwh_domain defaults to False

    run_dir = kb_dir / "Procedura HPS"
    run_dir.mkdir()
    html = '<html><body><img src="screenshots/step1.png"></body></html>'
    src = run_dir / "guida.html"
    src.write_text(html, encoding="utf-8")

    result = convert_document(src, kb_dir)

    assert result.source_path is not None
    md = result.source_path.read_text(encoding="utf-8")
    assert "bestwestern.it" not in md
