# For Brandon to confirm

Ordered by importance. Every default below is what the site does tonight; nothing here blocks a launch except item 1.

## 0. Done on 18 Dec 2026

- Contact email set (assembled in the browser, never plain text in the HTML).
- All unverified items in section 2 confirmed by Brandon and now shown.

## 0b. Done on 20 Dec 2026

- EC3 2022 is shown as a plenary talk and a Highly Rated and Plenary Paper.
- The MSU CCED webinar recording is now a video on /talks/ (starts at 12:06).
- SIA, Future of Construction, and the MIT, USC and TU Delft guest lectures are listed with the titles and dates from the CV; the vague placeholder entries are gone.
- New /cv/ page and a fuller /cv.json built from `data/cv.yaml`.

## 1. Before launch

1. **Public contact email.** `CONTACT_EMAIL` in `src/config.ts` is the placeholder `hello@example.com`. The four "work with me" buttons open a mail to it, assembled in the browser so the address never appears in the HTML. Replace it with the address you want public.
2. **Old site with private data.** `github.com/bsbyers/website` (2021 template, still public) contains your phone number, two email addresses and date of birth in `index.html`. Make it private or scrub it before this site launches; it will be one click away. Consider retiring or redirecting `bsbyers.github.io/website`.
3. **Pages setting.** In `bsbyers.github.io`: Settings → Pages → Source = "GitHub Actions", then merge to `main` (see `REPORT.md`).

## 2. Unverified items (hidden until you confirm)

Not on the site. Send a link, certificate or date for any you want shown:

1. icRS 2024 Best Young Scientist Oral Presentation Award (the talk itself is verified and shown).
2. HackZurich 2022 (the repository has no commits).
3. SIA (Swiss Society of Engineers and Architects) talk.
4. Future of Construction Symposium (which edition; talk or poster).
5. Guest lectures at MIT, USC, TU Delft and ETH (course, host, date for each).
6. Re-Win (windows for Ukraine): your role.
7. EC3 2022 is called a recorded conference presentation, never a "plenary". Confirm if it was a plenary slot.
8. MSU CCED webinar: a recording link would let it join the videos.
9. *Insieme* (Venice 2025): what you contributed. The site says only that the Biennale lists you as a contributor. It never mentions the Golden Lion, which went to the Bahrain Pavilion.

The sandbox homepage said "Past rooms: EC3 plenary, Holcim Foundation, SIA, MIT, TU Delft". That line now reads "EC3 (2022 and 2024), the Holcim Foundation Sounding Board, icRS 2024, and a Michigan State University CCED webinar."

## 3. Defaults used tonight (spec section 15)

| Question | Default used |
|---|---|
| Public contact email | Placeholder, obfuscated |
| License for essays and decks | CC BY-NC 4.0 (decided 20 Dec 2026) |
| *When Scarcity Inverts* v4 public? | Yes, at `/writing/when-scarcity-inverts/v4/`, marked "superseded" with a notice pointing to v5 |
| Unverified items | Hidden |
| Handwriting font | Cedarville Cursive. To swap in your own: add `BrandonHand.woff2` (an `@font-face` in `src/styles/tokens.css`) and change the one `--hand:` line there |
| Signature | Mrs Saint Delafield until a scanned SVG signature exists (replace the text in the footer `#sig` button with the SVG) |
| ORCID | Lists 13 of 35 works. Please update it: agents, OpenAlex and Semantic Scholar read ORCID. Missing items are listed in `website/data/publications_report.md`, section 6 |
| "Aesthetics of Reuse" | The LinkedIn original of 1 July 2022 is canonical; the Medium copy (2024) is listed as a cross-post |
| Shelf "why it matters" notes | Empty `why` fields in `src/data/shelf.json`; anything you write there appears on the page |
| Custom domain | None; `bsbyers.github.io` |

## 4. Things to check or supply

