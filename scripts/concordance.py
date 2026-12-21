"""Concordance: which public-domain texts share distinctive vocabulary with each essay.

Method (deliberately simple and explainable, so the site can show its work):
  1. Tokenize essays and the Project Gutenberg texts Brandon has read: lowercase, drop stopwords, crude stemming.
     Proper nouns and names are dropped (words capitalized mid-sentence most of the time, plus a stoplist).
     Gutenberg front matter and editors' introductions are skipped (text starts at the first CHAPTER or BOOK heading).
  2. TF-IDF over the combined corpus; each essay and each canon text is one document.
  3. For every essay and canon pair: cosine similarity over shared terms, where a shared term must occur
     at least 3 times in both documents. The terms that carry the most weight in both are what the page shows.
  4. For each of the top 3 pairs, the canon sentence that best matches those terms (a pull quote).

Usage: python3 concordance.py            (downloads the canon to .cache/gutenberg; falls back to data/concordance.json)
"""
import json, math, re, sys, pathlib, urllib.request
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "gutenberg"
OUT = ROOT / "src" / "data" / "generated" / "concordance.json"
FALLBACK = ROOT / "data" / "concordance.json"
ESSAYS = ROOT / "src" / "content" / "writing"
CANON = {
    7370: ("John Locke", "Second Treatise of Government"),
    205: ("Henry David Thoreau", "Walden"),
    1497: ("Plato", "The Republic"),
    1232: ("Niccolò Machiavelli", "The Prince"),
    3296: ("Augustine", "Confessions"),
    2680: ("Marcus Aurelius", "Meditations"),
    3300: ("Adam Smith", "The Wealth of Nations"),
    34901: ("John Stuart Mill", "On Liberty"),
    46333: ("Jean-Jacques Rousseau", "The Social Contract"),
    147: ("Thomas Paine", "Common Sense"),
    20239: ("Vitruvius", "The Ten Books on Architecture"),
    1228: ("Charles Darwin", "On the Origin of Species"),
    4363: ("Friedrich Nietzsche", "Beyond Good and Evil"),
    5827: ("Bertrand Russell", "The Problems of Philosophy"),
    20203: ("Benjamin Franklin", "Autobiography"),
}
MIN_COUNT = 3


def read_by_brandon():
    """Only texts Brandon has read: on his Goodreads export or on the shelf photo."""
    import re as _re
    titles = [_re.sub(r"\s*\(.*$", "", b["title"]).lower() for b in json.loads((ROOT / "data" / "goodreads.json").read_text())["books"]]
    shelf = {b.get("gutenberg") for b in json.loads((ROOT / "src" / "data" / "shelf.json").read_text())}
    keep = {}
    for gid, (author, title) in CANON.items():
        t = title.lower()
        if gid in shelf or any(g.startswith(t) or t.removeprefix("the ") in g for g in titles):
            keep[gid] = (author, title)
    return keep

STOP = set("""a about above after again against all also am an and any are as at be because been before being below between both but by can
could did do does doing down during each few for from further had has have having he her here hers herself him himself his how i if in into is
it its itself just me more most my myself no nor not now of off on once only or other our ours ourselves out over own same she should so some
such than that the their theirs them themselves then there these they this those through to too under until up very was we were what when where
which while who whom why will with would you your yours yourself yourselves one may upon thus thee thou thy hath shall unto yet even much many
must might every said made make like also us let get well way say see two first new would could things thing whose though therefore however
whether either neither within without among towards toward rather another per via etc chapter book part sect section project gutenberg ebook
www org http https com html image source figure perhaps really quite something anything everything nothing three four five often still
since already almost always never ever just thing actually able else back done going goes gone knew know known little long great good""".split())
NAMES = set("""locke thoreau plato socrates glaucon adeimantus thrasymachus machiavelli augustine aurelius antoninus marcus smith mill rousseau
paine vitruvius darwin nietzsche russell franklin fuller keats buckminster kant jefferson fichte hamilton simon deutsch sarony wilde goodhart
zurich geneva rome athens england france italy america london paris boston philadelphia carthage milan lyell hooker europe british english
french american greek greece roman venice venetian walden concord spain florence medici cesare borgia ambrose monica caesar""".split())


