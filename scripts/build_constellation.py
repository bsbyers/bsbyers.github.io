"""The constellation: Brandon's own work and what he read, clustered by the vocabulary of his texts.

Nodes: essays (latest version), the FedTech article, papers (datasets left out), talks, recordings and exhibitions,
books from the Goodreads export, and the public-domain canon of the concordance. No co-authors, no other researchers.

Clusters are computed, not assigned: every work becomes a TF-IDF vector over its own text (essay body; paper title,
abstract and keywords; talk title and description). Seven centroids start from a handful of Brandon's own terms and
are refined by spherical k-means, so the names are his concepts and the membership comes from the texts.

Edges, each with a reason that the page shows:
  vocab        two works whose vectors are close; the reason is the terms that carry the most weight in both
  same work    a talk and the paper it presented (near-identical titles)
  cited        a book whose author or title appears in an essay
  concordance  a public-domain text that shares distinctive vocabulary with an essay (scripts/concordance.py)
  subjects     a book whose Open Library subjects share terms with a work (data/book_subjects.json)
Books are drawn only where the link is strong: cited in an essay, sharing words with one (concordance),
or a five-star book whose subjects match a cluster twice. The rest stay on the shelf page.

Layout: a seeded 3D force simulation (numpy) with uneven cluster anchors, so the result is organic and asymmetric.
Writes src/data/generated/constellation.json.
"""
import json, math, pathlib, re, sys
from collections import Counter, defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from concordance import tokens, strip_md, stem  # noqa: E402

ROOT = HERE.parent
GEN = ROOT / "src" / "data" / "generated"

CLUSTERS = [
    ("entropy", "entropy and circularity", "circular circularity entropy waste recycl loop regenerat energy embodi carbon decarbon lifecycle life-cycle sustainab fuller thermodynam"),
    ("passports", "information gap and passports", "passport information carrier qr track trace inventor audit ontology component scan document matchmak workflow"),
    ("identity", "decentralized identity", "decentraliz blockchain identity self-sovereign sovereign token ledger identifier oracle distribut phygital peer-to-peer ssiot"),
    ("materials", "critical materials", "rare earth mineral cement concrete regolith lunar martian sand feedstock element critical well ductile"),
    ("agency", "agency and property", "agency property intellectual scarcity abundance right owner labor value polic review institution law"),
    ("ai", "AI and design", "design architect generativ model vision slop inspect aesthetic virtual reality game wellbeing student classroom"),
    ("innovation", "innovation history", "commercializ innovation startup venture history standard patent operational internet utilit security transfer deep"),
]
START = "2021-01"
# Open Library subject keywords that tie a book to a cluster (lowercase substrings). Fiction with no such subject stays unlinked.
SUBJECTS = {
    "entropy": ("ecology", "human ecology", "environment", "nature", "sustainability", "energy", "thermodynamics", "simple living", "conservation", "natural history"),
    "passports": ("information", "documentation", "records", "archives"),
    "identity": ("identity", "cryptography", "computer networks", "internet", "cyberpunk", "cyberspace"),
    "materials": ("geology", "minerals", "mining", "chemistry", "mars (planet)", "moon", "deserts", "desert"),
    "agency": ("political science", "liberty", "property", "economics", "constitutional law", "totalitarianism", "dystopias", "philosophy", "ethics",
               "free will and determinism", "government", "capitalism", "individualism", "objectivism", "social contract", "power (social sciences)"),
    "ai": ("artificial intelligence", "robots", "computers", "architecture", "design", "aesthetics", "decision making", "cognition", "virtual reality"),
    "innovation": ("technology", "technological innovations", "invention", "inventions", "innovation", "history of science", "research", "industry",
                   "industrial", "scientists", "forecasting"),
}


def ym(d):
    d = str(d or "")
    return d[:7] if len(d) >= 7 else (d[:4] + "-06" if len(d) >= 4 else None)


def vec_text(text):
    toks, surface = tokens(text)
    return Counter(toks), surface


