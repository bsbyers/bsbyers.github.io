"""Verified talks, press, podcasts, exhibition and code only (verified: true). Thumbnails are self-hosted.

Writes src/data/generated/talks.json and public/assets/talks/<video id>.jpg
"""
import json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "data" / "generated" / "talks.json"
THUMBS = ROOT / "public" / "assets" / "talks"


def thumb(url):
    vid = re.search(r"/vi/([^/]+)/", url).group(1)
    THUMBS.mkdir(parents=True, exist_ok=True)
    dest = THUMBS / f"{vid}.jpg"
    if not dest.exists():
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
                dest.write_bytes(r.read())
        except Exception as e:
            print(f"  thumbnail not fetched ({e.__class__.__name__}): {url}")
            return None
    return f"/assets/talks/{vid}.jpg"


def main():
    items = json.loads((ROOT / "data" / "talks_press.json").read_text())
    out = []
    for t in items:
        if t.get("verified") is not True:
            continue
        x = {k: t.get(k) for k in ("id", "kind", "group", "title", "title_note", "honor", "date", "venue", "url", "page_url", "embed_url", "duration", "description")}
        x["thumb"] = thumb(t["thumbnail"]) if t.get("thumbnail") else None
        out.append(x)
    out.sort(key=lambda x: x["date"] or "0000", reverse=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"talks.json: {len(out)} verified items ({len(items) - len(out)} unverified left out)")


if __name__ == "__main__":
    main()
