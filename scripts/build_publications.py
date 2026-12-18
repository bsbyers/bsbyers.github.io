"""Read data/publications.json; write src/data/generated/papers.json (sorted, slugged, BibTeX, topics, totals).

Only the 35 verified records in publications.json are used. Nothing is added here.
"""
import json, re, unicodedata, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "publications.json"
OUT = ROOT / "src" / "data" / "generated" / "papers.json"

# Site topics: a plain-language grouping of the 35 records, assigned by hand from titles and abstracts.
TOPIC_LABELS = {
    "passports": "product passports & tracking",
    "decentral": "decentralized data & identity",
    "reuse": "reuse & circular design",
    "materials": "materials & minerals",
    "education": "education & immersive tools",
    "policy": "science policy",
    "wellbeing": "buildings & wellbeing",
    "ai": "AI & inspection",
}
TOPICS = {
    "granito-2026-construction-memory-dna-passports": ["passports", "materials"],
    "melo-2026-desert-sands-cement": ["materials"],
    "leon-miquel-2026-regolith-cementitious-reactivity": ["materials"],
    "byers-2026-rare-earths-secondary-feedstocks": ["materials"],
    "li-2026-ai-aided-carbonated-well-cement": ["materials", "ai"],
    "li-2026-bridgelvm": ["ai"],
    "byers-2026-rare-earths-dataset": ["materials"],
    "byers-2025-ssiot-self-sovereign-identity-of-things": ["decentral", "passports"],
    "earle-2025-gamified-vr-material-reuse": ["education", "reuse"],
    "byers-2025-decentralized-phygital-identifiers": ["decentral", "passports"],
    "byers-2025-xr-devices-disassembly-classroom": ["education", "reuse"],
    "byers-2025-crc-circular-economy-decarbonizing-construction": ["reuse"],
    "blum-2025-data-carrier-performance-realistic-experiments": ["passports"],
    "bucher-2025-decentralized-data-networks": ["decentral"],
    "byers-2025-post-hazard-infrastructure-restoration": ["reuse"],
    "byers-2025-post-hazard-survey-dataset": ["reuse"],
    "schonfelder-2025-steel-element-reuse-ontology": ["reuse", "passports"],
    "byers-2025-data-carriers-circular-construction": ["passports"],
    "de-wolf-2024-d5-digital-circular-workflow": ["reuse", "passports"],
    "byers-2024-tokenized-product-passports-ec3": ["decentral", "passports"],
    "rodionova-2024-ril-277-timber-lifecycle-design": ["reuse"],
    "byers-2024-data-carrier-analysis-dataset": ["passports"],
    "byers-2024-the-academic-construction-material-reuse": ["reuse", "passports"],
    "byers-2024-tokenized-passports-survey-dataset": ["decentral", "passports"],
    "byers-2024-phd-thesis-circular-construction-supply-chains": ["passports", "decentral"],
    "byers-2024-spc-review-information-gap-material-reuse": ["reuse", "passports"],
    "mollaei-2023-global-building-material-recovery": ["reuse"],
    "byers-2023-peer-review-in-a-pickle": ["policy"],
    "dounas-2023-blockchain-oracles-aec": ["decentral"],
    "byers-2023-qr-code-material-passports": ["passports"],
    "byers-2023-embodied-carbon-laser-scanning-ialcce": ["reuse"],
    "de-wolf-2023-whole-life-cycle-eu-levels": ["reuse"],
    "xiong-2022-reality-capture-site-scanning-iass": ["reuse"],
    "byers-2022-engraved-qr-codes-ec3": ["passports"],
    "altaf-2022-crowdsourced-surveys-wellbeing": ["wellbeing"],
}
TYPE_LABELS = {
    "journal-article": "journal article", "conference-paper": "conference paper", "dataset": "dataset",
    "thesis": "thesis", "book-chapter": "book chapter", "policy": "policy review", "magazine": "magazine",
    "preprint": "preprint", "other": "guideline",
}
BIB_TYPE = {
    "journal-article": "article", "conference-paper": "inproceedings", "dataset": "misc", "thesis": "phdthesis",
    "book-chapter": "incollection", "policy": "article", "magazine": "article", "preprint": "misc", "other": "book",
}


