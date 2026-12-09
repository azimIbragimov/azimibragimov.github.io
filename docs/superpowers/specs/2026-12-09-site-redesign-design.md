# Personal site redesign: design

Date: 2026-12-09
Repo: `azimibragimov/azimibragimov.github.io` (branch `master`, served at azimibragimov.com)
Approved mockup: `/Users/azimibragimov/code/claude/.superpowers/brainstorm/mockups/simple-v2.html` (outside this repo)

## Intent

The site should look distinctive and polished without feeling like marketing. It is for two readers:

- **Faculty hiring committees**, who need to grasp Azim's research identity and publication record in about 30 seconds.
- **People who saw a talk or paper**, who want the PDF, code or citation in one click.

Azim's own summary: everything it needs is a picture, a brief description, education and publications.

## Goals

- One page with these sections, in this order: a header (photo, name, role, contact links), a short bio, education, publications.
- The "Editorial" look: warm paper background (`#faf7f2`), serif headings (Fraunces, falling back to Iowan Old Style or Georgia), a serif body (Source Serif 4), and a single rust accent (`#9a3b1e`).
- **Education as one progression timeline, oldest first:** B.S. (USF, 2020–2023, magna cum laude) → M.S. (UF, 2023–2026) → Ph.D. (UF, in progress, expected 2028). Completed steps get a check dot. The current step gets a pulsing accent dot, and the line deepens into it.
- **Publications as panels (nair.me style).** Each card shows the title, then the authors with Azim in bold, then a small vertical timeline of the paper's history: arXiv preprint, accepted/published, oral presentation with conference and city. Each step carries its own links (view, pdf, code, dataset, conference, cite).
- Content lives in data files, so adding a paper means editing YAML, not HTML.

## Non-goals and anti-goals

- No separate project pages, research-theme blocks, stats rows, hero slogans or funder logos. These were tried and rejected as "too marketing".
- No blog, talks map, teaching or portfolio pages.
- No phone number or street address on the site (both are in the CV, but stay off the page).
- Out of scope: `https://www.azimibragimov.com` loads fine. Only the bare `azimibragimov.com` (the GitHub Pages redirect target) returned a Cloudflare 522 on 2026-12-08. That is a DNS/proxy setting, not site code.

## Constraints

- GitHub Pages builds the site from `master` in **legacy mode** (the `github-pages` gem), so we can only use Jekyll and its whitelisted plugins. There is no custom Actions build.
- `CNAME` (azimibragimov.com) must be kept.
- No Jekyll on this Mac, and the system Ruby is 2.6, which is too old. Azim approved installing Homebrew Ruby and gems for local preview (2026-12-09).
- No Node.js, so the build must not depend on JS tooling.

## Approaches considered

1. **Restyle the existing academicpages template.** Least disruptive, but its sidebar layout and CSS would fight the design on every element.
2. **Replace the template with a small custom Jekyll site in the same repo. (Chosen.)** It has one layout, one stylesheet and two data files. GitHub Pages still builds it, and editing stays plain text.
3. **Move to Astro or al-folio.** Astro needs Node and an Actions pipeline, and al-folio has its own recognizable template look.

Option 2 was recommended. The design then shrank to a single page, which makes option 2 even simpler and leaves no reason to keep the template.

## Decided content

**Header:** photo from Google Scholar (256×256, the largest available). Name: Azim Ibragimov. Role: "Ph.D. Student in Computer Science · University of Florida". Links: email `a.ibragimov@ufl.edu`, Google Scholar, CV (`files/azim_ibragimov_cv.pdf`).

**Bio:** "I work on privacy-preserving mechanisms for eye tracking and body tracking in virtual and augmented reality, so immersive systems can use behavioral data without exposing who you are. I'm a member of the INDIE Lab." Voice interfaces were removed.

**Publications**, newest first. All facts were verified against arXiv, DOIs, the Jain Lab news pages and Google Scholar.

