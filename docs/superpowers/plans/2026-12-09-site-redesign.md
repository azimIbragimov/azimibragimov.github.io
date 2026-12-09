# Personal Site Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the academicpages template with a single Editorial-style page (photo, bio, education timeline, publication panels), built by GitHub Pages from two YAML data files.

**Architecture:** Plain Jekyll, no theme. One layout (`_layouts/home.html`) renders `index.html` from `_data/education.yml` and `_data/publications.yml`. One stylesheet, and one tiny JS file for copying BibTeX. A Python stdlib test suite parses the built `_site/index.html` and checks content and structure.

**Tech Stack:** Jekyll via the `github-pages` gem (legacy Pages build, whitelisted plugins only: `jekyll-redirect-from`, `jekyll-sitemap`), Liquid, hand-written CSS, vanilla JS, Python 3 `unittest` + `html.parser` for tests.

**Spec:** `docs/superpowers/specs/2026-12-09-site-redesign-design.md`. The visual reference is the approved mockup `/Users/azimibragimov/code/claude/.superpowers/brainstorm/mockups/simple-v2.html`. Copy its CSS values and markup structure; don't reinvent them.

## Global Constraints

- Work on the local branch `redesign`. **Never push and never merge to `master` without Azim's explicit OK.** Pushing to `master` publishes the site.
- Tag the current `master` as `pre-redesign` before changing anything. Don't push the tag without OK.
- Keep `CNAME` (`azimibragimov.com`), `images/favicon*`, `images/apple-touch-icon-180x180.png`, `files/azim_ibragimov_cv.pdf`, `files/azim_ibragimov_cv_two_page.pdf`.
- Plugins: only `jekyll-redirect-from` and `jekyll-sitemap`. No npm, no Node.
- Colors: paper `#faf7f2`, card `#fffdf9`, ink `#1f1b16`, ink2 `#3d362e`, muted `#7a7065`, rule `#e6dfd3`, accent `#9a3b1e`, ok-green `#4f6b3a`.
- Fonts: Fraunces (headings), Source Serif 4 (body), Inter (small labels), all from Google Fonts with `display=swap`. Fallbacks: `"Iowan Old Style", ui-serif, Georgia, serif` and `-apple-system, system-ui, sans-serif`.
- The site must never contain a phone number or street address. Don't add the strings `571` or `Museum Road` anywhere in the output.
- Copy is fixed by the spec. Role line: `Ph.D. Student in Computer Science · University of Florida`. The bio text is quoted in the spec's "Decided content" section.
- Placeholders for open items: the INDIE Lab name is plain text (no link) and the XR paper has no code link, until Azim answers.

## Review Focus

1. **Phone-width screens (375px):** the header stacks, long titles and author lists wrap, and nothing scrolls horizontally. Test: `test_no_fixed_widths_over_viewport` in Task 2, plus a manual check in Task 6.
2. **Papers with only one step and few links** (the two 2026 preprints): no empty link rows and no dangling timeline line. Test: `test_no_empty_link_rows` in Task 4.
3. **Special characters** (`?`, `:`, `Türkiye`, `Maurício`) must appear literally and not double-escaped as `&amp;`. Test: `test_special_characters_render` in Task 4.
4. **The self-bolding rule** must match exactly `Azim Ibragimov`, including when he's not the first author (gaze paper). Test: `test_self_bolded_once_per_paper` in Task 4.
5. **Old links** (`/publications/`, `/cv/`, `/talks/`, `/teaching/`, `/portfolio/`) must redirect, not 404. Test: `test_old_urls_redirect` in Task 2.

---

### Task 1: Toolchain, branch and baseline build

**Files:**
- Modify: `Gemfile`

**Interfaces:**
- Produces: the command `bundle exec jekyll build`, which writes `_site/`, and the branch `redesign`.

- [ ] **Step 1: Install Homebrew Ruby** (Azim approved installs on 2026-12-09). Run `brew install ruby`, then put `$(brew --prefix ruby)/bin` first on `PATH` for this session's commands. Expected: `ruby -v` reports 3.x.
- [ ] **Step 2: Tag and branch.** Run `git tag pre-redesign master && git switch -c redesign`. Expected: `git branch --show-current` prints `redesign`.
- [ ] **Step 3: Trim `Gemfile`** to `source "https://rubygems.org"`, `gem "github-pages", group: :jekyll_plugins`, `gem "webrick"`. Delete `Gemfile.lock` if present.
- [ ] **Step 4: Install.** Run `bundle config set --local path vendor/bundle && bundle install`. Expected: `Bundle complete!`. Add `vendor/`, `.bundle/` and `_site/` to `.gitignore`.
- [ ] **Step 5: Baseline build.** Run `bundle exec jekyll build`. Expected: `done in` with no errors. This proves the toolchain works before we change the site.
- [ ] **Step 6: Commit.** `git add Gemfile .gitignore && git commit -m "build: trim Gemfile to github-pages for local builds"`

