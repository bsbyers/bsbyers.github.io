"""Import a LinkedIn data export (Settings > Data privacy > Get a copy of your data) into Markdown and JSON.

Usage: python3 scripts/import_linkedin.py <export_dir> [out_dir]
Reads  <export_dir>/Articles/**/*.html   long-form articles
       <export_dir>/Shares.csv           short posts (Date, ShareLink, ShareCommentary, SharedUrl, MediaUrl, Visibility)
Writes <out_dir>/articles/<date>-<slug>.md   articles with front matter, for review
       <out_dir>/posts.json                 public short posts (Visibility = MEMBER_NETWORK or ANYONE), newest first
       (default out_dir: imports/linkedin/, which is never published)

Nothing is published automatically: review, then move articles into src/content/writing/.
"""
import csv, json, pathlib, re, sys, html as H
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _html2md import html_to_md

PUBLIC = {"MEMBER_NETWORK", "ANYONE", "PUBLIC", ""}


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:80]


def main(src, out="imports/linkedin"):
    src, out = pathlib.Path(src), pathlib.Path(out)
    (out / "articles").mkdir(parents=True, exist_ok=True)
    report = {"articles": [], "posts": 0, "skipped_posts": 0}
    for f in sorted(src.glob("Articles/**/*.html")):
        doc = f.read_text(encoding="utf-8")
        title = H.unescape((re.search(r"<h1[^>]*>(.*?)</h1>", doc, re.S) or re.search(r"<title>(.*?)</title>", doc, re.S) or [None, f.stem])[1])
        title = re.sub(r"<[^>]+>", "", title).strip()
        created = re.search(r"Created on (\d{4}-\d{2}-\d{2})", doc) or re.search(r"(\d{4}-\d{2}-\d{2})", f.name)
        date = created.group(1) if created else "0000-00-00"
        body_html = re.sub(r"<h1[^>]*>.*?</h1>", "", (re.search(r"<body[^>]*>(.*)</body>", doc, re.S) or [None, doc])[1], count=1, flags=re.S)
        body_html = re.sub(r"<p[^>]*>\s*(Created|Published) on [^<]*</p>", "", body_html)
        body = html_to_md(body_html)
        fm = {"title": title, "subtitle": "", "author": "Brandon S. Byers, D.Sc.", "date": date, "updated": date, "source": "linkedin",
              "original_url": "", "canonical": "self", "tags": [], "summary": "", "license": "© Brandon S. Byers. All rights reserved.",
              "status": "imported, needs review"}
        name = f"{date}-{slugify(title)}.md"
        (out / "articles" / name).write_text("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=1000) + "---\n\n" + body)
        report["articles"].append(name)
    posts = []
    shares = src / "Shares.csv"
    if shares.exists():
        with shares.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                if (row.get("Visibility") or "").strip().upper() not in PUBLIC:
                    report["skipped_posts"] += 1
                    continue
                text = (row.get("ShareCommentary") or "").replace('""', '"').strip()
                posts.append({"date": (row.get("Date") or "")[:10], "url": row.get("ShareLink") or "", "text": text,
                              "shared_url": row.get("SharedUrl") or None, "media_url": row.get("MediaUrl") or None})
    posts.sort(key=lambda p: p["date"], reverse=True)
    report["posts"] = len(posts)
    (out / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3])