| # | Paper | Timeline steps |
|---|---|---|
| 1 | Why User Studies and Participant Experience Reporting Matter for VR Motion Privacy? (Ibragimov, Ragan) | arXiv 2026 ([2609.12415](https://arxiv.org/abs/2609.12415)) |
| 2 | SoK: Motion Data Privacy in Extended Reality (Ibragimov, Vasina, Polshcha, Ragan) | arXiv 2026 ([2609.00711](https://arxiv.org/abs/2609.00711)); code: SoK-Motion-Data-Privacy-in-Extended-Reality |
| 3 | Toward Multimodal Privacy in XR: Design and Evaluation of Composite Privatization Methods for Gaze and Body Tracking Data (Ibragimov, Wilson, Butler, Jain) | arXiv 2025 ([2506.13882](https://arxiv.org/abs/2506.13882)) → accepted, IEEE TVCG 2026 → oral, IEEE VR 2026, Daegu, South Korea |
| 4 | Fingerprint Pore Detection: A Survey (Ibragimov, Pamplona Segundo) | arXiv 2022 ([2211.14716](https://arxiv.org/abs/2211.14716)) → IEEE T-BIOM 2025 ([doi](https://doi.org/10.1109/TBIOM.2025.3560655)); code: Fingerprint-Pore-Detection-A-Survey |
| 5 | Privacy-Preserving Gaze Data Streaming in Immersive Interactive VR (Wilson, Ibragimov, Proulx, Tetali, Butler, Jain) | arXiv 2024 ([2402.07687](https://arxiv.org/abs/2402.07687)) → IEEE TVCG 2024 ([doi](https://doi.org/10.1109/TVCG.2024.3372032)); dataset on Zenodo. (No oral: Ethan Wilson presented it; Azim chose to leave it off.) |
| 6 | Unveiling Gender Effects in Gait Recognition Using Conditional-Matched Bootstrap Analysis (Ibragimov, Pamplona Segundo, Sarkar, Bowyer) | IEEE FG 2024 ([doi](https://doi.org/10.1109/FG59268.2024.10582036)); code: gait-gender → oral, IEEE FG 2024, Istanbul, Türkiye |

## How it's built

- **`_data/education.yml`**: a list of degrees with year, degree, field, school, range, status (`done` or `current`) and an optional honor.
- **`_data/publications.yml`**: a list of papers with title, authors (Azim's name marked for bolding) and `steps`. Each step has a kind (`preprint`, `published`, `accepted`, `oral`), its text, and a list of links (label and url). Each paper also has a `bibtex` string.
- **`index.html`**: a single Liquid layout renders the header, bio, education and publications from those two files.
- **`assets/css/site.css`**: one hand-written stylesheet, matching the mockup.
- **`cite` link:** opens that paper's BibTeX in a small inline panel with a copy button. This needs a few lines of plain JS and no libraries.
- **Removed:** the academicpages template (`_layouts`, `_includes`, `_sass`, `_pages`, sample collections, `talkmap*`, `markdown_generator`, `scripts`, Docker files, `package.json`, the scrape_talks workflow, unused images and sample files). `CNAME`, favicons, the CV PDFs and the needed photo are kept. Old URLs like `/publications/` and `/cv/` redirect to `/` (or to the CV PDF) via `jekyll-redirect-from`, so existing links don't 404.
- **Previous version:** stays in git history, and gets a `pre-redesign` tag so it's easy to get back to.

## Left to the builder (marked calls)

- **My call:** BibTeX for each paper is generated from the metadata above, in standard `@article`/`@inproceedings`/`@misc` form.
- **My call:** `docs/` is excluded from the Jekyll build so this spec isn't published.
- **My call:** the page works without JS (only the cite panel needs it) and on mobile (the header stacks below 560px).

## Open items for Azim (placeholders until answered)

- The INDIE Lab URL (otherwise the lab name is plain text).
- The XR paper's code link. The suggestion is XR-Privacy-SDK.
- A higher-resolution photo, if wanted.