### Task 2: Strip the template and build the page skeleton

**Files:**
- Delete: `_layouts/ _includes/ _sass/ _pages/ _posts/ _drafts/ _portfolio/ _publications/ _talks/ _teaching/ talkmap/ talkmap.py talkmap.ipynb talkmap_out.ipynb markdown_generator/ scripts/ .devcontainer/ Dockerfile docker-compose.yaml package.json CONTRIBUTING.md .github/workflows/scrape_talks.yml assets/ _data/ (all current files) files/paper*.pdf files/slides*.pdf files/bibtex1.bib`, and every file in `images/` except the favicons and the apple-touch icon.
- Create: `_config.yml` (replace), `_layouts/home.html`, `index.html`, `assets/css/site.css`, `images/photo.jpg` (copy of the mockup's `scholar-photo.jpg`), `redirects/old-pages.md`, `tests/check_site.py`, `README.md` (replace with 5 lines: how to add a paper and how to build).

**Interfaces:**
- Produces: in the built HTML, `<header class="site-header">` containing `img.avatar[src="/images/photo.jpg"]`, `h1` "Azim Ibragimov", `.role`, and `.contact` with three links. Also `p.bio`, and two empty `<section>` elements with ids `education` and `publications`, which Tasks 3 and 4 fill.
- Produces: `tests/check_site.py`, which exposes `load_page() -> Page`. `Page` wraps the parsed `_site/index.html` and offers `select(css_class) -> list[Node]` and `text(node) -> str`, where a Node has `.tag`, `.attrs` and `.children`. Later tasks add test methods to the same `SiteTests` class.

- [ ] **Step 1: Write the failing tests** in `tests/check_site.py` (a `unittest.TestCase` named `SiteTests`):
  - `test_header`: the title is `Azim Ibragimov`, the avatar src ends with `photo.jpg`, the contact links are `mailto:a.ibragimov@ufl.edu`, `https://scholar.google.com/citations?user=lpnixtcAAAAJ&hl=en` and `/files/azim_ibragimov_cv.pdf`.
  - `test_bio`: the bio text equals the spec's bio exactly, contains `INDIE Lab`, and does not contain `voice`.
  - `test_no_private_info`: the strings `571` and `Museum Road` don't appear anywhere in `_site/`.
  - `test_cname_kept`: `_site/CNAME` reads `azimibragimov.com`.
  - `test_old_urls_redirect`: each of `_site/publications/index.html`, `cv/`, `talks/`, `teaching/` and `portfolio/` exists and contains `http-equiv="refresh"`. `/cv/` points to `/files/azim_ibragimov_cv.pdf` and the rest point to `/`.
  - `test_no_fixed_widths_over_viewport`: `site.css` has no `width:` or `min-width:` above `360px` outside `max-width` rules.
  - `test_docs_and_tests_not_published`: `_site/docs` and `_site/tests` don't exist.
- [ ] **Step 2: Run and confirm failure.** Run: `bundle exec jekyll build && python3 -I -m unittest discover -s tests -p 'check_*.py' -v`. Expected: FAIL (the template is still there, so the header and bio are missing).
- [ ] **Step 3: Delete the template files** listed above with `git rm -r`.
- [ ] **Step 4: Write `_config.yml`.** Set `title: Azim Ibragimov`, `url: https://azimibragimov.com`, `plugins: [jekyll-redirect-from, jekyll-sitemap]`, `exclude: [docs, tests, README.md, Gemfile, Gemfile.lock, vendor]`. Set `author.email`, `author.scholar` and `author.cv` to the three link values above.
- [ ] **Step 5: Write the layout, page and redirects.**
  - `_layouts/home.html`: the HTML document head (meta description from the bio, Google Fonts link, `site.css`, favicon links) and a `<main>` with the header and bio markup from the mockup.
  - `index.html`: front matter `layout: home`.
  - `redirects/old-pages.md`: use `redirect_from` front matter to send `/publications/`, `/talks/`, `/teaching/` and `/portfolio/` to `/`. Send `/cv/` to the CV PDF with a second file, `redirects/cv.md`, that has `redirect_to`.
- [ ] **Step 6: Write `assets/css/site.css`.** Port the `<style>` block of `simple-v2.html` verbatim. Then replace the hex literals with CSS variables named as in Global Constraints.
- [ ] **Step 7: Run the tests.** Same command as Step 2. Expected: all tests in this task pass.
- [ ] **Step 8: Commit.** `git add -A && git commit -m "feat: replace academicpages template with single-page skeleton"`

### Task 3: Education timeline

**Files:**
- Create: `_data/education.yml`, `_includes/education.html`
- Modify: `_layouts/home.html` (include it in `#education`), `tests/check_site.py`

**Interfaces:**
- Produces: the data shape of `_data/education.yml`. It's a list, oldest first, of `{year: int, degree: str, field: str, school: str, range: str, status: done|current, honor: str?}`.
- Produces: the markup `ul.tl.edu > li` (with `li.now` for `current`), and inside each `li`: `.dot`, `.yr`, `.st` and `.sub`.

- [ ] **Step 1: Write the failing test `test_education_progression`.** It checks there are 3 `li`, and that the `.yr` texts are `["2023","2026","2028"]`. The `.st` texts must start with `B.S.`, `M.S.` and `Ph.D.`. The first contains `magna cum laude`. The `.sub` texts must contain `University of South Florida · 2020 – 2023`, `University of Florida · 2023 – 2026` and `University of Florida · in progress, expected 2028`. Only the last `li` has class `now`, and it has a `.dot.pulse`.
- [ ] **Step 2: Run and confirm it fails.** Expected: FAIL with 0 `li` found.
- [ ] **Step 3: Write `_data/education.yml`** with the three degrees from the spec, and **write `_includes/education.html`**, which loops over `site.data.education`. Done items get `.dot.ok` with `✓`, the current item gets `.dot.pulse`, and the honor renders in `<i>`.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.** `git commit -am "feat: education progression timeline from data file"` (run `git add` on the new files first)

### Task 4: Publication panels

**Files:**
- Create: `_data/publications.yml`, `_includes/publication.html`
- Modify: `_layouts/home.html` (loop the include inside `#publications`), `tests/check_site.py`

**Interfaces:**
- Produces: the data shape of `_data/publications.yml`. It's a list, newest first, of `{id: str, title: str, authors: [str], steps: [{kind: preprint|accepted|published|oral, text: str (may contain <i>), links: [{label: str, url: str}]}], bibtex: str}`. A step's `text` holds the venue inline, e.g. `Published in <i>IEEE Transactions on Visualization and Computer Graphics</i>, 2024.`
- Produces: the markup `div.panel#pub-{id}`, containing `.t`, `.a` (with `<b>` around the self name), `ul.tl > li` with `.dot` (no extra class for preprint, `ok` + `✓` for accepted/published, `star` + `★` for oral), `.st`, and `.lk` only when there are links. Task 5 relies on the `id`.

- [ ] **Step 1: Write the failing tests.**
  - `test_publication_order`: there are 6 panels, and their `.t` texts start with `Why User Studies`, `SoK: Motion Data Privacy`, `Toward Multimodal Privacy in XR`, `Fingerprint Pore Detection`, `Privacy-Preserving Gaze Data Streaming`, `Unveiling Gender Effects`, in that order.
  - `test_self_bolded_once_per_paper`: each `.a` has exactly one `<b>`, whose text is `Azim Ibragimov`. In the gaze panel the `.a` text starts with `Ethan Wilson`.
  - `test_publication_links`: for each spec table row, the hrefs are present. Check the `arxiv.org/abs/2609.12415`, `2609.00711`, `2506.13882`, `2211.14716` and `2402.07687` links, the three DOIs, `zenodo.org/records/10519537`, `ieeevr.org/2026/`, and the three GitHub repos (SoK, Fingerprint, gait-gender). The XR panel has no `code` link, and nothing links to `ieeevr.org/2024`.
  - `test_orals`: the oral step texts are `Oral presentation at IEEE VR 2026, Daegu, South Korea.` and `Oral presentation at IEEE FG 2024, Istanbul, Türkiye.`, exactly two orals, each in its own panel and each with a `.dot.star`.
  - `test_step_kinds`: the step sequence per panel is `[preprint]`, `[preprint]`, `[preprint, accepted, oral]`, `[preprint, published]`, `[preprint, published]`, `[published, oral]`, read from the dot classes.
  - `test_no_empty_link_rows`: no `.lk` element has zero `a` children.
  - `test_special_characters_render`: the raw HTML contains `Türkiye`, `Maurício` and `Privacy?`, and does not contain `&amp;amp;`.
- [ ] **Step 2: Run and confirm failure.** Expected: FAIL with 0 panels.
- [ ] **Step 3: Write `_data/publications.yml`** with all 6 entries, copying titles, authors, years, URLs and orals exactly from the spec table. Use full author names: `Kevin R. B. Butler` (XR paper), `Kevin Butler` (gaze), `Michael J. Proulx`, `Sai Deep Tetali`, `Maurício Pamplona Segundo`, `Sudeep Sarkar`, `Kevin Bowyer`, `Alina Vasina`, `Uliana Polshcha`, `Eric D. Ragan`. The BibTeX keys are `ibragimov2026userstudies`, `ibragimov2026sok`, `ibragimov2026multimodal`, `ibragimov2025pore`, `wilson2024gaze` and `ibragimov2024gait`. Use `@misc` with `eprint` for arXiv-only papers, `@article` for TVCG/T-BIOM, and `@inproceedings` for FG. Volume, number and pages come from the CV text in the spec.
- [ ] **Step 4: Write `_includes/publication.html`.** It renders the authors joined with `, `, using ` and ` before the last one. Wrap the name in `<b>` when it equals `Azim Ibragimov`. Output a step's `text` raw (it is trusted data) and the titles through Liquid's default escaping.
- [ ] **Step 5: Run.** Expected: all tests pass.
- [ ] **Step 6: Commit.** `git add -A && git commit -m "feat: publication panels with progression timelines"`

### Task 5: Cite panels (BibTeX + copy)

**Files:**
- Create: `assets/js/cite.js`
- Modify: `_includes/publication.html`, `_layouts/home.html` (add `<script src="/assets/js/cite.js" defer>`), `assets/css/site.css`, `tests/check_site.py`

**Interfaces:**
- Consumes: `div.panel#pub-{id}` and the `bibtex` field from Task 4.
- Produces: in each panel, the first `.lk` gets a `cite` element that is a `<details class="cite"><summary>cite</summary><pre>{bibtex}</pre><button class="copy" type="button">Copy</button></details>`. Other steps keep their own links but no second cite.

- [ ] **Step 1: Write the failing test `test_cite_blocks`.** It checks for 6 `details.cite` elements, one per panel. Each `pre` text starts with `@`, contains `title` and `Ibragimov`, and has the panel's key. Also check that no `href="#"` remains anywhere on the page.
- [ ] **Step 2: Run and confirm failure.**
- [ ] **Step 3: Implement.** The `<details>` element makes the cite panel work without JS. `cite.js` attaches a click handler to `.copy` that copies its sibling `pre.textContent` with `navigator.clipboard.writeText` and then sets the button text to `Copied` for 1.5 s. Style the open panel to match `pre` in the old mockup: background `#f1ece3`, a 1px border in the rule color, mono 12.5px.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.** `git add -A && git commit -m "feat: BibTeX cite panels with copy button"`

### Task 6: Visual check and hand-off

**Files:** none (fix-ups only, if the checks find problems)

- [ ] **Step 1: Serve and compare.** Run `bundle exec jekyll serve --port 4000` with `run_in_background` (or through a `.claude/launch.json` entry named `site`). Open it in the browser pane next to `simple-v2.html`. Expected: the same layout, colors and timelines. Fix any differences in `site.css`.
- [ ] **Step 2: Phone width.** Resize to the mobile preset (375×812). Expected: the header stacks, nothing scrolls sideways, and a cite panel opens and its Copy button works. Reset the viewport to desktop afterwards.
- [ ] **Step 3: Console.** `read_console_messages` with `onlyErrors`. Expected: none.
- [ ] **Step 4: Full test run.** Run `bundle exec jekyll build && python3 -I -m unittest discover -s tests -p 'check_*.py' -v`. Expected: all pass.
- [ ] **Step 5: Hand-off.** Report to Azim with a screenshot. Ask before: (a) merging `redesign` into `master` and pushing, which publishes the site; and (b) pushing the `pre-redesign` tag. Restate the open placeholders (INDIE Lab URL, XR code link, photo resolution).
