"""Tests for the profile README: links, images, ATS-readable text and rendered layout."""
import json
import os
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
README = Path(os.environ.get("README_PATH", ROOT / "README.md"))
TEXT = README.read_text(encoding="utf-8")
LINKS = sorted(set(re.findall(r'(?:\]\(|href=")(https?://[^)"]+)', TEXT)))
IMAGES = [tag for tag in re.findall(r"<img\b[^>]*>", TEXT) if 'src="assets/' in tag]  # the badge is remote
MAX_HEIGHT = 1950  # px at GitHub's README width: keeps the page compact
BOT_BLOCKED = {"www.linkedin.com": 999}  # answers 999 to every automated request


def attr(tag, name):
    match = re.search(rf'\b{name}="([^"]*)"', tag)
    return match.group(1) if match else ""


def link_status(url):
    command = ["curl", "-sL", "-A", "Mozilla/5.0", "--retry", "3", "--retry-all-errors", "-m", "20", "-o", os.devnull, "-w", "%{http_code}", url]
    return int(subprocess.run(command, capture_output=True, text=True).stdout or 0)


def test_readme_has_links_and_images():
    assert LINKS and IMAGES  # an empty list would make the tests below pass for free


@pytest.fixture(scope="session")
def statuses():
    with ThreadPoolExecutor(8) as pool:
        return dict(zip(LINKS, pool.map(link_status, LINKS)))


@pytest.mark.parametrize("url", LINKS)
def test_link_resolves(statuses, url):
    assert statuses[url] == 200 or statuses[url] == BOT_BLOCKED.get(url.split("/")[2])


def test_ats_can_read_it_without_images():
    """Résumé parsers skip images, so the facts must survive as text in reading order."""
    text = re.sub(r"<[^>]+>", "", TEXT)
    assert re.findall(r"^### (.+)$", text, re.M) == ["Experience", "Projects", "Skills", "Education"]
    assert re.search(r"^# Nguyen Nhat Quang$", text, re.M)
    for fact in ("(SDET)", "Ho Chi Minh City", "HCMUTE", "Python", "Playwright"):
        assert fact in text
    for project in ("Echo", "LocalSync", "GitMD", "Battleship AI", "RougeLite101"):  # named, then described
        assert re.search(rf"^{project}[A-Z][^\n]{{40,}}", text, re.M)


@pytest.mark.parametrize("tag", IMAGES, ids=lambda tag: attr(tag, "src"))
def test_image_is_local_and_described(tag):
    path = ROOT / attr(tag, "src")
    assert path.is_file()
    assert len(attr(tag, "alt")) > 15
    if path.suffix == ".svg":
        assert ET.parse(path).getroot().tag.endswith("svg")


@pytest.fixture(scope="session")
def html():
    headers = {"Content-Type": "application/json"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps({"text": TEXT, "mode": "markdown"}).encode()
    request = urllib.request.Request("https://api.github.com/markdown", body, headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read().decode()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.environ.get("BROWSER_CHANNEL"))
        yield browser
        browser.close()


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [846, 343], ids=["desktop", "mobile"])
def test_layout(browser, html, tmp_path, theme, width):
    page_file = tmp_path / "index.html"
    page_file.write_text(
        f'<meta charset="utf-8"><base href="{ROOT.as_uri()}/"><style>:root{{color-scheme:light dark}}*{{box-sizing:border-box}}'
        f"body{{margin:0;font:16px/1.5 Arial,'Liberation Sans',sans-serif}}img{{max-width:100%}}h1,h3{{margin:24px 0 16px}}p,ul,table{{margin:0 0 16px}}"
        f"body{{overflow-wrap:break-word}}td{{padding:6px 13px;border:1px solid}}"
        f"table{{display:block;width:max-content;max-width:100%;overflow:auto;border-collapse:collapse}}</style>{html}",
        encoding="utf-8",
    )
    page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme=theme)
    page.goto(page_file.as_uri())
    local = page.locator('img[src^="assets/"]')
    assert local.count() == len(IMAGES)
    assert local.evaluate_all("images => images.every(i => i.complete && i.naturalWidth > 0)")
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    if width == 846:
        assert page.evaluate("document.body.scrollHeight") <= MAX_HEIGHT
    # The two link tiles form one strip: same row, same height, edge to edge.
    left, right = (page.locator(f'img[src$="link-{name}.svg"]').bounding_box() for name in ("portfolio", "linkedin"))
    assert left["y"] == right["y"] and left["height"] == right["height"]
    assert abs(left["x"] + left["width"] - right["x"]) < 1
    # A squeezed column splits words over many lines, so card titles must stay short.
    titles = page.locator("td b").evaluate_all("b => b.map(x => x.getBoundingClientRect().height)")
    assert titles and max(titles) <= 80
    # Percentage columns shrink images to dots on phones, so check their real size.
    icons = page.locator('td img[src^="assets/"]').evaluate_all("i => i.map(x => x.getBoundingClientRect().width)")
    assert icons and min(icons) >= 40
    # Every section sits in a frame as wide as the banner; no text floats loose between them.
    frames = page.locator("tbody").evaluate_all("t => t.map(x => x.getBoundingClientRect().width)")
    assert len(frames) == 4 and all(abs(frame - width) <= 2 for frame in frames)
    assert page.locator("h3 ~ p, h3 ~ ul").count() == 0
    page.close()
