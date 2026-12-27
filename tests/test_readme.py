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
IMAGES = re.findall(r"<img\b[^>]*>", TEXT)
MAX_HEIGHT = 1350  # px at GitHub's README width: keeps the page compact
BOT_BLOCKED = {"www.linkedin.com": 999}  # answers 999 to every automated request


def attr(tag, name):
    match = re.search(rf'\b{name}="([^"]*)"', tag)
    return match.group(1) if match else ""


def link_status(url):
    command = ["curl", "-sL", "-A", "Mozilla/5.0", "--retry", "2", "-m", "20", "-o", os.devnull, "-w", "%{http_code}", url]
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
    """Résumé parsers skip images and mangle tables, so the facts must be plain text."""
    text = re.sub(r"<[^>]+>", "", TEXT)
    assert re.findall(r"^### (.+)$", text, re.M) == ["Experience", "Projects", "Skills", "Education"]
    assert re.search(r"^# Nguyen Nhat Quang$", text, re.M)
    assert "<table" not in TEXT and not re.search(r"^\|", TEXT, re.M)
    for fact in ("(SDET)", "Ho Chi Minh City", "[cbl.nguyennhatquang2809@gmail.com]", "HCMUTE", "Python", "Playwright"):
        assert fact in text
    for tag in IMAGES:  # a project shown as a picture must also be described in text
        if attr(tag, "width") == "278":
            assert f"**[{attr(tag, 'alt').split(':')[0]}](" in text


@pytest.mark.parametrize("tag", IMAGES, ids=lambda tag: attr(tag, "src"))
def test_image_is_local_and_described(tag):
    path = ROOT / attr(tag, "src")
    assert path.is_file()
    assert len(attr(tag, "alt")) > 20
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
        f'<meta charset="utf-8"><base href="{ROOT.as_uri()}/"><style>:root{{color-scheme:light dark}}'
        f"body{{margin:0;font:16px/1.5 Arial,'Liberation Sans',sans-serif}}img{{max-width:100%}}h1,h3{{margin:24px 0 16px}}p,ul{{margin:0 0 16px}}</style>{html}",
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
        tops = page.locator('img[width="278"]').evaluate_all("i => i.map(x => Math.round(x.getBoundingClientRect().top))")
        assert len(tops) == 3 and len(set(tops)) == 1  # the project cards share one row
    page.close()
