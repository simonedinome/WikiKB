"""BWH-specific extensions for OpenKB.

All BWH-domain customizations live under this package so they stay isolated
from upstream OpenKB code and survive future rebases cleanly. Importing this
package is intentionally cheap (stdlib only) — the BeautifulSoup/lxml-based
HTML preprocessing lives in :mod:`openkb.bwh.html_preprocessor` and is imported
lazily, only on the BWH HTML code path, so the default pipeline never pulls in
those dependencies.
"""
from __future__ import annotations

from pathlib import Path

# Default base URL for hosted BWH screenshots. Seeded into a KB's config by
# ``openkb init --bwh``; the effective value is read from config at runtime.
BWH_SCREENSHOTS_BASE_URL = "https://www.bestwestern.it/kb/img/screenshots"

# Default LLM (LiteLLM model string) for BWH knowledge bases. Used as the
# ``openkb init --bwh`` default; always overridable via ``--model`` or by
# editing ``.openkb/config.yaml``.
BWH_DEFAULT_MODEL = "google/gemini-3.5-flash"

_AGENTS_TEMPLATE_PATH = Path(__file__).parent / "agents_template.md"


def load_bwh_agents_template() -> str:
    """Return the BWH-specific AGENTS.md content bundled with this package."""
    return _AGENTS_TEMPLATE_PATH.read_text(encoding="utf-8")
