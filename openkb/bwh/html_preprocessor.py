"""HTML pre-processing for the BWH domain.

BWH screenshots are referenced by local relative paths in the source HTML but
are actually hosted on the BWH web server. Before such HTML is handed to
markitdown, this module rewrites every local ``<img src>`` to its absolute
hosted URL so the compiled wiki points at the real images.
"""
from __future__ import annotations

from pathlib import Path

from bs4 import BeautifulSoup


def normalize_run_name(name: str) -> str:
    """Convert spaces and hyphens to underscores for use in a URL path."""
    return name.replace(" ", "_").replace("-", "_")


def rewrite_image_urls(
    html_content: str,
    source_path: Path,
    base_url: str,
) -> str:
    """Rewrite local image paths in *html_content* to absolute BWH URLs.

    - Detects images whose ``src`` does not already start with
      ``http://``, ``https://`` or ``//`` (protocol-relative).
    - Derives the run name from the parent directory of the HTML file.
    - Builds the URL as ``{base_url}/{run_name}/{filename}``.
    - Leaves already-absolute ``src`` values untouched.

    Args:
        html_content: HTML document as a string.
        source_path: Full path of the HTML file on disk. Only its parent
            directory name is used (to derive the run name); the file itself
            is not read here.
        base_url: e.g. ``"https://www.bestwestern.it/kb/img/screenshots"``.

    Returns:
        The HTML with local ``<img src>`` values rewritten.
    """
    run_name = normalize_run_name(source_path.parent.name)
    soup = BeautifulSoup(html_content, "lxml")

    for img in soup.find_all("img"):
        src = img.get("src", "")
        if not src or src.startswith(("http://", "https://", "//")):
            continue
        filename = Path(src).name
        img["src"] = f"{base_url}/{run_name}/{filename}"

    return str(soup)
