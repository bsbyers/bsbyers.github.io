# Decisions made where the spec was silent

Each entry: what was decided, and why. Newest at the bottom of each section.

## Build and layout

- **Location.** `bsbyers/bsbyers.github.io` is not attached to this session, so the site is built in `claude-playground/site/` on branch `claude/bsbyers-site-build` (spec section 0 fallback). Move it later with `git subtree split --prefix site -b site-only` and push that branch to the new repository.
- **Astro 7.5.2** (latest stable on 17 December 2026), static output, `trailingSlash: 'always'`, directory URLs. No UI framework.
- **Inputs are copied into `site/`** (`data/`, `src/content/writing/`, `public/assets/shelf.jpg`) so the folder is self-contained after a subtree split. `data/spotify.json` (4.8 MB) is a build input only; nothing under `public/` contains it.
- **The deploy workflow sits at `site/.github/workflows/deploy.yml`.** It does nothing inside claude-playground (workflows only run from the repository root) and becomes active once the folder is the root of `bsbyers.github.io`.
- **Fonts.** Fontsource packages, Latin and Latin Extended subsets only, `font-display: swap`. Fallback faces with `size-adjust` (Georgia, Courier New) limit layout shift.
- **Contrast.** `--ink-2` on paper is `#635b4f` instead of the sandbox `#6a6255`, and on the underlayer `#9a9382` instead of `#8d8676`. Both nudges keep small grey labels above WCAG AA (4.5:1) on `--paper-2` as well as `--paper`. The look is unchanged to the eye.
- **Mode storage.** The chosen mode is stored in `localStorage` under `bsb-mode`. An inline script in `<body>` applies it before first paint, so there is no flash of paper for underlayer visitors.
- **Overlays** (letter, golden record) are real dialogs: `role="dialog"`, `aria-modal`, a visible close button, focus trapped inside, Esc and click-outside close, focus returns to where it was.
- **Typing eggs** ignore keystrokes in inputs, text areas, selects and content-editable elements.

## Writing pipeline

- **Essay images are self-hosted.** Remote images in the essays (Medium CDN, LinkedIn media, zurichinstitute.org) are downloaded once at prebuild, re-encoded as WebP at most 1200 px wide (14 MB became 2.4 MB), and committed under `public/assets/writing/<slug>/`. Pages make no external requests. The downloadable `essay.md` keeps the original URLs exactly as published.
- **Downloadable front matter.** `essay.md` carries title, subtitle, author, ORCID, date, version, permalink, original source and URL, cross-posts, tags, summary, dek and dialectic where present, license, and `sha256_body`. Dropped as internal: `notes`, change logs, `visibility`, `site_status`, `word_count`, `canonical: self`.
- **Single-version essays also get `/v1/`**, so every essay has a stable versioned permalink. `/writing/<slug>/` always shows the latest version.
- **Version numbering.** "Version n of N" uses the highest published version number (v4 of 5, v5 of 5), not the count of public files; v1 to v3 appear in the rail as "internal drafts", as the v4 front matter says.
- **Dek and Summary.** When an essay has a `dek` and a `dialectic` in its front matter, the page shows them in the title block and the dialectic grid, and the duplicate italic first line and "Summary" section are not repeated in the body. The downloadable `essay.md` keeps the body unchanged.
- **Section numerals** (I., II., ...) are added by CSS only for dialectic essays, and skip "So what", "About this essay" and "References".
- **Heading outline.** Essays whose sections start at `###` are promoted one level when rendered (so the page outline is valid); the Markdown source is untouched.
- **Canonical URL** of `/writing/<slug>/` points to the versioned permalink of the latest version.
- **Citation box** shows the permalink as plain text (not a link) so that it copies cleanly.
- **Concordance v1** (`scripts/concordance.py`): Gutenberg texts are cached in `.cache/` (not committed); proper nouns are dropped by a capitalization test plus a stoplist; a shared term must appear at least 3 times in both texts; display words are the most frequent surface form in the essay, not the crude stem. Falls back to `data/concordance.json` if Gutenberg is unreachable (it was reachable tonight).

## Pages

- **Home.** A faithful port. Threads link their example works to real paper pages; thread iv links *When Scarcity Inverts* v5 and the MIT SPR article. The constellation teaser shows concepts and canon only; the full map adds people.
- **Papers.** Topic chips use eight plain-language site topics assigned by hand in `scripts/build_publications.py` (OpenAlex topic labels are shown nowhere because they are noisy, e.g. "Recycled Aggregate Concrete Performance" on a passport paper). Rows are native `<details>` elements, so they work without JavaScript.
- **Talks.** Grouped as recorded videos, talks, exhibition, podcasts, press, projects and code. YouTube thumbnails are self-hosted; the iframe (youtube-nocookie.com) is created only on click.
- **Work with me.** Four doors with three proof points each, all from verified data; JSON-LD `Service` x 4. The mail buttons carry the address reversed in data attributes and build the `mailto:` on hover, focus or click.
- **Constellation.** Build-time d3-force layout, then nodes are spread evenly around four elliptical rings (concepts, co-authors, kindred, canon) keeping the layout's order, so labels stay legible. 40 most frequent co-authors are drawn (the other 38 share one work each and are on the papers page). Lists below the figure carry the same data. Canon nodes have anchors `#g-<gutenberg id>` used by the essay chips and the shelf.
- **Shelf.** The photo is shown cropped to the book shelves; a link opens the whole alcove. The photo hotspots are pointer-only (`aria-hidden`), and the list of title buttons beside it is the keyboard and screen-reader route (this also satisfies the WCAG 2.2 target-size rule, which narrow spines cannot). The shelf photo was rotated per its EXIF orientation and saved without metadata (it had no GPS data).
- **Listening.** Streamgraph of each year's additions by cluster (years with fewer than 20 additions are omitted); taste constellation of the 150 artists with most tracks, linked by co-occurrence in playlists (top 600 pairs), laid out at build time; listening atlas on a Natural Earth 110 m outline (from the `world-atlas` npm package, rendered to one SVG path at build time). Spotify embeds load only when a place is chosen. Emoji are stripped from playlist names. Each figure has a table twin.
- **Margins.** All seven allowed facts as cards (the home page shows the first six, as in the sandbox), plus the Letter writing music playlist link. The letter egg gained a one-line P.S. linking that playlist, as the music map suggested.
- **404** uses a small static harmonograph in the corner.
- **Colophon** explains provenance, verification, the concordance method, and AI assistance in plain words.

## Agent layer

- `.md` twins are produced after the build by `scripts/build_md_twins.mjs` (Turndown over each page's `<main>`, links made absolute). Essay pages instead copy their exact `essay.md`, declared by `<meta name="md-source">`.
- `/llms.txt`, `/llms-full.txt` and `/feed.xml` are Astro endpoints built from the generated JSON. `/cv.json` is JSON Resume extended with `publications`, `talks` and `writing`.
- Agent notes keep the sandbox wording, minus the claim of a timestamp on every file (true only once proofs exist) and the phrase "A human wrote this note by hand, more or less" (not literally true). Each page adds one honest page-specific line.

## Checks

- `scripts/check_copy.mjs` allows a dash only inside text marked `data-original` or text that matches Brandon's own titles, paper titles and abstracts, venues, or quoted canon sentences. Everything else (UI copy, alt text, titles, meta descriptions) must have none.
- Screenshots are JPEG (quality 55). Phone shots use the iPhone 14 profile at device scale 2 instead of 3, and pages taller than 5000 px are captured to their first 5000 px; full-resolution essay captures exceeded Chromium's encoder limit.
