# bsbyers.github.io

Personal site of Brandon S. Byers, D.Sc. Built with Astro and deployed to GitHub Pages by `.github/workflows/deploy.yml` on every push to `main`.

- Preview: `npm ci && npm run dev` (http://localhost:4321)
- Refresh derived data: `npm run prebuild` (needs Python 3 with pyyaml and pillow; `ots` optional)
- Checks: see `REPORT.md`, section 3
- Open items for Brandon: `CONFIRM.md`

Essays live in `src/content/writing/` as Markdown, one file per version. Every page is also served as Markdown for agents, with `/llms.txt` and `/cv.json` as entry points.
