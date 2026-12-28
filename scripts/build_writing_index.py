"""Validate the essay sources, group versions, and write the downloadable files for every published version.

Reads  src/content/writing/*.md (copied verbatim from website/content/writing) and data/writing_index.json
Writes src/data/generated/writing.json
       public/writing/<slug>/v<n>/essay.md  essay.txt  cite.bib  essay.jsonld
       public/assets/writing/<slug>/*        (local copies of essay images, so pages make no external requests)

Internal fields (notes, change logs, visibility, word counts, editorial status) never reach a download.
"""
import hashlib, json, pathlib, re, sys, urllib.request, urllib.error
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "src" / "content" / "writing"
PUBLIC = ROOT / "public"
GEN = ROOT / "src" / "data" / "generated"
SITE = "https://bsbyers.github.io"
ORCID = "0000-0002-8622-8529"
REQUIRED = ["title", "date", "author", "source", "original_url", "tags", "summary", "license"]
INTERNAL = {"notes", "change_log", "changelog", "change log", "visibility", "site_status", "word_count", "canonical", "status"}
VENUE = {"linkedin": "LinkedIn", "medium": "Medium", "zurich-institute": "Zurich Institute", "personal": "bsbyers.github.io"}
LICENSE_URL = "https://creativecommons.org/licenses/by-nc/4.0/"
LICENSE_NOTE = "© Brandon S. Byers. You may share and adapt it for noncommercial purposes with attribution."
# Known date error in the sandbox: "On the Aesthetics of Reuse" is the LinkedIn original of 1 July 2022.
DATE_FIXES = {"on-the-aesthetics-of-reuse": "2022-07-01"}


def split_fm(raw):
    m = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
    if not m:
        raise ValueError("missing front matter")
    return yaml.safe_load(m.group(1)), raw[m.end():]


def slug_of(stem, fm):
    if fm.get("essay_series"):
        return fm["essay_series"]
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", stem)


def words(body):
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", body)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"<[^>]+>", " ", t)
    return len(re.findall(r"[A-Za-z0-9’'\-]+", t))


def plain_text(body):
    t = re.sub(r"!\[([^\]]*)\]\(([^)]*)\)", lambda m: f"[Image: {m.group(1) or 'figure'}] ({m.group(2)})", body)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", t)
    t = re.sub(r"<([a-z]+://[^>]+)>", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"^#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"(\*\*|__)(.+?)\1", r"\2", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", t)
    t = re.sub(r"^>\s?", "", t, flags=re.M)
    return t.strip() + "\n"


def bib_escape(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


def optimize(path):
    """Re-encode as WebP, at most 1200 px wide, so essay pages stay light. Returns the new path."""
    try:
        from PIL import Image
    except ImportError:
        return path
    if path.suffix in (".webp", ".svg", ".gif"):
        return path
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA", "L"):
        im = im.convert("RGB")
    if im.width > 1200:
        im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    new = path.with_suffix(".webp")
    im.save(new, "WEBP", quality=80, method=6)
    path.unlink()
    return new


def fetch_images(slug, body):
    """Download remote images once; return {remote_url: local_path}. Existing files are reused."""
    out = {}
    dest = PUBLIC / "assets" / "writing" / slug
    for url in re.findall(r"!\[[^\]]*\]\((https?://[^)\s]+)\)", body):
        if url.startswith(SITE + "/"):               # already hosted here
            if not (PUBLIC / url[len(SITE) + 1:]).exists():
                sys.exit(f"missing image: {url}")
            out[url] = url[len(SITE):]
            continue
        h = hashlib.sha1(url.encode()).hexdigest()[:12]
        existing = list(dest.glob(h + ".*")) if dest.exists() else []
        if existing:
            out[url] = "/" + str(optimize(existing[0]).relative_to(PUBLIC))
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site build)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data, ctype = r.read(), r.headers.get("Content-Type", "")
            ext = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif", "image/webp": ".webp", "image/svg+xml": ".svg"}.get(ctype.split(";")[0], ".jpg")
            dest.mkdir(parents=True, exist_ok=True)
            (dest / (h + ext)).write_bytes(data)
            out[url] = f"/assets/writing/{slug}/{optimize(dest / (h + ext)).name}"
        except Exception as e:  # network blocked: the page falls back to a link
            print(f"  image not fetched ({e.__class__.__name__}): {url[:80]}", file=sys.stderr)
    return out


