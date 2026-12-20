"""Write public/cv.json (JSON Resume, https://jsonresume.org/schema, extended) and src/data/generated/cv.json.

Sources: data/cv.yaml (Brandon's full CV, sanitized), the 35 records of publications.json, talks_press.json items
with verified: true, and the published essays. Never written: phone, postal address, a plain-text e-mail address.
The generated copy under src/ feeds the /cv/ page and the Person JSON-LD.
"""
import json, pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "src" / "data" / "generated"
SITE = "https://bsbyers.github.io"
FORBIDDEN = ("phone", "address", "email", "postal")


def ym(v):
    return None if v in (None, "present") else str(v)[:7]


def role(x, kind=None):
    out = {"name": x["org"], "location": x.get("location"), "position": x["title"].split("#")[0].strip(),
           "startDate": ym(x.get("start")), "endDate": ym(x.get("end")), "current": x.get("end") == "present",
           "highlights": x.get("highlights") or []}
    if x.get("supervisor"):
        out["supervisor"] = x["supervisor"]
    if kind:
        out["type"] = kind
    return {k: v for k, v in out.items() if v not in (None, [], "", False)}


def talk(x, kind):
    return {k: v for k, v in {"title": x["title"], "host": x["host"], "place": x.get("place"), "date": ym(x.get("date")),
                              "kind": x.get("kind") or kind, "notes": x.get("notes")}.items() if v}


def award(h):
    head, tail = h.rsplit(", ", 1)
    year = next((w for w in tail.split() if w.isdigit() and len(w) == 4), None)
    return {"title": head, "date": year, "text": h}


def main():
    src = yaml.safe_load((ROOT / "data" / "cv.yaml").read_text())
    papers = json.loads((GEN / "papers.json").read_text())["papers"]
    writing = json.loads((GEN / "writing.json").read_text())
    talks = [t for t in json.loads((ROOT / "data" / "talks_press.json").read_text()) if t.get("verified") is True]
    p = src["profiles"]
    zi = {"name": "Zurich Institute", "url": "https://www.zurichinstitute.org/", "position": "Co-founder", "current": True,
          "summary": "An independent think tank on knowledge, technology and human agency."}
    work = [role(x) for x in src["experience"]]
    work.insert(1, zi)
    cv = {
        "$schema": "https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json",
        "basics": {
            "name": "Brandon S. Byers",
            "honorificSuffix": "D.Sc.",
            "label": src["headline"],
            "image": SITE + "/assets/photos/headshot-square.jpg",
            "url": SITE + "/",
            "summary": src["bio"],
            "workWithMe": SITE + "/work-with-me/",
            "profiles": [
                {"network": "ORCID", "username": "0000-0002-8622-8529", "url": p["orcid"]},
                {"network": "Google Scholar", "username": "7ksucksAAAAJ", "url": p["scholar"]},
                {"network": "Medium", "username": "bsquared215", "url": p["medium"]},
                {"network": "LinkedIn", "username": "brandon-s-byers", "url": p["linkedin"]},
                {"network": "GitHub", "username": "bsbyers", "url": "https://github.com/bsbyers"},
                {"network": "ResearchGate", "username": "Brandon-Byers", "url": p["researchgate"]},
            ],
        },
        "work": work,
        "research": [role(x, "research") for x in src["research"]],
        "education": [
            {k: v for k, v in {"institution": e["institution"], "location": e.get("location"), "studyType": e["degree"],
                               "endDate": str(e["year"]), "advisors": e.get("advisors"), "dissertation": e.get("dissertation"),
                               "url": f"https://doi.org/{e['doi']}" if e.get("doi") else None, "notes": e.get("notes")}.items() if v}
            for e in src["education"]
        ],
        "publications": [
            {"name": x["title"], "publisher": x["venue"], "releaseDate": x["date"] or str(x["year"]), "url": x["url"],
             "doi": x["doi"], "type": x["type"], "status": "published",
             "authors": [a["name"] for a in x["authors"]] + (["et al."] if x["authors_truncated"] else []),
             "firstAuthor": x["first_author"], "summary": x["abstract"], "page": f"{SITE}/papers/{x['id']}/"}
            for x in papers
        ] + [
            {k: v for k, v in {"name": u["title"], "publisher": u["venue"], "status": "under review", "under_review": True,
                               "authors": u["authors"], "url": u.get("preprint"),
                               "note": "An asterisk marks co-first authors." if "*" in u["authors"] else None}.items() if v}
            for u in src["under_review"]
        ],
        "awards": [award(h) for h in src["honors"]],
        "teaching": src["teaching"],
        "invitedTalks": [talk(x, "invited talk") for x in src["invited_talks"]],
        "academicPresentations": [talk(x, "conference presentation") for x in src["academic_presentations"]],
        "exhibitionsAndMedia": [talk(x, None) for x in src["exhibitions_media"]],
        "advising": {"summary": src["advising"]["summary"],
                     "doctoral": "Advised doctoral students at Michigan State University on research design, scientific writing, and publication strategy.",
                     "masters": src["advising"]["masters"]},
        "service": src["service"],
        "skills": [{"name": k.replace("_", " ").capitalize(), "keywords": v} for k, v in src["skills"].items()],
        "talks": [
            {"name": t["title"], "kind": t["kind"], "date": t.get("date"), "venue": t.get("venue"), "url": t.get("url"),
             "summary": t.get("description"), **({"honor": t["honor"]} if t.get("honor") else {})}
            for t in talks
        ],
        "writing": [
            {"name": v["title"] + (f": {v['subtitle']}" if v["subtitle"] else ""), "date": v["date"], "version": v["v"],
             "url": f"{SITE}{v['url']}", "source": f"{SITE}{v['url']}essay.md", "sha256": v["sha256"],
             "originallyPublished": v["venue"], "originalUrl": v["original_url"], "summary": v["summary"],
             "license": "CC BY-NC 4.0", **({"supersededBy": v["superseded_by"]} if v.get("superseded_by") else {})}
            for s in writing["series"] for v in reversed(s["versions"])
        ] + [{"name": e["title"], "date": e["date"], "url": e["url"], "external": True,
              **({"venue": e["venue"]} if e.get("venue") else {})} for e in writing["external"]],
        "meta": {"canonical": f"{SITE}/cv.json", "version": "2", "human": f"{SITE}/cv/",
                 "note": "Generated at build time from the site's data files and Brandon's CV. No phone, postal address or e-mail address."},
    }
    text = json.dumps(cv, ensure_ascii=False, indent=1)
    for k in FORBIDDEN:
        assert f'"{k}"' not in text.lower(), f"forbidden key in cv.json: {k}"
    assert "@" not in text.replace("@bsquared215", ""), "something that looks like an e-mail address is in cv.json"
    (ROOT / "public" / "cv.json").write_text(text)
    (GEN / "cv.json").write_text(text)
    print(f"cv.json: {len(cv['publications'])} publications ({len(src['under_review'])} under review), {len(cv['talks'])} talks, "
          f"{len(cv['writing'])} writing items, {len(cv['advising']['masters'])} Master's advisees")


if __name__ == "__main__":
    main()
