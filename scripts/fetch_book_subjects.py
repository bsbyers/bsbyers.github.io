"""Cache Open Library subjects for the Goodreads books (data/book_subjects.json), keyed by goodreads_id.

Used by build_constellation.py to attach books to clusters by shared vocabulary. Only missing entries are fetched;
if Open Library is unreachable the cached file is used as is.
"""
import json, pathlib, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "book_subjects.json"


def main():
    books = json.loads((ROOT / "data" / "goodreads.json").read_text())["books"]
    cache = json.loads(OUT.read_text()) if OUT.exists() else {}
    fetched = 0
    for b in books:
        gid = b["goodreads_id"]
        if gid in cache:
            continue
        title = b["title"].split(" (")[0].split(":")[0]
        q = urllib.parse.urlencode({"title": title, "author": b["author"], "fields": "key,title,subject", "limit": 1})
        try:
            req = urllib.request.Request(f"https://openlibrary.org/search.json?{q}", headers={"User-Agent": "personal-site-build/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                docs = json.load(r).get("docs") or []
        except Exception as e:
            print(f"  skipped {title}: {e.__class__.__name__}")
            continue
        d = docs[0] if docs else {}
        subj = [s for s in (d.get("subject") or []) if len(s) < 60 and not s.lower().startswith(("nyt:", "new york times", "accessible book", "protected daisy", "in library", "large type"))][:40]
        cache[gid] = {"ol": d.get("key"), "subjects": subj}
        fetched += 1
        time.sleep(0.4)
    OUT.write_text(json.dumps(dict(sorted(cache.items())), ensure_ascii=False, indent=1) + "\n")
    print(f"book_subjects.json: {len(cache)} books ({fetched} fetched now), {sum(1 for v in cache.values() if v['subjects'])} with subjects")


if __name__ == "__main__":
    main()
