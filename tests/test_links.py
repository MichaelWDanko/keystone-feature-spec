"""Check local links and versioned GitHub destinations without a network."""

import html
import re
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
REPO = "MichaelWDanko/keystone-feature-spec"
GITHUB = f"https://github.com/{REPO}"
RAW = f"https://raw.githubusercontent.com/{REPO}"
ARCHIVE = f"{GITHUB}/archive/refs/tags/v{VERSION}.zip"
PROMPT = f"{RAW}/v{VERSION}/agent-prompt.md"


def published_documents():
    yield from ROOT.glob("*.md")
    yield from (ROOT / "site").glob("*.html")
    yield ROOT / "site/README.md"
    for folder in ("feature-spec", "examples", "docs"):
        for path in (ROOT / folder).rglob("*.md"):
            if "proposals" in path.parts or path.parent == ROOT / "examples/invalid/feature-spec":
                continue
            yield path


def outside_fences(path):
    content = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        return content
    # Both the embedded specification and its fenced examples are literal text.
    return re.sub(r"(?ms)^ *(```+|~~~+)[^\n]*\n.*?^ *\1 *$", "", content)


def prose(path):
    return re.sub(r"`[^`\n]*`", "", outside_fences(path))


def fragments_for(path):
    if path.suffix == ".html":
        return set(re.findall(r'\bid="([^"]+)"', outside_fences(path)))
    headings = re.findall(r"(?m)^#{1,6} +(.+)$", outside_fences(path))
    return {re.sub(r"[^\w -]", "", h.lower()).strip().replace(" ", "-") for h in headings}


class LinkTests(unittest.TestCase):
    def test_archive_and_copied_url_match_release(self):
        home = (ROOT / "site/index.html").read_text(encoding="utf-8")
        self.assertIn(f'href="{ARCHIVE}"', home)
        self.assertIn(f"]({ARCHIVE})", prose(ROOT / "README.md"))
        self.assertEqual(re.findall(r'data-copy-url="([^"]*)"', home), [PROMPT])
        self.assertIn(f'href="{GITHUB}/blob/v{VERSION}/agent-prompt.md"', home)

    def test_rendered_specification_is_current(self):
        result = subprocess.run(
            [sys.executable, "-B", "scripts/render_specification.py", "--check"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def check_link(self, source, link):
        parsed = urlsplit(link)
        if link.startswith(f"{GITHUB}/archive/"):
            self.assertEqual(link, ARCHIVE)
            return
        for prefix in (f"{RAW}/", f"{GITHUB}/blob/", f"{GITHUB}/tree/"):
            if link.startswith(prefix):
                release = f"{prefix}v{VERSION}/"
                self.assertTrue(link.startswith(release), f"expected {release}")
                target = ROOT / unquote(urlsplit(link[len(release):]).path)
                break
        else:
            if parsed.scheme or parsed.netloc:
                return
            target = source.parent / unquote(parsed.path) if parsed.path else source
        target = target.resolve()
        self.assertTrue(target.is_relative_to(ROOT), "link escapes repository")
        self.assertTrue(target.exists(), "missing destination")
        if parsed.fragment:
            self.assertIn(unquote(parsed.fragment), fragments_for(target))

    def test_published_links_and_fragments_resolve(self):
        for source in sorted(published_documents()):
            if source.suffix == ".html":
                links = re.findall(r'\b(?:href|data-copy-url)="([^"]+)"', outside_fences(source))
            else:
                links = re.findall(r"\[[^]]*\]\(([^)\s]+)\)", prose(source))
            for link in links:
                with self.subTest(source=str(source.relative_to(ROOT)), link=link):
                    self.check_link(source, html.unescape(link))


if __name__ == "__main__":
    unittest.main()