def main():
    files = sorted(CONTENT.glob("*.md"))
    errors, versions = [], []
    for f in files:
        raw = f.read_text()
        fm, body = split_fm(raw)
        missing = [k for k in REQUIRED if not fm.get(k)]
        if missing:
            errors.append(f"{f.name}: missing {missing}")
            continue
        slug = slug_of(f.stem, fm)
        date = str(fm["date"])
        if slug in DATE_FIXES and date != DATE_FIXES[slug]:
            print(f"  fixing date for {slug}: {date} -> {DATE_FIXES[slug]}")
            date = DATE_FIXES[slug]
        v = int(fm.get("version") or 1)
        versions.append({"stem": f.stem, "slug": slug, "v": v, "date": date, "fm": fm, "body": body})
    if errors:
        sys.exit("front matter errors:\n" + "\n".join(errors))

    series = {}
    for x in versions:
        series.setdefault(x["slug"], []).append(x)

    out_series, hashes = [], {}
    for slug, vs in series.items():
        vs.sort(key=lambda x: x["v"])
        latest = vs[-1]
        images = {}
        for x in vs:
            images.update(fetch_images(slug, x["body"]))
        vlist = []
        for x in vs:
            fm, body, v = x["fm"], x["body"], x["v"]
            perm = f"{SITE}/writing/{slug}/v{v}/"
            body_sha = hashlib.sha256(body.encode()).hexdigest()
            clean = {
                "title": fm["title"],
                **({"subtitle": fm["subtitle"]} if fm.get("subtitle") else {}),
                "author": fm["author"],
                "orcid": f"https://orcid.org/{ORCID}",
                "date": x["date"],
                **({"updated": str(fm["updated"])} if fm.get("updated") and str(fm["updated"]) != x["date"] else {}),
                "version": v,
                "versions_total": vs[-1]["v"],
                "url": perm,
                "original_source": VENUE.get(fm["source"], fm["source"]),
                "original_url": fm["original_url"],
                **({"cross_posts": fm["cross_posts"]} if fm.get("cross_posts") else {}),
                "tags": fm["tags"],
                "summary": fm["summary"],
                **({"dek": fm["dek"]} if fm.get("dek") else {}),
                **({"dialectic": fm["dialectic"]} if fm.get("dialectic") else {}),
                **({"superseded_by": fm["superseded_by"]} if fm.get("superseded_by") else {}),
                "license": fm["license"],
                "license_url": LICENSE_URL,
                "license_note": LICENSE_NOTE,
                "sha256_body": body_sha,
            }
            for k in list(clean):
                if k in INTERNAL:
                    del clean[k]
            front = yaml.safe_dump(clean, sort_keys=False, allow_unicode=True, width=1000)
            essay_md = f"---\n{front}---\n{body}"
            d = PUBLIC / "writing" / slug / f"v{v}"
            d.mkdir(parents=True, exist_ok=True)
            (d / "essay.md").write_text(essay_md)
            file_sha = hashlib.sha256(essay_md.encode()).hexdigest()
            title_full = fm["title"] + (f": {fm['subtitle']}" if fm.get("subtitle") else "")
            (d / "essay.txt").write_text(
                f"{title_full}\n{fm['author']}\n{x['date']} · version {v} of {vs[-1]["v"]}\n{perm}\n\n{plain_text(body)}\nLicense: {fm['license']} ({LICENSE_URL}). {LICENSE_NOTE}\n")
            year = x["date"][:4]
            key = f"byers{year}{re.sub(r'[^a-z]', '', slug.split('-')[0] if slug.split('-')[0] not in ('the', 'on', 'what') else slug.split('-')[1])}v{v}"
            bib = (f"@misc{{{key},\n  author = {{Byers, Brandon S.}},\n  title = {{{{{bib_escape(title_full)}}}}},\n"
                   f"  year = {{{year}}},\n  month = {{{int(x['date'][5:7])}}},\n  version = {{{v}}},\n"
                   f"  howpublished = {{\\url{{{perm}}}}},\n  license = {{{fm['license']}}},\n  note = {{Version {v}. Originally published on {VENUE.get(fm['source'], fm['source'])}. SHA-256 of essay.md: {file_sha}}}\n}}\n")
            (d / "cite.bib").write_text(bib)
            jsonld = {
                "@context": "https://schema.org", "@type": "ScholarlyArticle",
                "headline": fm["title"], **({"alternativeHeadline": fm["subtitle"]} if fm.get("subtitle") else {}),
                "author": {"@type": "Person", "name": "Brandon S. Byers", "honorificSuffix": "D.Sc.", "sameAs": f"https://orcid.org/{ORCID}"},
                "datePublished": x["date"], "version": str(v), "url": perm, "abstract": fm["summary"], "keywords": fm["tags"],
                "license": LICENSE_URL, "copyrightHolder": {"@type": "Person", "name": "Brandon S. Byers"}, "inLanguage": "en",
                **({"publisher": {"@type": "Organization", "name": "Zurich Institute"}} if fm["source"] == "zurich-institute" else {}),
                "sameAs": [fm["original_url"]] + [c["url"] for c in fm.get("cross_posts") or []],
                "encoding": {"@type": "MediaObject", "encodingFormat": "text/markdown", "contentUrl": perm + "essay.md", "sha256": file_sha},
            }
            (d / "essay.jsonld").write_text(json.dumps(jsonld, ensure_ascii=False, indent=1) + "\n")
            hashes[f"/writing/{slug}/v{v}/essay.md"] = file_sha
            w = words(body.split("\n## Works cited\n")[0])
            vlist.append({
                "v": v, "stem": x["stem"], "date": x["date"], "updated": str(fm.get("updated") or x["date"]),
                "title": fm["title"], "subtitle": fm.get("subtitle") or "", "summary": fm["summary"],
                "dek": fm.get("dek") or "", "dialectic": fm.get("dialectic") or [], "tags": fm["tags"],
                "source": fm["source"], "venue": VENUE.get(fm["source"], fm["source"]), "original_url": fm["original_url"],
                "cross_posts": fm.get("cross_posts") or [], "license": fm["license"],
                "superseded_by": fm.get("superseded_by"), "margin_notes": fm.get("margin_notes") or [],
                **{k: fm[k] for k in ("figures", "citations", "share_image", "outline", "display_subtitle") if fm.get(k)},
                "words": w, "minutes": max(1, round(w / 230)), "sha256": file_sha, "sha256_body": body_sha,
                "url": f"/writing/{slug}/v{v}/", "permalink": perm, "citekey": key,
            })
        out_series.append({
            "slug": slug, "title": latest["fm"]["title"], "latest": latest["v"], "date": latest["date"],
            "first_date": vs[0]["date"], "versions": vlist, "images": images,
        })
    out_series.sort(key=lambda s: s["date"], reverse=True)

    # external items (link out); drafts are never listed
    idx = json.loads((ROOT / "data" / "writing_index.json").read_text())
    external = []
    for e in idx:
        if e.get("status") != "external" or not e.get("url"):
            continue
        external.append({"title": e["title"], "date": e["date"], "url": e["url"], "venue": e.get("venue") or e.get("source") or "",
                         "note": e.get("note") or "", "kind": e.get("kind") or "",
                         "key": e.get("slug") or ("x:academic" if "theacademic" in e["url"] else "x:mitspr" if "sciencepolicyreview" in e["url"] else "x:holcim" if "holcim" in e["url"] else "x:" + e["url"].split("/")[2]),
                         **{k: e[k] for k in ("slug", "summary", "updated", "minutes", "byline", "matrices", "thread", "tags") if e.get(k)}})
    GEN.mkdir(parents=True, exist_ok=True)
    (GEN / "writing.json").write_text(json.dumps({"series": out_series, "external": external}, ensure_ascii=False, indent=1))
    (GEN / "hashes.json").write_text(json.dumps(hashes, indent=1))
    print(f"writing.json: {len(out_series)} essays, {sum(len(s['versions']) for s in out_series)} versions, {len(external)} external")


if __name__ == "__main__":
    main()
