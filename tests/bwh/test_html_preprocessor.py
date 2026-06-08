from pathlib import Path

from bs4 import BeautifulSoup

from openkb.bwh.html_preprocessor import normalize_run_name, rewrite_image_urls

BASE_URL = "https://www.bestwestern.it/kb/img/screenshots"


def _img_srcs(html: str) -> list[str]:
    """Parse HTML and return the ``src`` of every <img> (missing src → '')."""
    soup = BeautifulSoup(html, "lxml")
    return [img.get("src", "") for img in soup.find_all("img")]


class TestNormalizeRunName:
    def test_spaces_to_underscores(self):
        assert normalize_run_name("My Run") == "My_Run"

    def test_hyphens_to_underscores(self):
        assert normalize_run_name("proc-001") == "proc_001"

    def test_spaces_and_hyphens(self):
        assert normalize_run_name("a b-c") == "a_b_c"

    def test_already_normalized(self):
        assert normalize_run_name("proc_001") == "proc_001"


class TestRewriteImageUrls:
    def test_relative_src_rewritten(self):
        html = '<img src="screenshots/proc_001_step_001.png">'
        source = Path("/data/Procedura HPS/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == [f"{BASE_URL}/Procedura_HPS/proc_001_step_001.png"]

    def test_absolute_https_unchanged(self):
        html = '<img src="https://example.com/img.png">'
        source = Path("/data/run/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == ["https://example.com/img.png"]

    def test_absolute_http_unchanged(self):
        html = '<img src="http://example.com/img.png">'
        source = Path("/data/run/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == ["http://example.com/img.png"]

    def test_protocol_relative_unchanged(self):
        html = '<img src="//cdn.example.com/img.png">'
        source = Path("/data/run/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == ["//cdn.example.com/img.png"]

    def test_no_images_no_crash(self):
        html = "<p>Nessuna immagine qui.</p>"
        source = Path("/data/run/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == []
        assert "Nessuna immagine qui." in out

    def test_dir_with_spaces(self):
        html = '<img src="a.png">'
        source = Path("/data/proc 001/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == [f"{BASE_URL}/proc_001/a.png"]

    def test_dir_with_hyphens(self):
        html = '<img src="a.png">'
        source = Path("/data/proc-001/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == [f"{BASE_URL}/proc_001/a.png"]

    def test_img_without_src_no_crash(self):
        html = '<img alt="no source here">'
        source = Path("/data/run/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        # No src present → left as-is; none is fabricated.
        assert _img_srcs(out) == [""]

    def test_filename_extracted_from_nested_relative_path(self):
        html = '<img src="./assets/sub/diagram.png">'
        source = Path("/data/My Run/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == [f"{BASE_URL}/My_Run/diagram.png"]

    def test_multiple_images_mixed(self):
        html = (
            '<img src="local.png">'
            '<img src="https://cdn/x.png">'
            '<img src="sub/local2.png">'
        )
        source = Path("/data/Run A/page.html")
        out = rewrite_image_urls(html, source_path=source, base_url=BASE_URL)
        assert _img_srcs(out) == [
            f"{BASE_URL}/Run_A/local.png",
            "https://cdn/x.png",
            f"{BASE_URL}/Run_A/local2.png",
        ]