def ascii_slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def bib_name(name):
    parts = name.split()
    if len(parts) == 1:
        return name
    # keep particles with the surname (De Wolf, de Melo, Leon Miquel cannot be inferred; keep last word otherwise)
    particles = {"de", "van", "von", "der", "da", "di", "le", "la"}
    i = len(parts) - 1
    while i > 1 and parts[i - 1].lower() in particles:
        i -= 1
    return " ".join(parts[i:]) + ", " + " ".join(parts[:i])


def bib_escape(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


def bibtex(p):
    first = p["authors"][0]["name"].split()[-1] if p["authors"] else "anon"
    word = next((w for w in re.findall(r"[A-Za-z]+", p["title"]) if len(w) > 3), "work")
    key = f"{ascii_slug(first)}{p['year']}{ascii_slug(word)}"
    t = BIB_TYPE[p["type"]]
    fields = [("title", "{" + bib_escape(p["title"]) + "}")]
    authors = " and ".join(bib_name(a["name"]) for a in p["authors"])
    if p.get("authors_truncated"):
        authors += " and others"
    fields.append(("author", authors))
    venue = p.get("venue") or ""
    if t == "article":
        fields.append(("journal", bib_escape(venue)))
    elif t in ("inproceedings", "incollection"):
        fields.append(("booktitle", bib_escape(venue)))
    elif t == "phdthesis":
        fields.append(("school", "ETH Zurich"))
    elif t == "book":
        fields.append(("publisher", bib_escape(venue)))
    else:
        fields.append(("howpublished", bib_escape(venue)))
    fields.append(("year", str(p["year"])))
    if p.get("doi"):
        fields.append(("doi", p["doi"]))
    if p.get("url"):
        fields.append(("url", p["url"]))
    body = ",\n".join(f"  {k} = {{{v}}}" if not v.startswith("{") else f"  {k} = {v}" for k, v in fields)
    return key, f"@{t}{{{key},\n{body}\n}}"


def main():
    pubs = json.loads(SRC.read_text())
    out = []
    for p in pubs:
        key, bib = bibtex(p)
        topics = TOPICS.get(p["id"], [])
        out.append({
            "id": p["id"],
            "title": p["title"],
            "title_en": p.get("title_en"),
            "year": p["year"],
            "date": p.get("date"),
            "type": p["type"],
            "type_label": TYPE_LABELS.get(p["type"], p["type"]),
            "venue": p.get("venue"),
            "authors": [{"name": a["name"], "me": bool(a.get("is_brandon")), "orcid": a.get("orcid")} for a in p["authors"]],
            "authors_truncated": bool(p.get("authors_truncated")),
            "first_author": bool(p.get("first_author")),
            "co_first_author": bool(p.get("co_first_author")),
            "doi": p.get("doi"),
            "url": p.get("url") or (f"https://doi.org/{p['doi']}" if p.get("doi") else None),
            "oa_pdf_url": p.get("oa_pdf_url"),
            "abstract": p.get("abstract"),
            "keywords": p.get("keywords") or [],
            "openalex_topics": p.get("topics") or [],
            "topics": topics,
            "cited_by_count": p.get("cited_by_count"),
            "bibtex_key": key,
            "bibtex": bib,
        })
    out.sort(key=lambda x: (str(x["date"] or x["year"]), x["title"]), reverse=True)
    non_data = [x for x in out if x["type"] != "dataset"]
    totals = {
        "records": len(out),
        "works": len(non_data),
        "datasets": len(out) - len(non_data),
        "first_author": sum(1 for x in non_data if x["first_author"]),
        "journal_articles": sum(1 for x in out if x["type"] == "journal-article"),
        "conference_papers": sum(1 for x in out if x["type"] == "conference-paper"),
        "open_access": sum(1 for x in out if x["oa_pdf_url"]),
        "years": sorted({x["year"] for x in out}, reverse=True),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"totals": totals, "topic_labels": TOPIC_LABELS, "papers": out}, ensure_ascii=False, indent=1))
    print(f"papers.json: {len(out)} records, {totals['first_author']} first-author works")


if __name__ == "__main__":
    main()
