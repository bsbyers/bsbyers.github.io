"""Concordance: which canonical texts share distinctive vocabulary with each of Brandon's essays.

Method (deliberately simple and explainable, so the site can show its work):
  1. Tokenize essays and public-domain texts (Project Gutenberg), lowercase, drop stopwords, crude stemming.
  2. TF-IDF over the combined corpus, where each essay and each canon text is one document.
  3. For every essay x canon pair: cosine similarity, plus the shared terms that carry the most weight
     in BOTH documents (product of their TF-IDF weights). Those shared terms are what the page displays.
  4. Also, for each essay, the sentence in the canon text that best matches the essay (for a pull quote).

Usage: python3 concordance.py <gutenberg_dir> <essays_dir> <out.json>
"""
import json, math, re, sys, pathlib
from collections import Counter

STOP = set("""a about above after again against all also am an and any are as at be because been before being below between both but by can
could did do does doing down during each few for from further had has have having he her here hers herself him himself his how i if in into is
it its itself just me more most my myself no nor not now of off on once only or other our ours ourselves out over own same she should so some
such than that the their theirs them themselves then there these they this those through to too under until up very was we were what when where
which while who whom why will with would you your yours yourself yourselves one may upon thus thee thou thy hath shall unto yet even much many
must might every said made make like also us let get well way say see two first new would could things thing whose though therefore however
whether either neither within without among towards toward rather another per via etc chapter book part sect section project gutenberg ebook
www org http https com html""".split())

def stem(w):
    for suf in ("ization", "isation", "ations", "ation", "ments", "ment", "ness", "ities", "ity", "ings", "ing", "ies", "ied", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
    return w

def tokens(text):
    out = []
    for w in re.findall(r"[a-zA-Z][a-zA-Z\-']+", text.lower()):
        w = w.strip("-'")
        if len(w) < 4 or w in STOP:
            continue
        out.append(stem(w))
    return out

def strip_gutenberg(t):
    s = re.search(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", t)
    e = re.search(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", t)
    return t[s.end() if s else 0 : e.start() if e else len(t)]

def strip_md(t):
    t = re.sub(r"^---\n.*?\n---\n", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    return t

def main(gdir, edir, out):
    canon, essays = {}, {}
    for p in sorted(pathlib.Path(gdir).glob("*.txt")):
        raw = p.read_text(errors="ignore")
        title = (re.search(r"^Title: (.+)$", raw, re.M) or [None, p.stem])[1].strip()
        author = (re.search(r"^Author: (.+)$", raw, re.M) or [None, ""])[1].strip()
        canon[f"gutenberg:{p.stem}"] = {"title": title, "author": author, "text": strip_gutenberg(raw)}
    for p in sorted(pathlib.Path(edir).glob("*.md")):
        raw = p.read_text()
        title = (re.search(r'^title:\s*"?(.+?)"?\s*$', raw, re.M) or [None, p.stem])[1]
        essays[p.stem] = {"title": title, "text": strip_md(raw)}

    docs = {**{k: v["text"] for k, v in essays.items()}, **{k: v["text"] for k, v in canon.items()}}
    tf = {k: Counter(tokens(t)) for k, t in docs.items()}
    df = Counter(w for c in tf.values() for w in c)
    N = len(docs)
    def vec(c):
        tot = sum(c.values()) or 1
        v = {w: (n / tot) * math.log((1 + N) / (1 + df[w])) for w, n in c.items() if df[w] >= 2 or True}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / norm for w, x in v.items()}
    V = {k: vec(c) for k, c in tf.items()}

    def best_sentence(text, terms):
        best, score = "", 0
        for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text)):
            if not (60 <= len(s) <= 300):
                continue
            toks = set(tokens(s))
            sc = sum(1 for t in terms if t in toks)
            if sc > score:
                best, score = s.strip(), sc
        return best

    result = {"method": __doc__.strip().split("\n\n")[1], "canon": {k: {"title": v["title"], "author": v["author"]} for k, v in canon.items()}, "essays": {}}
    for e in essays:
        rows = []
        for c in canon:
            shared = {w: V[e][w] * V[c][w] for w in V[e].keys() & V[c].keys()}
            cos = sum(shared.values())
            top = [w for w, _ in sorted(shared.items(), key=lambda x: -x[1])[:8]]
            rows.append({"canon": c, "cosine": round(cos, 4), "shared_terms": top})
        rows.sort(key=lambda r: -r["cosine"])
        for r in rows[:3]:
            r["canon_sentence"] = best_sentence(canon[r["canon"]]["text"], r["shared_terms"][:6])
        result["essays"][e] = {"title": essays[e]["title"], "matches": rows}
    pathlib.Path(out).write_text(json.dumps(result, indent=1, ensure_ascii=False))

    for e, d in result["essays"].items():
        print(f"\n## {d['title']}")
        for r in d["matches"][:3]:
            c = result["canon"][r["canon"]]
            print(f"  {r['cosine']:.3f}  {c['author'][:28]:28} {c['title'][:40]:40} {', '.join(r['shared_terms'][:6])}")
            if r.get("canon_sentence"):
                print(f"         “{r['canon_sentence'][:160]}”")

if __name__ == "__main__":
    main(*sys.argv[1:4])
