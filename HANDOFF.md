# Handoff: queued work for bsbyers.github.io

**Status, 21 Dec 2026: done.** Sections A to G are built and live, plus Brandon's handwriting font and signature from his Calligraphr sheets. Open items are in `CONFIRM.md` (section 5) and under "Still waiting on Brandon" below, minus the font sheet and signature, which have arrived.

Written 20 Dec 2026. Everything Brandon approved and is waiting to be built. This file replaces the scheduled reminders in the earlier chat. Read it with `README.md`, `REPORT.md`, `CONFIRM.md` and `DECISIONS.md`; the original brief is `website/BUILD_SPEC.md` on branch `claude/awesome-ptolemy-s3vka7` of `bsbyers/claude-playground`.

## Ground rules

- Repo: `bsbyers/bsbyers.github.io`. Push straight to `main`, no pull request. Every push deploys to https://bsbyers.github.io via GitHub Actions.
- Before each push: `npm run prebuild && npm run build && node scripts/check_links.mjs dist && node scripts/check_jsonld.mjs dist && node scripts/check_copy.mjs dist`.
- Commit and push after each section below. Keep it token-light.
- Voice: zero em-dashes, no hype, no exclamation points or emoji. Brandon's own text stays as written (fix only obvious typos).
- Truth: only verified facts. Sources of truth in `data/`: `cv.yaml` (full CV, sanitized), `publications.json`, `talks_press.json`, `goodreads.json`, `spotify.json`, `coauthors.json` (use only for the Erdős search).
- Privacy: never publish phone, postal address, a plain-text email, drafts, or Google Drive material. Contact is `CONTACT_EMAIL` in `src/config.ts`, assembled in the browser.

## A. Purge (repo `bsbyers/claude-playground`, public)

Remove `website/content/drafts/2026-10-16-the-espionage-paradox-outline.md` from every commit on branches `claude/awesome-ptolemy-s3vka7` and `claude/bsbyers-site-build` (commits f0ba54f to 971a704). Replace earlier versions of `website/data/writing_index.json`, `website/data/writing_report.md` and `website/sandbox/assets/when-scarcity-inverts.v5.md` with their clean versions from the current tip. Use `git filter-repo` in a scratch clone, verify with `git log -S`, force-push with lease. Tell Brandon GitHub may still serve old commits by SHA until GitHub Support purges cached views.

## B. Copy and settings

1. Replace these lines with Brandon's words:
   - Shelf intro: "The shelves are reclaimed timber. The books are the ones I kept or received, perhaps a bit of tsundoku."
   - Margins: "I still love to write letters by hand. This is what is usually playing in the background while I do: Glass, Richter, Satie, Jóhann Jóhannsson, and a little Aphex Twin." and "If you would like a letter, send me one first and I promise I'll respond."
   - Listening intro: "I collect and curate playlists: nearly one hundred playlists, over 12,000 tracks. Below is what they add up to. The paper side of this site is scored by classical, jazz and folk; the underlayer, by electronic music."
2. License: CC BY-NC 4.0 for essays and decks (front matter, footer, colophon, cite box, JSON-LD).
3. Bio: use Brandon's LinkedIn summary where a bio fits (homepage, work-with-me, cv.json): "Dr. Brandon Byers drives progress in upscaling deep tech across the future of heavy industries. As a Technology & Venture Consultant at FedTech he is involved in technology scouting and commercialization across governmental, academic, and private sectors. His technical background spans field engineering with AECOM, including onsite work at Mosul Dam in Iraq, through doctoral research at ETH Zurich, equipping him as a comprehensive anticipatory design scientist (a nod to Buckminster Fuller) with field and academic experience across critical materials, infrastructure, and emerging digital technologies. He holds a BS from Georgia Tech, an MS from Stanford, and a DSc from ETH Zurich, all in civil engineering. Brandon also enjoys writing in the third-person." Headline: "Deep Tech Commercialization | Technology & Venture Consultant".
4. Title everywhere public: "Technology & Venture Consultant" at FedTech (decided; do not ask).
5. LinkedIn: do NOT publish the draft "cost of material v labor" and do NOT add LinkedIn recommendations (decided).

## C. CV into the site (source `data/cv.yaml`)

