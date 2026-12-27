#!/usr/bin/env python3
"""Offline checks for the static research site.

Validates page metadata, social cards, icons, local links, sitemap, manifest,
and theme/print styles without third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

BASE_URL = "https://tboydar.github.io/multi-agent-vs-single-agent-zh/"
SITE_NAME = "多代理 vs 單代理：深度研究"
OG_IMAGE = BASE_URL + "assets/img/og-card.png"
PAGES = [
    "index.html",
    "evidence.html",
    "coordination-cost.html",
    "decision-framework.html",
    "templates.html",
    "references.html",
]
REQUIRED_PNG_SIZES = {
    "assets/img/og-card.png": (1200, 630),
    "assets/img/icon-192.png": (192, 192),
    "assets/img/icon-512.png": (512, 512),
    "assets/img/apple-touch-icon.png": (180, 180),
}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.elements: list[tuple[str, dict[str, str]]] = []
        self.ids: list[str] = []
        self.title_parts: list[str] = []
        self.meta: dict[str, list[str]] = {}
        self.links: list[dict[str, str]] = []
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {key: (value or "") for key, value in attrs}
        self.elements.append((tag, attr_map))
        if "id" in attr_map:
            self.ids.append(attr_map["id"])
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            key = attr_map.get("name") or attr_map.get("property")
            if key:
                self.meta.setdefault(key, []).append(attr_map.get("content", ""))
        if tag == "link":
            self.links.append(attr_map)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)

    def title(self) -> str:
        return "".join(self.title_parts).strip()

    def meta_values(self, key: str) -> list[str]:
        return self.meta.get(key, [])

    def meta_value(self, key: str) -> str:
        values = self.meta_values(key)
        return values[0] if len(values) == 1 else ""

    def links_with_rel(self, rel: str) -> list[dict[str, str]]:
        return [link for link in self.links if rel in link.get("rel", "").split()]

    def elements_named(self, tag: str) -> list[dict[str, str]]:
        return [attrs for name, attrs in self.elements if name == tag]


def png_size(path: Path) -> tuple[int, int] | None:
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", header[16:24])


def expected_url(page: str) -> str:
    return BASE_URL if page == "index.html" else BASE_URL + page


def is_external(url: str) -> bool:
    return url.startswith(("http://", "https://", "//", "mailto:", "tel:", "data:", "javascript:"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root: Path = args.root.resolve()

    checks = 0
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not condition:
            errors.append(message)

    def load(relative: str, label: str) -> str | None:
        path = root / relative
        if not path.is_file():
            check(False, f"{label}: missing {relative}")
            return None
        text = path.read_text(encoding="utf-8")
        check("\r" not in text, f"{label}: {relative} must use LF line endings")
        return text

    parsed: dict[str, PageParser] = {}
    raw_pages: dict[str, str] = {}
    toggle_markup: list[str] = []

    for page in PAGES:
        text = load(page, page)
        if text is None:
            continue
        raw_pages[page] = text
        parsed_page = PageParser()
        parsed_page.feed(text)
        parsed_page.close()
        parsed[page] = parsed_page
        url = expected_url(page)
        title = parsed_page.title()
        descriptions = parsed_page.meta_values("description")
        description = descriptions[0] if len(descriptions) == 1 else ""

        check(len(parsed_page.ids) == len(set(parsed_page.ids)), f"{page}: duplicate id attributes")
        check(bool(title), f"{page}: missing <title>")
        check(len(parsed_page.elements_named("title")) == 1, f"{page}: expected exactly one <title>")
        html_tags = parsed_page.elements_named("html")
        check(bool(html_tags) and html_tags[0].get("lang") == "zh-Hant", f"{page}: <html lang> must be zh-Hant")
        check(len(descriptions) == 1 and bool(description.strip()), f"{page}: expected one non-empty meta description")

        canonicals = parsed_page.links_with_rel("canonical")
        check(len(canonicals) == 1 and canonicals[0].get("href") == url, f"{page}: canonical must be {url}")
        check(parsed_page.meta_values("og:url") == [url], f"{page}: og:url must be {url}")
        check(parsed_page.meta_values("og:title") == [title], f"{page}: og:title must match <title>")
        check(parsed_page.meta_values("og:description") == [description], f"{page}: og:description must match meta description")
        check(parsed_page.meta_value("og:type") == "website", f"{page}: og:type must be website")
        check(parsed_page.meta_value("og:site_name") == SITE_NAME, f"{page}: og:site_name mismatch")
        check(parsed_page.meta_value("og:locale") == "zh_TW", f"{page}: og:locale must be zh_TW")
        check(parsed_page.meta_values("og:image") == [OG_IMAGE], f"{page}: og:image must be absolute {OG_IMAGE}")
        check(parsed_page.meta_value("og:image:type") == "image/png", f"{page}: og:image:type must be image/png")
        check(parsed_page.meta_value("og:image:width") == "1200", f"{page}: og:image:width must be 1200")
        check(parsed_page.meta_value("og:image:height") == "630", f"{page}: og:image:height must be 630")
        check(bool(parsed_page.meta_value("og:image:alt").strip()), f"{page}: og:image:alt must not be empty")
        check(parsed_page.meta_value("twitter:card") == "summary_large_image", f"{page}: twitter:card must be summary_large_image")
        check(parsed_page.meta_values("twitter:title") == [title], f"{page}: twitter:title must match <title>")
        check(parsed_page.meta_values("twitter:description") == [description], f"{page}: twitter:description must match meta description")
        check(parsed_page.meta_values("twitter:image") == [OG_IMAGE], f"{page}: twitter:image must be absolute {OG_IMAGE}")
        check(bool(parsed_page.meta_value("twitter:image:alt").strip()), f"{page}: twitter:image:alt must not be empty")

        metas = parsed_page.elements_named("meta")
        light = [m for m in metas if m.get("name") == "theme-color" and m.get("media") == "(prefers-color-scheme: light)"]
        dark = [m for m in metas if m.get("name") == "theme-color" and m.get("media") == "(prefers-color-scheme: dark)"]
        check(len(light) == 1 and len(dark) == 1, f"{page}: expected light and dark theme-color metas")
        check(any(m.get("charset", "").lower() == "utf-8" for m in metas), f"{page}: missing UTF-8 charset meta")
        check(any(m.get("name") == "viewport" for m in metas), f"{page}: missing viewport meta")

        icon_links = parsed_page.links_with_rel("icon")
        check(any(link.get("href") == "favicon.svg" and link.get("type") == "image/svg+xml" for link in icon_links), f"{page}: missing SVG favicon link")
        check(any(link.get("href") == "assets/img/icon-192.png" and link.get("sizes") == "192x192" for link in icon_links), f"{page}: missing 192px PNG favicon link")
        check(any(link.get("rel") == "apple-touch-icon" and link.get("href") == "assets/img/apple-touch-icon.png" for link in parsed_page.links), f"{page}: missing apple-touch-icon link")
        check(any(link.get("rel") == "manifest" and link.get("href") == "site.webmanifest" for link in parsed_page.links), f"{page}: missing manifest link")
        check(any(link.get("rel") == "stylesheet" and link.get("href") == "assets/css/style.css" for link in parsed_page.links), f"{page}: missing stylesheet link")
        scripts = parsed_page.elements_named("script")
        check(any(script.get("src") == "assets/js/theme.js" and script.get("defer") is not None for script in scripts), f"{page}: missing deferred theme.js")
        inline_scripts = [match.group(1) for match in re.finditer(r"<script>(.*?)</script>", text, re.S)]
        check(any("localStorage.getItem('theme')" in script and "dataset.theme" in script and "prefers-color-scheme: dark" in script for script in inline_scripts), f"{page}: missing early theme boot script")
        boot_at = text.find("localStorage.getItem('theme')")
        css_at = text.find('rel="stylesheet"')
        check(0 <= boot_at < css_at, f"{page}: theme boot script must run before the first stylesheet")

        toggles = [attrs for _, attrs in parsed_page.elements if "data-theme-toggle" in attrs]
        check(len(toggles) == 1, f"{page}: expected exactly one theme toggle button")
        if len(toggles) == 1:
            button = toggles[0]
            check(button.get("type") == "button", f"{page}: theme toggle must be type=button")
            check(button.get("aria-pressed") == "false", f"{page}: theme toggle initial aria-pressed must be false")
            check(bool(button.get("aria-label", "").strip()), f"{page}: theme toggle needs aria-label")
            match = re.search(r"<button\b[^>]*data-theme-toggle[^>]*>.*?</button>", text, re.S)
            check(match is not None, f"{page}: theme toggle markup not found")
            if match:
                markup = re.sub(r"\s+", " ", match.group(0)).strip()
                check("theme-toggle-icon" in markup and "theme-toggle-label" in markup and 'aria-hidden="true"' in markup, f"{page}: theme toggle needs icon and label spans")
                toggle_markup.append(markup)

    check(len(toggle_markup) == len(parsed) and len(set(toggle_markup)) == 1, "theme toggle markup must be identical on every page")

    for page, parsed_page in parsed.items():
        for tag, attrs in parsed_page.elements:
            for attr in ("href", "src"):
                if attr not in attrs:
                    continue
                if tag == "link" and attrs.get("rel") in {"preconnect", "dns-prefetch"}:
                    continue
                value = attrs[attr].strip()
                if not value:
                    continue
                if tag == "a" and attrs.get("target") == "_blank":
                    rel_tokens = attrs.get("rel", "").split()
                    check("noopener" in rel_tokens or "noreferrer" in rel_tokens, f"{page}: target=_blank link needs rel=noopener ({value})")
                if is_external(value):
                    continue
                parts = urlsplit(value)
                if tag == "a" and value.startswith("#"):
                    check(unquote(parts.fragment) in parsed_page.ids, f"{page}: missing in-page anchor {value}")
                    continue
                target_rel = unquote(parts.path)
                if not target_rel:
                    continue
                if target_rel.endswith("/"):
                    target_rel += "index.html"
                target = (root / target_rel).resolve()
                try:
                    target.relative_to(root)
                except ValueError:
                    check(False, f"{page}: link escapes site root: {value}")
                    continue
                check(target.exists(), f"{page}: broken local target {value}")
                if parts.fragment and target_rel in parsed:
                    check(unquote(parts.fragment) in parsed[target_rel].ids, f"{page}: missing anchor #{parts.fragment} in {target_rel}")

    css = load("assets/css/style.css", "style.css")
    if css is not None:
        stripped = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        check(stripped.count("{") == stripped.count("}"), "style.css: unbalanced braces")
        check('[data-theme="dark"]' in css, "style.css: missing dark theme block")
        check("@media print" in css, "style.css: missing print styles")
        check(".theme-toggle" in css, "style.css: missing theme toggle styles")
        check("--surface:" in css and "var(--surface)" in css, "style.css: surfaces must use the --surface token")
        screen_css = stripped.split("@media print")[0]
        check(re.search(r"background(?:-color)?\s*:\s*#fff\b", screen_css, re.I) is None, "style.css: hard-coded #fff background found outside print styles; use --surface")
        defined = set(re.findall(r"(--[a-z0-9-]+)\s*:", stripped))
        used = set(re.findall(r"var\((--[a-z0-9-]+)", stripped))
        check(used <= defined, f"style.css: undefined custom properties {sorted(used - defined)}")
        dark_block = re.search(r'\[data-theme="dark"\]\s*\{(.*?)\}', stripped, re.S)
        root_block = re.search(r":root\s*\{(.*?)\}", stripped, re.S)
        check(dark_block is not None and root_block is not None, "style.css: missing :root or dark token block")
        if dark_block and root_block:
            light_values = dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", root_block.group(1)))
            dark_values = dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", dark_block.group(1)))
            for token in ("--paper", "--ink", "--surface", "--multi", "--single", "--line", "--pre-bg"):
                check(token in dark_values and dark_values[token].strip() != light_values.get(token, "").strip(), f"style.css: dark theme must override {token}")
        check(re.search(r"@media print\s*\{.*?\.reveal\s*\{[^}]*opacity\s*:\s*1", css, re.S) is not None, "style.css: print styles must reveal animated content")
        check(re.search(r"@media print\s*\{.*?\.site-nav,\s*\.theme-toggle", css, re.S) is not None, "style.css: print styles must hide navigation and toggle")

    theme_js = load("assets/js/theme.js", "theme.js")
    if theme_js is not None:
        check("data-theme-toggle" in theme_js and "localStorage.setItem" in theme_js, "theme.js: must wire the toggle and persist the choice")
        check("aria-pressed" in theme_js and "aria-label" in theme_js, "theme.js: must update toggle accessibility state")
        check("dataset.theme" in theme_js, "theme.js: must set data-theme")

    favicon = load("favicon.svg", "favicon.svg")
    if favicon is not None:
        try:
            svg_root = ET.fromstring(favicon)
            check(svg_root.tag.endswith("svg"), "favicon.svg: root element must be <svg>")
            check(bool(svg_root.attrib.get("viewBox")), "favicon.svg: missing viewBox")
        except ET.ParseError as exc:
            check(False, f"favicon.svg: invalid XML ({exc})")

    for relative, expected in REQUIRED_PNG_SIZES.items():
        path = root / relative
        if not path.is_file():
            check(False, f"image: missing {relative}")
            continue
        size = png_size(path)
        check(size == expected, f"{relative}: expected PNG {expected[0]}x{expected[1]}, got {size}")
        check(path.stat().st_size > 300, f"{relative}: file unexpectedly small")

    manifest_text = load("site.webmanifest", "site.webmanifest")
    if manifest_text is not None:
        try:
            manifest = json.loads(manifest_text)
            check(bool(manifest.get("name")) and bool(manifest.get("short_name")), "site.webmanifest: name and short_name required")
            check(manifest.get("display") == "standalone", "site.webmanifest: display must be standalone")
            check(manifest.get("lang") == "zh-Hant", "site.webmanifest: lang must be zh-Hant")
            check(manifest.get("start_url") == "./", "site.webmanifest: start_url must be ./")
            manifest_icons = manifest.get("icons", [])
            check(len(manifest_icons) == 2, "site.webmanifest: expected two icons")
            for icon in manifest_icons:
                icon_path = root / icon.get("src", "")
                check(icon_path.is_file(), f"site.webmanifest: missing icon {icon.get('src')}")
                if icon_path.is_file():
                    size = png_size(icon_path)
                    check(size is not None, f"site.webmanifest: {icon.get('src')} is not a PNG")
                    width, height = size or (0, 0)
                    check(icon.get("sizes") == f"{width}x{height}", f"site.webmanifest: sizes mismatch for {icon.get('src')}")
        except json.JSONDecodeError as exc:
            check(False, f"site.webmanifest: invalid JSON ({exc})")

    sitemap_text = load("sitemap.xml", "sitemap.xml")
    if sitemap_text is not None:
        try:
            tree = ET.fromstring(sitemap_text)
            namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = [node.text or "" for node in tree.findall("sm:url/sm:loc", namespace)]
            check(tree.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset", "sitemap.xml: root must be urlset")
            check(len(locs) == len(set(locs)), "sitemap.xml: duplicate URLs")
            check(set(locs) == {expected_url(page) for page in PAGES}, "sitemap.xml: URLs must match the six site pages")
            lastmods = [node.text or "" for node in tree.findall("sm:url/sm:lastmod", namespace)]
            check(len(lastmods) == len(locs) and all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) for value in lastmods), "sitemap.xml: every URL needs a YYYY-MM-DD lastmod")
        except ET.ParseError as exc:
            check(False, f"sitemap.xml: invalid XML ({exc})")

    robots = load("robots.txt", "robots.txt")
    if robots is not None:
        check("User-agent: *" in robots and "Allow: /" in robots, "robots.txt: must allow all crawlers")
        check(f"Sitemap: {BASE_URL}sitemap.xml" in robots, "robots.txt: must point to the absolute sitemap URL")

    workflow = load(".github/workflows/ci.yml", "ci.yml")
    if workflow is not None:
        check("python3 scripts/check_site.py" in workflow, "ci.yml: must run the site validator")
        check("node --check assets/js/theme.js" in workflow, "ci.yml: must syntax-check theme.js")
        check("deploy-pages" not in workflow and "upload-pages-artifact" not in workflow, "ci.yml: must not compete with the existing legacy Pages deployment")

    if errors:
        print(f"FAIL: {len(errors)} of {checks} checks failed", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1
    print(f"OK: {checks} checks passed across {len(parsed)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
