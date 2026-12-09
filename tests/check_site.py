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


SCHOLAR_KEYS = {
    "ibragimov2026userstudies": "ibragimov2026user",
    "ibragimov2026sok": "ibragimov2026sok",
    "ibragimov2026multimodal": "ibragimov2026toward",
    "ibragimov2025pore": "ibragimov2025fingerprint",
    "wilson2024gaze": "wilson2024privacy",
    "ibragimov2024gait": "ibragimov2024unveiling",
}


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
        links = bio[0].select(tag="a")
        self.assertEqual([(text(a), a.attrs.get("href")) for a in links],
                         [("INDIE Lab", "https://indie.cise.ufl.edu/")])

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

    # --- Task 4: publications ---------------------------------------------
    def panels(self):
        return self.page.select("panel")

    def steps(self, panel):
        return [li for ul in panel.select("tl", tag="ul") for li in ul.children if getattr(li, "tag", None) == "li"]

    def test_publication_order(self):
        starts = ["Why User Studies", "SoK: Motion Data Privacy", "Toward Multimodal Privacy in XR",
                  "Fingerprint Pore Detection", "Privacy-Preserving Gaze Data Streaming", "Unveiling Gender Effects"]
        titles = [text(p.select("t")[0]) for p in self.panels()]
        self.assertEqual(len(titles), 6)
        for t, s in zip(titles, starts):
            self.assertTrue(t.startswith(s), t)

    def test_self_bolded_once_per_paper(self):
        for p in self.panels():
            a = p.select("a")[0]
            bolds = a.select(tag="b")
            self.assertEqual([text(b) for b in bolds], ["Azim Ibragimov"], text(a))
        self.assertTrue(text(self.panels()[4].select("a")[0]).startswith("Ethan Wilson"))

    def test_publication_links(self):
        def hrefs(p):
            return [a.attrs.get("href", "") for a in p.select(tag="a")]
        P = self.panels()
        expect = {
            0: ["https://arxiv.org/abs/2609.12415"],
            1: ["https://arxiv.org/abs/2609.00711",
                "https://github.com/azimIbragimov/SoK-Motion-Data-Privacy-in-Extended-Reality"],
            2: ["https://arxiv.org/abs/2506.13882", "https://ieeevr.org/2026/",
                "https://github.com/azimIbragimov/XR-Privacy-SDK"],
            3: ["https://arxiv.org/abs/2211.14716", "https://doi.org/10.1109/TBIOM.2025.3560655",
                "https://github.com/azimIbragimov/Fingerprint-Pore-Detection-A-Survey"],
            4: ["https://arxiv.org/abs/2402.07687", "https://doi.org/10.1109/TVCG.2024.3372032",
                "https://zenodo.org/records/10519537"],
            5: ["https://doi.org/10.1109/FG59268.2024.10582036", "https://github.com/azimIbragimov/gait-gender"],
        }
        for i, urls in expect.items():
            for u in urls:
                self.assertIn(u, hrefs(P[i]), (i, u))
        self.assertNotIn("ieeevr.org/2024", self.page.raw)

    def test_orals(self):
        orals = [(i, text(li.select("st")[0])) for i, p in enumerate(self.panels()) for li in self.steps(p)
                 if li.select("star")]
        self.assertEqual(orals, [(2, "Oral presentation at IEEE VR 2026, Daegu, South Korea."),
                                 (5, "Oral presentation at IEEE FG 2024, Istanbul, Türkiye.")])

    def test_oral_recordings(self):
        got = {i: [(text(a), a.attrs.get("href")) for a in li.select(tag="a") if text(a) == "recording"]
               for i, p in enumerate(self.panels()) for li in self.steps(p) if li.select("star")}
        self.assertEqual(got, {2: [("recording", "https://www.youtube.com/watch?v=OGPVIrfeoBk")],
                               5: [("recording", "https://www.youtube.com/watch?v=7VC46TYccCY")]})

    def test_oral_conference_links(self):
        got = {i: [a.attrs.get("href") for a in li.select(tag="a") if text(a) == "conference"]
               for i, p in enumerate(self.panels()) for li in self.steps(p) if li.select("star")}
        self.assertEqual(got, {2: ["https://ieeevr.org/2026/"], 5: ["https://fg2024.ieee-biometrics.org/"]})

    def test_step_kinds(self):
        def kind(li):
            d = li.select("dot")[0]
            return "star" if "star" in d.classes else "ok" if "ok" in d.classes else "pre"
        got = [[kind(li) for li in self.steps(p)] for p in self.panels()]
        self.assertEqual(got, [["pre"], ["pre"], ["pre", "ok", "star"], ["pre", "ok"], ["pre", "ok"], ["ok", "star"]])

    def test_buttons_live_on_arxiv_step(self):
        # Papers with an arXiv preprint keep every button (pdf, code, dataset, cite) on that step;
        # published steps carry only the publisher "view" link.
        for p in self.panels():
            steps = self.steps(p)
            if not steps[0].select("dot") or "ok" in steps[0].select("dot")[0].classes:
                continue  # no arXiv preprint (gait paper)
            for li in steps[1:]:
                if not "ok" in li.select("dot")[0].classes:
                    continue
                labels = [text(a) for a in li.select(tag="a")]
                self.assertIn(labels, ([], ["view"]), (p.attrs["id"], labels))
                self.assertFalse(li.select("cite", tag="details"), p.attrs["id"])

    def test_says_published_not_accepted(self):
        self.assertNotIn("Accepted", text(self.page.root))
        self.assertIn("Published in IEEE Transactions on Visualization and Computer Graphics, 2026.",
                      text(self.page.root))

    def test_no_empty_link_rows(self):
        for lk in self.page.select("lk"):
            self.assertTrue(lk.select(tag="a") or lk.select(tag="details"), "empty .lk row")

    def test_special_characters_render(self):
        for s in ("Türkiye", "Maurício", "VR Motion Privacy?"):
            self.assertIn(s, text(self.page.root))
        self.assertNotIn("&amp;amp;", self.page.raw)
        self.assertNotIn("&lt;i&gt;", self.page.raw)

    # --- Task 5: cite panels -----------------------------------------------
    def test_cite_blocks(self):
        P = self.panels()
        self.assertEqual(len(self.page.select("cite", tag="details")), 6)
        for p in P:
            key = p.attrs["id"].removeprefix("pub-")
            cites = p.select("cite", tag="details")
            self.assertEqual(len(cites), 1, key)
            d = cites[0]
            self.assertIn("lk", d.parent.classes, key)
            self.assertIs(d.parent, p.select("lk")[0], f"{key}: cite must be in the first link row")
            self.assertEqual(text(d.select(tag="summary")[0]), "cite")
            bib = text(d.select(tag="pre")[0])
            self.assertTrue(bib.startswith("@"), key)
            self.assertIn("title", bib)
            self.assertIn("Ibragimov", bib)
            self.assertIn("{" + SCHOLAR_KEYS[key] + ",", bib, "BibTeX must be Google Scholar's export")
            self.assertEqual(len(d.select("copy", tag="button")), 1)
        self.assertNotIn('href="#"', self.page.raw)
        self.assertIn('src="/assets/js/cite.js"', self.page.raw)

    def test_cite_panel_cannot_widen_page(self):
        # An open <details> is a flex item in .lk; without min-width:0 its <pre>
        # forces the page wider than a phone screen (seen at 375px: 702px wide).
        css = read("assets/css/site.css").replace(" ", "")
        rule = re.search(r"\.cite\[open\]\{([^}]*)\}", css)
        self.assertIsNotNone(rule)
        self.assertIn("min-width:0", rule.group(1))

    # --- Final review fixes -------------------------------------------------
    def test_year_labels_readable(self):
        css = read("assets/css/site.css").replace(" ", "")
        root = dict(re.findall(r"--([\w-]+):(#[0-9a-fA-F]{6})", css))
        m = re.search(r"\.tl\.edu\.yr\{[^}]*?(?<![-\w])color:([^;}]+)", css)
        self.assertIsNotNone(m)
        val = m.group(1)
        if val.startswith("var(--"):
            val = root[val[6:-1]]

        def lum(h):
            c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        a, b = sorted([lum(val), lum(root["paper"])], reverse=True)
        self.assertGreaterEqual((a + 0.05) / (b + 0.05), 4.5, val)

    def test_old_cv_aliases_redirect(self):
        for path in ("resume", "cv-json", "resume-json"):
            body = read(f"{path}/index.html")
            self.assertIn("/files/azim_ibragimov_cv.pdf", body, path)

    def test_docs_and_tests_not_published(self):
        for d in ("docs", "tests", "vendor"):
            self.assertFalse(os.path.exists(os.path.join(SITE, d)), d)


if __name__ == "__main__":
    unittest.main()