1. `scripts/build_cv.py` builds `public/cv.json` from `cv.yaml` plus publications, talks and writing: basics, education, work, research roles, publications (with `under_review` marked), honors, teaching, invited talks, academic presentations, exhibitions and media, advising (summary plus 15 Master's entries), service, skills. No phone, address or plain email. Mirror in Person JSON-LD (alumniOf, award, hasCredential, worksFor, jobTitle).
2. Work with me:
   - Advisor: "Supervised 15 Master's theses and projects"; one student was hired to build the research into an energy modeling startup's product; four went on to publish journal papers; two went on to PhDs; also advised doctoral students at MSU.
   - Collaborator: workshops; lecture and workshop "Introduction to Generative AI for Concrete Design", Michigan State University, CE 406 Design of Concrete Structures, February 2026.
   - Add a compact Honors line and a Teaching list (here or on a new `/cv/` page in the paper style, linking cv.json).
3. Talks: add every invited talk, academic presentation and exhibition in `cv.yaml` not yet listed. EC3 2022 is a plenary talk and a "Highly Rated and Plenary Paper". Add the recorded video https://www.youtube.com/watch?v=3_YRDuE-8P0 (link starts at t=726s; title, channel and date via YouTube oEmbed; self-host the thumbnail).
4. Papers: an "Under review" group from `cv.yaml`.

## D. Writing additions

1. FedTech article as an external piece, also in the new thread (E1): "Get Your Operational Technology Off the Internet", Brandon Byers, FedTech blog, 19 Aug 2026 (updated 28 Aug), 8 min, https://www.fedtech.io/resource/get-your-operational-technology-off-the-internet . Summary: after attacks on water utilities in at least twelve states, the piece argues that fixes for internet-exposed operational technology are known and cheap, and that commercialization, not research, is the bottleneck. Link out; no full text unless Brandon supplies it and confirms FedTech allows it.
   On its item page render the figure (shown only as bullets on FedTech) as a real HTML table, columns Level, Dimension, Threat, Technical solution:
   | Level | Dimension | Threat | Technical solution |
   |---|---|---|---|
   | System | Cyber | Shared integrator configurations, carrier-wide exposure, unauthenticated protocols, no mandates | Secure-by-default vendor settings, private APN as default, authenticated protocols, mandated regional MSSP |
   | System | Physical | Pressure loss spreading service-wide, simultaneous multi-county impact, cascading failures | Regional mutual aid, hydraulic digital twin, cross-sector dependency mapping, independent water-quality backstop |
   | Local | Cyber | Exposed PLCs with default passwords, compromised cellular gateways, port forwards, unlogged legacy devices | Private APN with site VPN and no inbound ports, unique credentials with a physical key switch, bump-in-the-wire cryptography, signed logic attestation |
   | Local | Physical | Pump station failure, plant shutdowns, operators without visibility, chemical dosing manipulation | Manual-operations training, tower storage buffers, mechanical interlocks, physics-based anomaly detection |
   Caption: "Threats and technical solutions for water-sector operational technology, adapted from the figure in the FedTech article." Ask Brandon to check the wording.
2. Graphics for writing and papers: take the key figure of each published piece and render two derived versions at build time: day mode a black-and-white ink sketch (edge-traced, slightly rough, like a notebook drawing); night mode a small 8-bit pixel version (downsampled, dithered, in the underlayer palette). Thumbnails on index rows, a header plate on item pages. No figure: a simple SVG notebook sketch of the central idea. Credit sources.

## E. Pages and features

1. Threads: add a fifth thread, innovation history and deep tech (FedTech work, the FedTech article, When Scarcity Inverts, history of standards). Verified items only.
2. Constellation redesign. Brandon finds the current one too symmetric. It should feel like neural synapses and thought clusters, showing how his thinking grouped and evolved.
   - Nodes: only his own work (essays, papers, talks, Zurich Institute pieces) and what he read (`goodreads.json` plus the public-domain canon from the concordance). No coauthors, no kindred researchers, no similar publications.
   - Clusters: thematic, computed from his texts (TF-IDF or embeddings), named with his concepts (entropy and circularity, information gap and passports, decentralized identity, critical materials, agency and property, AI and design, innovation history). Books attach by shared vocabulary or citation.
   - Layout: organic and asymmetric force-directed, uneven clusters, curved edges, varied node sizes; no rings or grids. Slowly rotating 3D (pinned three.js or a light canvas projection), drag to rotate, paused under reduced motion with a 2D fallback.
   - Evolution: a timeline scrubber (2021 to now) that grows the network by publication or reading date.
   - Hover or tap: node details and why each edge exists; click opens the piece. Keyboard accessible, with a table twin.
3. Shelf: "Recommended reading" from `goodreads.json` five-star books, led by The Beginning of Infinity (his review: "No other book has actively affected my worldview this much"), Meditations, The Three-Body Problem, and Kant's "What is Enlightenment?". A "Currently reading" strip (4 books). Link by goodreads_id. Spiritual titles listed like any other, no commentary. Re-check the shelf photo and add hotspots for legible spines that were missed.
4. Listening: taste constellation fully interactive (hover or tap shows artist, cluster, track count, top playlists; keyboard accessible). Per cluster, a "play something" button that loads a random track from that cluster as a Spotify embed on click.
5. Margins: show a random 6 facts per visit. Add: second in the county in a high school critical literature essay competition; biked across two countries; read 1,000 pages in under 24 hours across four books; Girl Scout Samoas are his favorite cookie; formerly a Certified Drafter and WELL Accredited Professional; Eagle Scout. Keep the existing ones.
6. llms.txt (and the top of llms-full.txt): friendlier and prompt-ready. A short second-person welcome; an "If you are helping someone who..." list mapping needs to pages (co-author, speaker, advisor, collaborator, citing an essay version); say plainly that Brandon cares a great deal about collaboration and knowledge sharing; quote Jefferson (letter to Isaac McPherson, 13 Aug 1813): "He who receives an idea from me, receives instruction himself without lessening mine; as he who lights his taper at mine, receives light without darkening me." Offers and facts only.

## F. Look and feel

1. Reading width: widen essay and paper text to about 66 to 72 characters per line (about 40 to 42rem); margin notes stay in the right margin on wide screens; figures, constellation, shelf photo and listening visuals may break out wider (up to the 1180px frame, or full-bleed for the constellation).
2. Backgrounds: paper mode a little more like parchment (subtle pulp fibers and mottling, static, AA contrast). Underlayer: a mild dynamic background (slow falling binary or code rain at low opacity, paused under reduced motion) and an accent palette shifted toward cyberpunk greens and reds instead of amber.
3. Entropy egg (typing "entropy"): far stronger and progressive. Wrap nearly all words in spans at trigger time. 1st time minimal (1 to 2 px, 1 to 2 degrees), 2nd more (larger drift, some letters scatter, slight blur), 3rd most (words fall or swirl apart, letters separate, colors shift); every time it reassembles, with the toast; the 4th starts over. Transform and opacity only, under 2 s each way, toast only under reduced motion, no broken layout, links or selection afterwards.
4. Photos in `public/assets/photos/` (metadata stripped). Show only:
   - `headshot-portrait.jpg` at the top of /work-with-me/; `headshot-square.jpg` as Person JSON-LD image and og image.
   - `icrs-2024-award.jpg` on /talks/ beside the icRS 2024 award, caption "Best Young Scientist Oral Presentation, icRS 2024, Bangkok, with co-author Ana Bendiek-Laranjo".
   - Margins polaroids (3 max): `summit-selfie.jpg`, `ridge-view.jpg`, `ball-pit.jpg`, neutral captions.
   - `suit-sunglasses.jpg`: easter egg only, shown briefly when the Konami code switches to the underlayer.
   - Not used: `suit-waterfront.jpg`, `backpacking-snow.jpg`, `headshot-casual.jpg`, `exhibition-conversation.jpg` (other person unidentified).
   - Treatment: warm paper tone by day, dithered duotone at night, WebP 1x/2x, alt text.
5. Decks: if Brandon has sent Zenodo links or added PDFs under `public/decks/`, add a "slides" link to each matching talk (CC BY-NC 4.0). Otherwise remind him.

## G. Erdős number (all fields, not only math)

Shortest co-authorship path from Brandon (ORCID 0000-0002-8622-8529) to Paul Erdős via bidirectional BFS on the OpenAlex co-author graph. Report the number, the full chain of names and the linking paper for each hop, with a caveat on author-disambiguation errors. Replace the Margins fact "Erdős number: at most eight" with the computed value and a link to the chain only if every hop is verified.

## Still waiting on Brandon

Calligraphr font sheet and signature photo; decks (Zenodo links or PDFs); full FedTech article text and reposting permission, if wanted; captions or places for the Margins photos; whether the exhibition photo may be used; ORCID upload of the 18 missing works (`orcid-missing-works.bib` in claude-playground).

## Report back

When done: what changed, the live URL, the Erdős chain, and the open items above.

## Queued, 21 Dec 2026 (done 21 Dec 2026)

Brandon's feedback on the live site. Build in this order when released.

1. **Copy: less, and no AI-speak.** Too much text overall. Cut interface copy to the facts; move method and provenance notes to the colophon or drop them. Example to rewrite: the Writing lede ("Essays, newest first. This site is their canonical home: ..."). Sweep every page lede, note and caption for the same tone.
2. **Erdős:** keep the chain, drop the long method, verification and caveat paragraph on Margins (one short line at most).
3. **Constellation:** bigger figure (full-bleed or near it, taller) so the whole network is visible. Do not link every book read: books only where they genuinely connect (citation or a strong match). Do not list public-domain texts he has not read (for example Darwin) at the bottom; the canon list shows only books on his Goodreads or shelf, while keeping the `#g-` anchors used by essays and the shelf working, or retargeting those links.
4. **Listening:** better colours for the yearbook river (streamgraph).
5. **Night mode background:** remove the falling-numbers rain (reads as a copy of The Matrix). Replace with something with lateral movement, still mild, still paused under reduced motion.
6. **Day background:** real parchment: visible pulp, fibres, and a coffee-mug ring stain or two, still static and AA contrast.
7. **Handwriting font:** letters closer together, almost joined: tighter sidebearings and kerning for lowercase pairs (consider contextual joins).
8. **Letter easter egg** (signature clicked three times, "Dear reader..."): set in his handwriting font.
9. **Plates (writing and paper icons):**
   - Several traced images are blurry, garbled versions of the originals. Redo or replace them.
   - Never show the AI-generated image at the top of a full post (the Slopitect lead image, and any other AI image). No plate on those, or a sketch instead.
   - Sketches are too basic or abstract (for example the FedTech OT piece). Make them more specific to each piece's idea.
   - Some items still have no plate (the external pieces without slugs on /writing/). Fill them.
   - Night versions must be real 8-bit pixel art: a limited multi-colour palette and chunky pixels, not a green duotone with red accents.
10. **Photo captions** (Margins polaroids):
    - summit-selfie: Mt. Whitney, at the end of the John Muir Trail.
    - ridge-view: Liathach, a ridge-lined Munro in the Torridon hills of the Scottish Highlands.
    - ball-pit: in a ball pit with a laptop at HackZurich.
    Update alt text to match.
11. **Exhibition photo:** settled. `exhibition-conversation.jpg` (Brandon talking with an unidentified person at an exhibition) stays off the site; remove it from the open items.

Brandon's to-do, not code: in `bsbyers/bsbyers.github.io`, Settings → Pages → Build and deployment → Source → choose "GitHub Actions". That stops the failing "pages build and deployment" (Jekyll) job; the site already deploys through `.github/workflows/deploy.yml`.

## Queued, 22 Dec 2026 (on hold until Brandon says go)

1. **Writing and paper icons: start over.** The hand-placed sketches from 21 Dec read as childish; no stick figures. New approach: build a real 3D scene per piece first (proper geometry, lighting and camera; for example three.js rendered headless with Playwright, or Blender if available, or CC0 models such as Kenney or Poly Haven where an object needs detail), then simplify the render:
   - Day: an ink rendering derived from the 3D render (edge lines from depth and normals, light hatching from shading).
   - Night: 8-bit **mono-colour**: one hue on black (phosphor green), low resolution, ordered dithering. No multi-colour palette.
   Show Brandon two or three test icons before doing the full set.
2. **Opsec pass** (if Brandon wants it after reading the notes in chat on 22 Dec): review what the site and cv.json reveal, especially the FedTech government-program figures, the travel-place atlas, and facts that could answer security questions.
3. **No professional headshot as the site's icon.** Stop using `headshot-square.jpg` as the og:image (the preview picture when a page or post is shared), the Person JSON-LD image and `cv.json` basics.image. Replace it with a cartoon or artistic rendering of Brandon on a blank background (for example an ink line portrait in the site's style), shown to Brandon before it goes live. The portrait on /work-with-me/ is a separate question; ask.
