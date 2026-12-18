# Morning report: bsbyers.github.io, overnight build

Built 17 December 2026, unattended, from `website/BUILD_SPEC.md`. Branch `claude/bsbyers-site-build` of `bsbyers/claude-playground`, folder `site/` (the fallback in spec section 0: `bsbyers/bsbyers.github.io` was not attached to the session). Nothing was pushed to `main`, no pull request was opened, no repository was created.

## 1. What shipped

All eleven milestones are done, including the expendable ones (constellation, listening, shelf).

| Milestone | State |
|---|---|
| 1. Scaffold: Astro 7.5.2, tokens, self-hosted fonts, `Base.astro`, mode toggle, deploy workflow | done |
| 2. Home: faithful port of the sandbox, wired to data | done |
| 3. Writing: collection, index, essay template, versions, downloads, hashes, OpenTimestamps, RSS | done |
| 4. Papers (35 records, 35 record pages, BibTeX) and talks (verified items only, click-to-load video) | done |
| 5. Agent layer: `llms.txt`, `llms-full.txt`, `.md` twin for every page, `cv.json`, JSON-LD, robots, sitemap | done |
| 6. Work with me and margins | done |
| 7. Constellation, full page | done |
| 8. Listening: river, taste constellation, atlas, now in rotation, Voyager | done |
| 9. Shelf: hand-marked hotspots on 39 legible spines | done |
| 10. QA pass | done (results below) |
| 11. This report | done |

Routes in `dist/` (63 HTML pages, each with a `.md` twin):

- `/`, `/work-with-me/`, `/writing/`, `/papers/`, `/talks/`, `/constellation/`, `/shelf/`, `/listening/`, `/margins/`, `/colophon/`, `/404.html`
- `/writing/<slug>/` for 8 essays, and `/writing/<slug>/v<n>/` for all 9 published versions (*When Scarcity Inverts* v5 current, v4 superseded), each with `essay.md`, `essay.txt`, `cite.bib`, `essay.jsonld` and `proof.ots`
- `/papers/<id>/` for all 35 records
- `/llms.txt`, `/llms-full.txt`, `/cv.json`, `/feed.xml`, `/robots.txt`, `/sitemap-index.xml`, `/.well-known/did.json` (template), `/og.png`

Screenshots for the morning review: `site/qa/screenshots/` (60 files: 15 routes x paper and underlayer x desktop 1360 x 900 and iPhone 14). File names are `<route>--<mode>--<device>.jpg`.

All seven easter eggs work and are covered by tests: Konami code (toggle and toast), typing `entropy`, signature x 3 (letter), typing `voyager` (golden record; Spotify loads only when it opens; Esc or click outside closes), console greeting, the view-source comment ending *Ceci n'est pas un site web.*, and clicking the harmonograph to retune.

## 2. Preview and deploy

Preview locally:

```bash
cd site
npm ci
npm run dev            # http://localhost:4321
# or the production build:
npm run prebuild       # optional: refreshes derived data (needs python3 with pyyaml and pillow; ots optional)
npm run build && npx astro preview
```

`src/data/generated/`, `public/writing/`, `public/assets/` and `public/cv.json` are committed, so `npm run build` works without Python or network.

Deploy:

1. Create `bsbyers/bsbyers.github.io` (public).
2. Move the folder with its history: from `claude-playground`, `git subtree split --prefix site -b site-only`, then push `site-only` to the new repository's `main`.
3. In the new repository: Settings → Pages → Source = "GitHub Actions". The workflow at `.github/workflows/deploy.yml` builds and deploys on every push to `main`.
4. Before that first push: set `CONTACT_EMAIL` in `src/config.ts` (see `CONFIRM.md`).

## 3. Check results (final build)