1. **Signing key (not generated).** Run `scripts/sign.sh` locally once you have an Ed25519 key (setup notes at the top of the script), and put the public key into `public/.well-known/did.json` in place of `PUBLIC_KEY_PLACEHOLDER`. Until then each essay page says "not yet signed".
2. **Timestamps.** The OpenTimestamps calendars were reachable: every essay version has a `proof.ots` with calendar attestations. The Bitcoin attestation is added by `ots upgrade`, which `scripts/hash_and_stamp.py` runs on every later build. Pages say "submitted"; they will say "anchored to Bitcoin" once upgraded.
3. **Third-party images in essays.** Images from your Medium and LinkedIn posts are now self-hosted (to avoid external requests). A few are third-party figures (for example the 10R diagram credited to zenbird.media in *Future of Living*). Check you are comfortable hosting them; otherwise remove them from `public/assets/writing/` and the page will link to the original instead.
4. **Image alt text.** Essay images published without alt text are labelled "Illustration from the original article". Real descriptions would be better; add them to the image syntax in the essay Markdown.
5. **Shelf metadata.** Titles were read from the photo; authors and first-publication years were filled in from general knowledge, not a source in the repository. Glance over the list on `/shelf/`. Only spines legible in the photograph are marked (49 books; ten were added on 20 Dec 2026, see below).
6. **Roles in `cv.json`.** Work entries are limited to what the data supports: FedTech (technology and ventures), Zurich Institute (co-founder), ETH Zurich CEA (doctoral researcher from September 2021, D.Sc. 2024), AECOM (engineer; Mosul Dam 2018 to 2019). Add dates, a postdoc role if you want it shown, and any FedTech or Zurich Institute talks.
7. **LinkedIn `updated` dates.** The three LinkedIn articles carry `updated: 2026-04-10` (a likely platform re-save). Set them to the publish date if you did not edit them that day.
8. **Exports for the full archive.** Run `scripts/import_linkedin.py` on a LinkedIn data export and `scripts/import_medium.py` on a Medium export (both tested on synthetic samples; output goes to `imports/`, which is git-ignored and never published).
9. **Holcim write-up.** Listed on `/writing/` as an external piece "by the Holcim Foundation"; its URL now redirects to their news listing. Confirm or remove.
10. **Spotify playlist names** are shown as you wrote them, minus emoji (the site uses none). The listening atlas places each travel playlist at an approximate centre of the place it names.

## 5. Added 20 Dec 2026, please check

1. **FedTech table wording.** `/writing/get-your-operational-technology-off-the-internet/` renders the article's figure as a table (Level, Dimension, Threat, Technical solution). Check the wording against your figure; it lives in `data/writing_index.json`.
2. **Derived plates.** Each essay's lead image is traced into an ink drawing (day) and an 8-bit pixel plate (night); papers and the FedTech piece get a small notebook sketch by topic instead, because their figures belong to the publishers. Two lead images are third-party (the 10 Rs diagram credited to zenbird.media in *Future of Living*, the Sarony photograph of Wilde, which is public domain). Replace any plate by editing `scripts/build_plates.py`.
3. **Shelf additions (20 Dec 2026).** Ten more legible spines were marked: Wizard of the Crow, Cradle to Cradle, Dune, The Only One Left, Bicycle/Race, The Immortal Class, My First Summer in the Sierra, The California Field Atlas, The Well-Tempered City, The Art of Connecting (author not legible, left blank). Authors and years are from general knowledge; please glance over them.
4. **Constellation.** Clusters are computed from your texts (seeded k-means over TF-IDF); books attach by citation in an essay or by Open Library subjects (`data/book_subjects.json`). 63 of 97 Goodreads books connect to nothing and are not drawn. Seed terms and subject keywords are at the top of `scripts/build_constellation.py`.
5. **Photos.** Originals now live in `assets-src/photos/` (not served); `scripts/build_photos.py` writes WebP 1x/2x and a dithered night plate for the seven photos in use. The four unused photos (`suit-waterfront`, `backpacking-snow`, `headshot-casual`, `exhibition-conversation`) were removed from the site; they remain in the repository's git history. Margins captions are placeholders ("on a summit", "the view from the ridge", "research, of a kind"); send places if you want them.
6. **Decks.** No Zenodo links or PDFs under `public/decks/` yet. Once they exist, each matching talk gets a "slides" link (CC BY-NC 4.0).
