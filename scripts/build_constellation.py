"""Merge concepts, co-authors, kindred researchers and the concordance into one graph; lay it out at build time.

Rings: concepts (inner), people (middle: co-authors sized by joint works; kindred researchers dashed), canon (outer).
Writes src/data/generated/constellation.json. The layout runs in scripts/layout_constellation.mjs (d3-force).
"""
import json, pathlib, subprocess, re
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "src" / "data" / "generated"

# concept id -> (label, essay tags, paper topics, kindred keywords)
CONCEPTS = {
    "passports": ("product passports", {"material-passports"}, {"passports"}, ("passport", "digital twin")),
    "decentral": ("decentralized data", {"self-sovereign-identity", "decentralization"}, {"decentral"}, ("blockchain",)),
    "reuse": ("reuse", {"reuse"}, {"reuse"}, ("reuse", "component")),
    "circular": ("circular economy", {"circulareconomy"}, set(), ("circular",)),
    "materials": ("materials & minerals", set(), {"materials"}, ("rare earth", "material efficiency")),
    "entropy": ("entropy", {"entropy"}, set(), ()),
    "property": ("property", {"intellectual-property", "post-scarcity"}, set(), ()),
    "agency": ("agency", {"agency"}, set(), ()),
    "ai": ("AI", {"ai", "ai-slop", "generative-ai-tools"}, {"ai"}, ()),
    "design": ("design", {"design", "aesthetics", "architecture"}, set(), ("bim",)),
    "metrics": ("measures & metrics", {"sustainability", "greenwashing", "metrics"}, set(), ()),
    "ubicomp": ("ubiquitous computing", {"ubiquitous-computing", "smart-buildings"}, set(), ()),
    "policy": ("science policy", set(), {"policy"}, ()),
    "education": ("teaching & XR", set(), {"education"}, ()),
}
MAX_COAUTHORS = 40


def main():
    papers = {p["id"]: p for p in json.loads((GEN / "papers.json").read_text())["papers"]}
    writing = json.loads((GEN / "writing.json").read_text())
    conc = json.loads((GEN / "concordance.json").read_text())
    people = json.loads((ROOT / "data" / "coauthors.json").read_text())

    nodes, edges = [], []
    nodes.append({"id": "me", "kind": "me", "label": "B. S. Byers"})

    # essays (latest version per series) and their concepts
    essay_concepts, essay_info = {}, {}
    for s in writing["series"]:
        for v in s["versions"]:
            cs = [cid for cid, (_, tags, _, _) in CONCEPTS.items() if tags & set(v["tags"])]
            essay_concepts[v["stem"]] = cs
            essay_info[v["stem"]] = {"title": v["title"], "url": v["url"], "slug": s["slug"], "v": v["v"], "latest": v["v"] == s["latest"]}

    concept_works = defaultdict(list)
    for stem, cs in essay_concepts.items():
        if essay_info[stem]["latest"]:
            for c in cs:
                concept_works[c].append({"title": essay_info[stem]["title"], "url": essay_info[stem]["url"], "kind": "essay"})
    for p in papers.values():
        for cid, (_, _, topics, _) in CONCEPTS.items():
            if topics & set(p["topics"]):
                concept_works[cid].append({"title": p["title"], "url": f"/papers/{p['id']}/", "kind": "paper", "year": p["year"]})
    for cid, (label, *_rest) in CONCEPTS.items():
        nodes.append({"id": f"c:{cid}", "kind": "concept", "label": label, "works": concept_works[cid][:12], "n": len(concept_works[cid])})
        edges.append({"a": "me", "b": f"c:{cid}", "w": len(concept_works[cid])})

    # co-authors: link to the concepts of their joint works
    cos = sorted(people["coauthors"], key=lambda c: (-c["joint_works"], c["name"]))[:MAX_COAUTHORS]
    for c in cos:
        pid = "p:" + re.sub(r"[^a-z0-9]+", "-", c["name"].lower()).strip("-")
        works = [papers[w] for w in c["joint_work_ids"] if w in papers]
        cc = Counter(t for w in works for t in w["topics"] if f"c:{t}" in {n["id"] for n in nodes})
        nodes.append({"id": pid, "kind": "coauthor", "label": c["name"], "joint": c["joint_works"],
                      "affiliation": c.get("affiliation_latest") or "",
                      "works": [{"title": w["title"], "url": f"/papers/{w['id']}/", "year": w["year"]} for w in works]})
        for t, n in cc.most_common(2):
            edges.append({"a": pid, "b": f"c:{t}", "w": n})
        if not cc:
            edges.append({"a": pid, "b": "me", "w": 1})

    # kindred researchers (not co-authors): dashed, linked by overlap area
    for k in people["kindred"]:
        pid = "k:" + re.sub(r"[^a-z0-9]+", "-", k["name"].lower()).strip("-")
        area = k["overlap_area"].lower()
        targets = [cid for cid, (_, _, _, keys) in CONCEPTS.items() if any(key in area for key in keys)][:2] or ["circular"]
        rep = k.get("representative_work") or {}
        nodes.append({"id": pid, "kind": "kindred", "label": k["name"], "affiliation": k.get("affiliation") or "",
                      "overlap": k["overlap_area"], "reason": k.get("reason") or "",
                      "rep": {"title": rep.get("title"), "year": rep.get("year"), "url": rep.get("doi")} if rep else None})
        for t in targets:
            edges.append({"a": pid, "b": f"c:{t}", "w": 1, "dashed": True})

    # canon: link to the concepts of the essays they share vocabulary with
    canon_links = defaultdict(Counter)
    canon_essays = defaultdict(list)
    for stem, d in conc["essays"].items():
        info = essay_info.get(stem)
        if not info or not info["latest"]:
            continue
        for m in d["matches"][:3]:
            canon_essays[m["canon"]].append({"title": info["title"], "url": info["url"], "terms": m["shared_terms"][:5],
                                             "sentence": m.get("canon_sentence", "")})
            for c in essay_concepts.get(stem, []):
                canon_links[m["canon"]][c] += m["cosine"]
    for cid_full, meta in conc["canon"].items():
        if cid_full not in canon_essays:
            continue
        nid = "g:" + cid_full.split(":")[1]
        nodes.append({"id": nid, "kind": "canon", "label": f"{meta['author'].split()[-1]}, {meta['title']}",
                      "author": meta["author"], "title": meta["title"], "essays": canon_essays[cid_full],
                      "gutenberg": f"https://www.gutenberg.org/ebooks/{cid_full.split(':')[1]}"})
        for c, w in canon_links[cid_full].most_common(2):
            edges.append({"a": nid, "b": f"c:{c}", "w": round(w, 4)})
        if not canon_links[cid_full]:
            edges.append({"a": nid, "b": "c:circular", "w": 0.001})

    graph = {"nodes": nodes, "edges": edges,
             "counts": {"concepts": len(CONCEPTS), "coauthors": len(cos), "coauthors_total": people["coauthor_count"],
                        "kindred": len(people["kindred"]), "canon": sum(1 for n in nodes if n["kind"] == "canon")}}
    raw = GEN / "constellation.raw.json"
    raw.write_text(json.dumps(graph, ensure_ascii=False))
    r = subprocess.run(["node", str(ROOT / "scripts" / "layout_constellation.mjs"), str(raw), str(GEN / "constellation.json")])
    raw.unlink()
    if r.returncode != 0:
        raise SystemExit("layout failed")
    print(f"constellation.json: {len(nodes)} nodes, {len(edges)} edges")


if __name__ == "__main__":
    main()