| Check | Result |
|---|---|
| `npm run prebuild && npm run build` | green; prebuild is deterministic (a second run changes no committed file) |
| `npx html-validate "dist/**/*.html"` | 0 errors (config in `.htmlvalidate.json`: recommended preset; inline `style` allowed for card tilt and hotspot positions) |
| `node scripts/check_links.mjs dist` | 63 pages: every internal link and anchor resolves; every page has its `.md` twin and declares it |
| `node scripts/check_jsonld.mjs dist` | 140 JSON-LD blocks parse, required fields present (Person, WebSite, ScholarlyArticle, Dataset, VideoObject, Service x 4, ExhibitionEvent, PodcastEpisode, CollectionPage, ItemList) |
| `node scripts/check_copy.mjs dist` | no em or en dashes, exclamation points, emoji or banned words in site copy; no e-mail address in the output |
| `npx playwright test --trace off` | 102 passed: 30 smoke tests (15 routes x 2 modes: status, no console errors, no external requests on load, axe), 12 behaviour tests (eggs, mode memory, filters, mail link), 60 screenshots |
| axe-core (WCAG 2.0 to 2.2 A and AA) | 0 serious or critical issues on all 15 tested routes, both modes |
| Lighthouse 13.9 (mobile defaults) | home 100 / 100 / 100 / 100; essay *Circular Economy is about Mitigating Entropy* 100 / 100 / 100 / 100; essay *When Scarcity Inverts* 100 / 100 / 100 / 92 (performance / accessibility / best practices / SEO) |
| Home weight | 26 KB transferred before fonts (HTML, CSS, JS); fonts 371 KB, Latin and Latin Extended subsets, `font-display: swap` |
| Layout shift | CLS 0.006 on home, at most 0.05 on essays |
| Importers | `npm run test:importers`: Medium and LinkedIn importers pass on synthetic samples |

The one SEO deduction on *When Scarcity Inverts* is Lighthouse's "links do not have descriptive text": the essay's own reference list uses bare URLs as link text. That is your published text, so it was left exactly as written.

## 4. Skipped, failed, or different from the spec

- **Nothing was blocked by the network.** Fontsource (npm), Project Gutenberg, the OpenTimestamps calendars, the Medium, LinkedIn and Zurich Institute image hosts, and YouTube thumbnails were all reachable. Google Fonts was not used at all.
- **Timestamps are "submitted", not yet "anchored".** All 9 essay versions have `proof.ots` files with calendar attestations. Bitcoin confirmation takes hours; later builds run `ots upgrade` automatically.
- **Signatures**: not generated, by design. `scripts/sign.sh` and the `did.json` template are ready for you.
- **Milestone commits.** Milestones 2 to 6 were committed together in one green commit (each later milestone's pages were needed for the home page's links to resolve). Every commit on the branch builds green.
- **Screenshots** are JPEG at device scale 2 on the phone, and long pages are cut at 5000 px; full-resolution captures of the longest essays exceeded Chromium's screenshot limit.
- **The constellation** shows the 40 most frequent co-authors, not all 78 (the rest share one paper each and are listed on the papers page).
- **External essay images were downloaded and self-hosted**, so that pages make no external requests; check the rights note in `CONFIRM.md`.

## 5. For you to confirm (full list in `CONFIRM.md`)

1. Set the public contact email (placeholder `hello@example.com` today).
2. Scrub or privatize `github.com/bsbyers/website`: it holds your phone number, emails and date of birth.
3. Set Pages to "GitHub Actions" in the new repository and merge.
4. Confirm or supply evidence for the nine hidden items (icRS award, HackZurich, SIA, Future of Construction, guest lectures, Re-Win, EC3 plenary, MSU recording, your *Insieme* role).
5. Update ORCID (13 of 35 works).
6. Generate the signing key and fill `did.json`.
7. Check the self-hosted third-party images and the generic alt text on essay images.
8. Glance over shelf authors and years, and fill the "why it matters" notes if you like.
9. Add dates and any missing roles to `cv.json` via `scripts/build_cv.py`.
10. Your handwriting font and scanned signature, when ready (one-line swap).

## 6. Decisions made where the spec was silent (full list in `DECISIONS.md`)

- Built in `site/` with a self-contained copy of the inputs, ready for `git subtree split`.
- Essay images self-hosted as WebP (14 MB became 2.4 MB); downloads keep the original URLs.
- "Version n of N" counts to the highest version number; v1 to v3 shown as internal drafts.
- Dek and dialectic shown above the essay; the duplicate first line and Summary section are not repeated in the rendered body (the Markdown file is unchanged).
- Grey label colour darkened a touch in both modes to keep AA contrast on the darker paper.
- Paper topics: eight plain-language groupings assigned by hand instead of OpenAlex's noisy labels.
- The constellation and taste map are laid out at build time with d3-force; no runtime d3.
- Shelf: the photo hotspots serve pointers; a list of title buttons serves keyboards and screen readers.
- Agent notes say only true things: no claim of timestamps before they exist, no "written by hand" line.
- The letter egg gained a one-line P.S. linking the Letter writing music playlist.
