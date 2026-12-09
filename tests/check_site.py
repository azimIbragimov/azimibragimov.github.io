"""Checks the built site in _site/. Run after `bundle exec jekyll build`:

    python3 -I -m unittest discover -s tests -p 'check_*.py' -v
"""
import os
import re
import unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "_site")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

BIO = ("I work on privacy-preserving mechanisms for eye tracking and body tracking in virtual and "
       "augmented reality, so immersive systems can use behavioral data without exposing who you are. "
       "I'm a member of the INDIE Lab.")


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    def select(self, css_class=None, tag=None, id=None):
        return [n for n in self.walk()
                if (css_class is None or css_class in n.classes)
                and (tag is None or n.tag == tag)
                and (id is None or n.attrs.get("id") == id)]


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def text(node):
    out = []
    for c in node.children:
        out.append(text(c) if isinstance(c, Node) else c)
    return re.sub(r"\s+", " ", "".join(out)).strip()


class Page:
    def __init__(self, raw):
        self.raw = raw
        b = _Builder()
        b.feed(raw)
        self.root = b.root

    def select(self, css_class=None, tag=None, id=None):
        return self.root.select(css_class, tag, id)

    text = staticmethod(text)


def read(rel):
    with open(os.path.join(SITE, rel), encoding="utf-8") as f:
        return f.read()


def load_page():
    return Page(read("index.html"))


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = load_page()

    # --- Task 2: skeleton -------------------------------------------------
    def test_header(self):
        p = self.page
        self.assertEqual(text(p.select(tag="title")[0]), "Azim Ibragimov")
        header = p.select("site-header", tag="header")
        self.assertEqual(len(header), 1)
        h = header[0]
        self.assertTrue(h.select("avatar", tag="img")[0].attrs["src"].endswith("/images/photo.jpg"))
        self.assertEqual(text(h.select(tag="h1")[0]), "Azim Ibragimov")
        self.assertEqual(text(h.select("role")[0]), "Ph.D. Student in Computer Science · University of Florida")
        hrefs = [a.attrs["href"] for a in h.select("contact")[0].select(tag="a")]
        self.assertEqual(hrefs, ["mailto:a.ibragimov@ufl.edu",
                                 "https://scholar.google.com/citations?user=lpnixtcAAAAJ&hl=en",
                                 "/files/azim_ibragimov_cv.pdf"])

    def test_bio(self):
        bio = self.page.select("bio", tag="p")
        self.assertEqual(len(bio), 1)
        self.assertEqual(text(bio[0]), BIO)
        self.assertNotIn("voice", text(bio[0]).lower())

    def test_sections_present(self):
        self.assertEqual(len(self.page.select(id="education", tag="section")), 1)
        self.assertEqual(len(self.page.select(id="publications", tag="section")), 1)

    def test_no_private_info(self):
        for dirpath, _, files in os.walk(SITE):
            for fn in files:
                if not fn.endswith((".html", ".xml", ".txt", ".css", ".js", ".json")):
                    continue
                with open(os.path.join(dirpath, fn), encoding="utf-8", errors="ignore") as f:
                    body = f.read()
                for bad in ("571", "Museum Road"):
                    self.assertFalse(bad in body, f"{bad!r} found in {os.path.relpath(os.path.join(dirpath, fn), SITE)}")

    def test_cname_kept(self):
        self.assertEqual(read("CNAME").strip(), "azimibragimov.com")

    def test_old_urls_redirect(self):
        for path, target in [("publications", "/"), ("talks", "/"), ("teaching", "/"),
                             ("portfolio", "/"), ("cv", "/files/azim_ibragimov_cv.pdf")]:
            body = read(f"{path}/index.html")
            self.assertIn('http-equiv="refresh"', body, path)
            m = re.search(r'content="0; url=([^"]+)"', body)
            self.assertIsNotNone(m, path)
            self.assertTrue(m.group(1).endswith(target) and
                            (target != "/" or m.group(1).rstrip("/").count("/") <= 2), (path, m.group(1)))

    def test_no_fixed_widths_over_viewport(self):
        css = read("assets/css/site.css")
        css = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
        for prop, val in re.findall(r"(?<![-\w])(width|min-width)\s*:\s*(\d+)px", css):
            self.assertLessEqual(int(val), 360, f"{prop}: {val}px")

    # --- Task 3: education ------------------------------------------------
    def test_education_progression(self):
        sec = self.page.select(id="education", tag="section")[0]
        lists = sec.select("edu", tag="ul")
        self.assertEqual(len(lists), 1)
        items = [li for li in lists[0].children if getattr(li, "tag", None) == "li"]
        self.assertEqual(len(items), 3)
        self.assertEqual([text(li.select("yr")[0]) for li in items], ["2023", "2026", "2028"])
        st = [text(li.select("st")[0]) for li in items]
        for s, prefix in zip(st, ["B.S.", "M.S.", "Ph.D."]):
            self.assertTrue(s.startswith(prefix), s)
        self.assertIn("magna cum laude", st[0])
        subs = [text(li.select("sub")[0]) for li in items]
        self.assertEqual(subs, ["University of South Florida · 2020 – 2023",
                                "University of Florida · 2023 – 2026",
                                "University of Florida · in progress, expected 2028"])
        self.assertEqual(["now" in li.classes for li in items], [False, False, True])
        self.assertTrue(items[2].select("pulse"))
        self.assertEqual([len(li.select("ok")) for li in items], [1, 1, 0])

    def test_docs_and_tests_not_published(self):
        for d in ("docs", "tests", "vendor"):
            self.assertFalse(os.path.exists(os.path.join(SITE, d)), d)


if __name__ == "__main__":
    unittest.main()