def stem(w):
    for suf in ("ization", "isation", "ations", "ation", "ments", "ment", "ness", "ities", "ity", "ings", "ing", "ies", "ied", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
    return w


def proper_nouns(text):
    """Words that are capitalized mid-sentence most of the time are names or places."""
    cap, low = Counter(), Counter()
    for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([A-Za-z][a-z]+)\b", text, re.M):
        w = m.group(1)
        (cap if w[0].isupper() else low)[w.lower()] += 1
    return {w for w, n in cap.items() if n >= 2 and n > 1.5 * low[w]}


def tokens(text, drop=frozenset()):
    out, surface = [], defaultdict(Counter)
    for w in re.findall(r"[a-zA-Z][a-zA-Z\-']+", text.lower()):
        w = w.strip("-'")
        if w.endswith("'s"):
            w = w[:-2]
        if len(w) < 4 or w in STOP or w in NAMES or w in drop or "'" in w:
            continue
        s = stem(w)
        out.append(s)
        surface[s][w] += 1
    return out, surface


def strip_gutenberg(t):
    s = re.search(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", t)
    e = re.search(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", t)
    t = t[s.end() if s else 0 : e.start() if e else len(t)]
    heads = list(re.finditer(r"^\s*(CHAPTER|BOOK)\s+([IVXLC\d]+|ONE|THE FIRST)\b.*$", t, re.M))
    if heads:
        first = heads[0]
        label = re.sub(r"\s+", " ", first.group(0).strip())[:20]
        again = [h for h in heads[1:] if re.sub(r"\s+", " ", h.group(0).strip())[:20] == label]
        start = again[0].start() if again and again[0].start() - first.start() < len(t) / 4 else first.start()
        t = t[start:]
    return t


def strip_md(t):
    t = re.sub(r"^---\n.*?\n---\n", "", t, flags=re.S)
    t = re.sub(r"^## References.*", "", t, flags=re.S | re.M)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"https?://\S+", " ", t)
    return t


def fetch(gid):
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"{gid}.txt"
    if p.exists() and p.stat().st_size > 1000:
        return p.read_text(errors="ignore")
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (static site build; concordance)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read().decode("utf-8", errors="ignore")
    p.write_text(data)
    return data


def best_sentence(text, terms):
    best, score = "", 0
    for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text)):
        if not (70 <= len(s) <= 260) or re.search(r"[_\[\]{}|*]|^\d|CHAPTER|BOOK", s):
            continue
        toks = set(tokens(s)[0])
        sc = sum(1 for t in terms if t in toks)
        if sc > score:
            best, score = s.strip(), sc
    return best


def main():
    try:
        canon = {}
        for gid, (author, title) in read_by_brandon().items():
            raw = fetch(gid)
            canon[f"gutenberg:{gid}"] = {"title": title, "author": author, "text": strip_gutenberg(raw)}
    except Exception as e:
        print(f"Gutenberg unreachable ({e.__class__.__name__}: {e}); using committed {FALLBACK.name}")
        data = json.loads(FALLBACK.read_text())
        data["fallback"] = True
        OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False))
        return

    essays = {}
    for p in sorted(ESSAYS.glob("*.md")):
        raw = p.read_text()
        title = (re.search(r'^title:\s*[\'"]?(.+?)[\'"]?\s*$', raw, re.M) or [None, p.stem])[1]
        essays[p.stem] = {"title": title, "text": strip_md(raw)}

    docs = {**{k: v["text"] for k, v in essays.items()}, **{k: v["text"] for k, v in canon.items()}}
    tf, surf = {}, {}
    for k, t in docs.items():
        toks, s = tokens(t, frozenset(proper_nouns(t)))
        tf[k], surf[k] = Counter(toks), s
    df = Counter(w for c in tf.values() for w in c)
    N = len(docs)

    def vec(c):
        tot = sum(c.values()) or 1
        v = {w: (n / tot) * math.log((1 + N) / (1 + df[w])) for w, n in c.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / norm for w, x in v.items()}

    V = {k: vec(c) for k, c in tf.items()}
    result = {
        "method": __doc__.strip().split("\n\n")[1],
        "min_count": MIN_COUNT,
        "canon": {k: {"title": v["title"], "author": v["author"], "gutenberg": int(k.split(":")[1])} for k, v in canon.items()},
        "essays": {},
    }
    for e in essays:
        rows = []
        for c in canon:
            common = [w for w in V[e].keys() & V[c].keys() if tf[e][w] >= MIN_COUNT and tf[c][w] >= MIN_COUNT]
            shared = {w: V[e][w] * V[c][w] for w in common}
            cos = sum(shared.values())
            top = [w for w, _ in sorted(shared.items(), key=lambda x: -x[1])[:8]]
            rows.append({"canon": c, "cosine": round(cos, 4), "shared_stems": top,
                         "shared_terms": [surf[e][w].most_common(1)[0][0] for w in top]})
        rows.sort(key=lambda r: -r["cosine"])
        rows = [r for r in rows if r["shared_terms"]][:3]
        for r in rows:
            r["canon_sentence"] = best_sentence(canon[r["canon"]]["text"], r["shared_stems"][:6])
        result["essays"][e] = {"title": essays[e]["title"], "matches": rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    for e, d in result["essays"].items():
        print(f"## {d['title'][:60]}")
        for r in d["matches"]:
            c = result["canon"][r["canon"]]
            print(f"   {r['cosine']:.3f} {c['author'][:22]:22} {', '.join(r['shared_terms'][:5])}")


if __name__ == "__main__":
    main()