def main():
    writing = json.loads((GEN / "writing.json").read_text())
    papers = json.loads((GEN / "papers.json").read_text())["papers"]
    talks = json.loads((GEN / "talks.json").read_text())
    conc = json.loads((GEN / "concordance.json").read_text())
    books = json.loads((ROOT / "data" / "goodreads.json").read_text())["books"]
    subjects = json.loads((ROOT / "data" / "book_subjects.json").read_text())

    works, surface_all = [], defaultdict(Counter)

    def add(node, text):
        c, s = vec_text(text)
        for k, v in s.items():
            surface_all[k].update(v)
        node["_tf"] = c
        works.append(node)

    essay_text = {}
    for s in writing["series"]:
        v = s["versions"][-1]
        md = (ROOT / "public" / v["url"].lstrip("/") / "essay.md").read_text()
        body = strip_md(md)
        essay_text[s["slug"]] = body
        add({"id": f"e:{s['slug']}", "kind": "essay", "title": v["title"] + (f": {v['subtitle']}" if v["subtitle"] else ""),
             "sub": v["venue"], "date": ym(v["date"]), "url": f"/writing/{s['slug']}/", "w": v["words"]}, v["title"] + " " + v["summary"] + " " + body)
    for e in writing["external"]:
        if e.get("slug"):
            extra = " ".join(" ".join(i) for m in (e.get("matrices") or {}).get("items", []) for row in m["cells"].values() for cell in row.values() for i in cell)
            add({"id": f"x:{e['slug']}", "kind": "article", "title": e["title"], "sub": e["venue"], "date": ym(e["date"]),
                 "url": f"/writing/{e['slug']}/", "w": 1600}, e["title"] + " " + e.get("summary", "") + " " + extra)
    for p in papers:
        if p["type"] == "dataset":
            continue
        add({"id": f"p:{p['id']}", "kind": "paper", "title": p["title"], "sub": p["venue"], "date": ym(p["date"] or p["year"]),
             "url": f"/papers/{p['id']}/", "cites": p.get("cited_by_count") or 0, "first": p["first_author"]},
            " ".join([p["title"], p.get("abstract") or "", " ".join(p.get("keywords") or [])]))
    for t in talks:
        if t["kind"] not in ("talk", "video", "exhibition") or not t.get("date"):
            continue
        add({"id": f"t:{t['id']}", "kind": "talk", "title": t["title"], "sub": t["venue"].split(";")[0], "date": ym(t["date"]),
             "url": "/talks/" + ("#video" if t["kind"] == "video" else "#exhibition" if t["kind"] == "exhibition" else "#talks")},
            t["title"] + " " + (t.get("description") or ""))

    # ---- TF-IDF over the works ------------------------------------------------------------------------------
    df = Counter()
    for w in works:
        df.update(set(w["_tf"]))
    N = len(works)
    vocab = sorted(t for t, n in df.items() if n >= 2 and n <= 0.5 * N)
    ix = {t: i for i, t in enumerate(vocab)}
    idf = np.array([math.log(N / df[t]) for t in vocab])
    M = np.zeros((N, len(vocab)))
    for i, w in enumerate(works):
        for t, n in w["_tf"].items():
            if t in ix:
                M[i, ix[t]] = (1 + math.log(n)) * idf[ix[t]]
    M /= np.linalg.norm(M, axis=1, keepdims=True) + 1e-12

    # ---- clusters: seeded spherical k-means ------------------------------------------------------------------
    seeds = np.zeros((len(CLUSTERS), len(vocab)))
    for k, (_, _, terms) in enumerate(CLUSTERS):
        for t in terms.split():
            st = stem(t)
            for v, i in ix.items():
                if v.startswith(st):
                    seeds[k, i] = idf[i]
    seeds /= np.linalg.norm(seeds, axis=1, keepdims=True) + 1e-12
    C = seeds.copy()
    for _ in range(8):
        assign = (M @ C.T).argmax(1)
        for k in range(len(CLUSTERS)):
            members = M[assign == k]
            mean = members.mean(0) if len(members) else np.zeros(len(vocab))
            c = 0.5 * seeds[k] + 0.5 * mean / (np.linalg.norm(mean) + 1e-12)
            C[k] = c / (np.linalg.norm(c) + 1e-12)
    assign = (M @ C.T).argmax(1)
    for i, w in enumerate(works):
        w["cluster"] = CLUSTERS[assign[i]][0]

    def why(i, j, k=3):
        prod = M[i] * M[j]
        top = [vocab[t] for t in np.argsort(-prod)[:k] if prod[t] > 0]
        return [surface_all[t].most_common(1)[0][0] for t in top]

    # ---- edges among works ------------------------------------------------------------------------------------
    S = M @ M.T
    np.fill_diagonal(S, 0)
    edges, seen = [], set()

    def link(a, b, kind, reason, w):
        key = tuple(sorted((a, b)))
        if key in seen:
            return
        seen.add(key)
        edges.append({"a": a, "b": b, "kind": kind, "why": reason, "w": round(float(w), 3)})

    title_tok = [set(re.findall(r"[a-z]{4,}", w["title"].lower())) for w in works]
    for i, w in enumerate(works):
        if w["kind"] == "talk":
            for j, o in enumerate(works):
                if o["kind"] == "paper" and len(title_tok[i] & title_tok[j]) >= 0.7 * max(1, min(len(title_tok[i]), len(title_tok[j]))):
                    link(w["id"], o["id"], "same work", "the talk presented this paper", 1)
    for i in range(N):
        for j in np.argsort(-S[i])[:2]:
            if S[i, j] > 0.12:
                terms = why(i, j)
                if terms:
                    link(works[i]["id"], works[j]["id"], "vocab", "shared terms: " + ", ".join(terms), S[i, j])

    # ---- books ------------------------------------------------------------------------------------------------
    by_id = {w["id"]: w for w in works}
    bnodes = []
    canon_title = {meta["title"].lower(): cid for cid, meta in conc["canon"].items()}
    essays_joined = {slug: t for slug, t in essay_text.items()}
    common_names = {"card", "rand", "homer", "king", "wells", "gibson", "quinn", "camus", "christie", "unknown", "butler"}
    for b in books:
        title = re.sub(r"\s*\(.*?\)\s*$", "", b["title"]).strip()
        short = title.split(":")[0].strip()
        node = {"id": f"b:{b['goodreads_id']}", "kind": "book", "title": title, "sub": b["author"], "star": b.get("rating") == 5.0,
                "reading": b["shelf"] == "currently-reading", "url": f"https://www.goodreads.com/book/show/{b['goodreads_id']}",
                "gutenberg": None, "links": []}
        g = canon_title.get(short.lower()) or canon_title.get(title.lower())
        if g:
            node["gutenberg"] = g.split(":")[1]
        last = b["author"].split()[-1]
        for slug, text in essays_joined.items():
            hit = (b["author"] in text) or (len(short.split()) >= 2 and short in text) or (len(last) >= 6 and last.lower() not in common_names and re.search(rf"\b{re.escape(last)}\b", text))
            if hit:
                node["links"].append((f"e:{slug}", "cited", f"{b['author']} appears in the essay"))
        cidx = {c[0]: i for i, c in enumerate(CLUSTERS)}
        subj = [s for s in (subjects.get(b["goodreads_id"]) or {}).get("subjects", [])]
        if subj and not node["links"]:
            hits = Counter()
            named = defaultdict(list)
            for s_ in subj:
                low = s_.lower()
                for key, keys in SUBJECTS.items():
                    if not any(x in low for x in ("language materials", "school", "mistaken identity")) and any(re.search(rf"(^|[^a-z]){re.escape(k)}($|[^a-z])", low) for k in keys):
                        hits[key] += 1
                        if s_ not in named[key]:
                            named[key].append(s_)
            # only the strong matches: five-star books whose subjects hit a cluster at least twice
            if hits and b.get("rating") == 5.0 and hits.most_common(1)[0][1] >= 2:
                key, _ = hits.most_common(1)[0]
                tf, _ = vec_text(" ".join(named[key]) + " " + title)
                v = np.zeros(len(vocab))
                for t_, n_ in tf.items():
                    if t_ in ix:
                        v[ix[t_]] = idf[ix[t_]]
                members = [j for j, w in enumerate(works) if w["cluster"] == key]
                if members:  # attach to the work at the centre of the cluster
                    j = max(members, key=lambda j: float(M[j] @ C[cidx[key]]))
                    node["links"].append((works[j]["id"], "subjects", "Open Library subjects: " + ", ".join(named[key][:3])))
        bnodes.append(node)
    # the canon of the concordance: public-domain texts linked to essays by shared vocabulary
    gb = {n["gutenberg"]: n for n in bnodes if n["gutenberg"]}
    stem_slug = {v["stem"]: s["slug"] for s in writing["series"] for v in s["versions"] if v["v"] == s["latest"]}
    for stem_, d in conc["essays"].items():
        slug = stem_slug.get(stem_)
        if not slug:
            continue
        for m in d["matches"][:3]:
            gid = m["canon"].split(":")[1]
            meta = conc["canon"][m["canon"]]
            node = gb.get(gid)
            if not node:
                node = {"id": f"g:{gid}", "kind": "canon", "title": meta["title"], "sub": meta["author"], "star": False, "reading": False,
                        "url": f"https://www.gutenberg.org/ebooks/{gid}", "gutenberg": gid, "links": []}
                gb[gid] = node
                bnodes.append(node)
            node["links"].append((f"e:{slug}", "concordance", "shared words: " + ", ".join(m["shared_terms"][:4])))
    drawn = [n for n in bnodes if n["links"]]
    for n in drawn:
        for target, kind, reason in n["links"]:
            link(n["id"], target, kind, reason, 0.5)
        n["cluster"] = by_id[n["links"][0][0]]["cluster"]
        n["date"] = min(by_id[t]["date"] for t, _, _ in n["links"])
        n["canonical_id"] = n["gutenberg"]
        del n["links"]

    nodes = works + drawn
    for n in works:
        del n["_tf"]

    # ---- sizes --------------------------------------------------------------------------------------------------
    deg = Counter()
    for e in edges:
        deg[e["a"]] += 1
        deg[e["b"]] += 1
    for n in nodes:
        k = n["kind"]
        base = {"essay": 5.5 + min(4, (n.get("w") or 0) / 1200), "article": 6, "paper": 3.4 + min(5, math.sqrt(n.get("cites") or 0) * 0.7),
                "talk": 3.2, "book": 2.6 + (1.2 if n.get("star") else 0), "canon": 3}[k]
        n["r"] = round(base + min(2.5, deg[n["id"]] * 0.25), 2)

    # ---- layout: seeded 3D force simulation ---------------------------------------------------------------------
    rng = np.random.default_rng(20261220)
    K = len(CLUSTERS)
    anchors = []
    while len(anchors) < K:
        p = rng.normal(size=3)
        p = p / np.linalg.norm(p) * rng.uniform(0.45, 1.15)
        p[1] *= 0.7
        if all(np.linalg.norm(p - q) > 0.62 for q in anchors):
            anchors.append(p)
    anchors = np.array(anchors)
    spread = rng.uniform(0.16, 0.34, size=K)
    cid = {c[0]: i for i, c in enumerate(CLUSTERS)}
    idx = {n["id"]: i for i, n in enumerate(nodes)}
    P = np.array([anchors[cid[n["cluster"]]] + rng.normal(scale=spread[cid[n["cluster"]]], size=3) for n in nodes])
    V = np.zeros_like(P)
    E = np.array([(idx[e["a"]], idx[e["b"]]) for e in edges])
    A = np.array([anchors[cid[n["cluster"]]] for n in nodes])
    pull = np.array([0.02 if n["kind"] in ("book", "canon") else 0.045 for n in nodes]) * np.array([1.4 - spread[cid[n["cluster"]]] * 2 for n in nodes])
    for step in range(500):
        d = P[:, None, :] - P[None, :, :]
        dist2 = (d ** 2).sum(-1) + 1e-3
        F = (d / dist2[..., None] ** 1.5).sum(1) * 0.0009
        ea, eb = E[:, 0], E[:, 1]
        dv = P[eb] - P[ea]
        L = np.linalg.norm(dv, axis=1, keepdims=True) + 1e-9
        f = dv * ((L - 0.22) / L) * 0.04
        np.add.at(F, ea, f)
        np.add.at(F, eb, -f)
        F += (A - P) * pull[:, None]
        V = (V + F) * 0.82
        P += np.clip(V, -0.05, 0.05)
    P -= P.mean(0)
    P /= np.abs(P).max()
    for n, p in zip(nodes, P):
        n["x"], n["y"], n["z"] = (round(float(c), 4) for c in p)

    clusters = []
    for k, (key, label, _) in enumerate(CLUSTERS):
        mem = [n for n in nodes if n["cluster"] == key]
        own = [n for n in mem if n["kind"] not in ("book", "canon")]
        if not mem:
            continue
        c = np.array([[n["x"], n["y"], n["z"]] for n in own or mem]).mean(0)
        terms = [vocab[t] for t in np.argsort(-C[k])[:6]]
        clusters.append({"id": key, "label": label, "x": round(float(c[0]), 4), "y": round(float(c[1]), 4), "z": round(float(c[2]), 4),
                         "works": len(own), "books": len(mem) - len(own), "first": min(n["date"] for n in own) if own else None,
                         "terms": [surface_all[t].most_common(1)[0][0] for t in terms]})

    dates = sorted(n["date"] for n in nodes if n.get("date"))
    out = {"clusters": clusters, "nodes": nodes, "edges": edges, "start": min(START, dates[0]), "end": dates[-1],
           "counts": {"works": len(works), "books": sum(1 for n in drawn if n["kind"] == "book"), "canon": sum(1 for n in drawn if n["kind"] == "canon"),
                      "books_total": len(books), "books_unlinked": sum(1 for n in bnodes if n["kind"] == "book") - sum(1 for n in drawn if n["kind"] == "book"),
                      "edges": len(edges)},
           "method": __doc__.split("\n\n", 1)[1].strip()}
    (GEN / "constellation.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
    print(f"constellation.json: {len(works)} works, {len(drawn)} books and canon drawn ({out['counts']['books_unlinked']} books unlinked), "
          f"{len(edges)} edges; clusters " + ", ".join(f"{c['id']} {c['works']}+{c['books']}" for c in clusters))


if __name__ == "__main__":
    main()
