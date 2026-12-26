"""Validate the site's search and download entry points (stdlib only)."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://notepadcp.com/"
PAGES = {"en": ("index.html", ORIGIN), "zh-CN": ("zh-cn.html", ORIGIN + "zh-cn.html")}
RELEASES = "https://github.com/cpnotepad/notepadcp/releases/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags, self.schema, self.titles = [], [], []
        self.jsonld = self.title = False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == "script":
            self.jsonld = attrs.get("type") == "application/ld+json"
        if tag == "title":
            self.title = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.jsonld = False
        if tag == "title":
            self.title = False

    def handle_data(self, data):
        if self.jsonld:
            self.schema.append(json.loads(data))
        if self.title:
            self.titles.append(data)

    def select(self, tag, **attrs):
        return [a for t, a in self.tags if t == tag
                and all(a.get(key) == value for key, value in attrs.items())]

    def one(self, tag, **attrs):
        items = self.select(tag, **attrs)
        assert len(items) == 1, (tag, attrs, len(items))
        return items[0]


def local_file(url):
    assert url.startswith(ORIGIN)
    path = ROOT / url.removeprefix(ORIGIN)
    assert path.is_file(), url
    return path


def check():
    assert (ROOT / "CNAME").read_text().strip() == urlparse(ORIGIN).netloc
    robots = RobotFileParser()
    robots.parse((ROOT / "robots.txt").read_text().splitlines())
    assert robots.site_maps() == [ORIGIN + "sitemap.xml"]
    sitemap = ET.parse(ROOT / "sitemap.xml")
    locs = [e.text for e in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert sorted(locs) == sorted(url for _, url in PAGES.values())
    names, descriptions, downloads = set(), set(), []
    for lang, (file, url) in PAGES.items():
        p = Page(ROOT / file)
        p.one("html", lang=lang)
        p.one("h1")
        assert len(p.titles) == 1 and "NotepadCP" in p.titles[0]
        names.add(p.titles[0])
        desc = p.one("meta", name="description")["content"]
        assert desc and p.one("meta", property="og:description")["content"] == desc
        descriptions.add(desc)
        assert p.one("link", rel="canonical")["href"] == url
        assert robots.can_fetch("Googlebot", url)
        assert not any("noindex" in a.get("content", "").lower()
                       for a in p.select("meta") if a.get("name", "").lower() in ("robots", "googlebot"))
        for k, v in {**{k: v for k, (_, v) in PAGES.items()}, "x-default": ORIGIN}.items():
            assert p.one("link", rel="alternate", hreflang=k)["href"] == v
        assert p.one("meta", property="og:url")["content"] == url
        assert p.one("meta", property="og:title")["content"] == p.titles[0]
        assert p.one("meta", name="twitter:card")["content"] == "summary_large_image"
        img = p.one("meta", property="og:image")["content"]
        assert img == p.one("meta", name="twitter:image")["content"]
        data = local_file(img).read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack(">II", data[16:24]) == tuple(
            int(p.one("meta", property="og:image:" + dim)["content"])
            for dim in ("width", "height"))
        assert len(p.schema) == 1 and p.schema[0]["@context"] == "https://schema.org"
        graph = {node["@type"]: node for node in p.schema[0]["@graph"]}
        assert graph["WebPage"]["url"] == url and graph["WebPage"]["inLanguage"] == lang
        assert graph["WebPage"]["mainEntity"]["@id"] == graph["SoftwareApplication"]["@id"]
        assert graph["WebPage"]["isPartOf"]["@id"] == graph["WebSite"]["@id"]
        assert graph["SoftwareApplication"]["downloadUrl"] == RELEASES + "latest"
        entry = p.one("a", hreflang="en" if lang == "zh-CN" else "zh-CN")
        assert entry["href"] == ("/" if lang == "zh-CN" else "zh-cn.html")
        targets = {a["href"] for a in p.select("a") if a.get("href", "").startswith(RELEASES + "download/")}
        assert len(targets) == 6
        assert all(re.fullmatch(r"v(\d+\.\d+\.\d+)/NotepadCP-\1-.+", t.split('/download/')[1]) for t in targets)
        downloads.append(targets)
        ids = {a["id"] for _, a in p.tags if "id" in a}
        for _, a in p.tags:
            for k in ["href", "src"]:
                val = a.get(k, "")
                if val.startswith("#"):
                    assert val[1:] in ids, val
                elif val and not urlparse(val).scheme and val != "/":
                    assert (ROOT / val).is_file(), val
    assert len(names) == len(descriptions) == 2
    assert downloads[0] == downloads[1]
    print("OK: bilingual HTML, canonicals, hreflang, robots, sitemap, JSON-LD, social previews and six release packages")


if __name__ == "__main__":
    check()
