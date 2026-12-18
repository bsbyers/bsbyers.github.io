"""Import a Medium export (Settings > Account > Download your information) into Markdown with front matter.

Usage: python3 scripts/import_medium.py <export_dir> [out_dir]
Reads  <export_dir>/posts/*.html  (published posts; files starting with "draft_" are skipped)
Writes <out_dir>/<date>-<slug>.md  (default out_dir: imports/medium/, which is never published)

Review each file, then move the ones you want into src/content/writing/. Existing essays are not overwritten.
"""
import json, pathlib, re, sys, html as H
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _html2md import html_to_md


def field(doc, pattern):
    m = re.search(pattern, doc, re.S)
    return H.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:80]


def main(src, out="imports/medium"):
    src, out = pathlib.Path(src), pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    report = []
    for f in sorted((src / "posts").glob("*.html")):
        if f.name.startswith("draft_"):
            report.append({"file": f.name, "skipped": "draft"})
            continue
        doc = f.read_text(encoding="utf-8")
        title = field(doc, r'<h1 class="p-name">(.*?)</h1>') or field(doc, r"<title>(.*?)</title>")
        subtitle = field(doc, r'<section data-field="subtitle" class="p-summary">(.*?)</section>')
        date = (re.search(r'<time class="dt-published" datetime="([0-9-]{10})', doc) or [None, f.name[:10]])[1]
        url = (re.search(r'<a href="([^"]+)" class="p-canonical"', doc) or [None, ""])[1]
        body_html = (re.search(r'<section data-field="body" class="e-content">(.*?)</section>\s*<footer', doc, re.S) or [None, ""])[1]
        body = html_to_md(body_html)
        # Medium repeats the title and subtitle at the top of the body
        body = re.sub(r"^#+ " + re.escape(title) + r"\s*\n", "", body).lstrip()
        if subtitle:
            body = re.sub(r"^#+ " + re.escape(subtitle) + r"\s*\n", "", body).lstrip()
        fm = {"title": title, "subtitle": subtitle, "author": "Brandon S. Byers, D.Sc.", "date": date, "updated": date,
              "source": "medium", "original_url": url, "canonical": "self", "tags": [], "summary": "",
              "license": "© Brandon S. Byers. All rights reserved.", "status": "imported, needs review"}
        name = f"{date}-{slugify(title)}.md"
        (out / name).write_text("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=1000) + "---\n\n" + body)
        report.append({"file": f.name, "wrote": name, "words": len(body.split())})
    (out / "import_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3])
