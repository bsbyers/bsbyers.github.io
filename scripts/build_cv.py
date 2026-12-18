"""Write public/cv.json: JSON Resume (https://jsonresume.org/schema) extended with publications, talks and writing.

Only verified items: the 35 records of publications.json, talks_press.json items with verified: true,
and published essays. Roles and education are limited to what the repository's data supports.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "src" / "data" / "generated"
SITE = "https://bsbyers.github.io"


def main():
    papers = json.loads((GEN / "papers.json").read_text())["papers"]
    writing = json.loads((GEN / "writing.json").read_text())
    talks = [t for t in json.loads((ROOT / "data" / "talks_press.json").read_text()) if t.get("verified") is True]
    cv = {
        "$schema": "https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json",
        "basics": {
            "name": "Brandon S. Byers",
            "label": "D.Sc. (ETH Zurich). Technology and ventures at FedTech; co-founder of the Zurich Institute.",
            "url": SITE + "/",
            "summary": ("Engineer and writer on circular construction, digital and material product passports, decentralized identity "
                        "for things, critical and extraterrestrial materials, intellectual property, and human agency. "
                        "Open to paid engagements as a co-author, speaker, consultant or advisor, and collaborator: " + SITE + "/work-with-me/"),
            "email": None,
            "profiles": [
                {"network": "ORCID", "username": "0000-0002-8622-8529", "url": "https://orcid.org/0000-0002-8622-8529"},
                {"network": "Google Scholar", "username": "7ksucksAAAAJ", "url": "https://scholar.google.com/citations?user=7ksucksAAAAJ"},
                {"network": "Medium", "username": "bsquared215", "url": "https://medium.com/@bsquared215"},
                {"network": "LinkedIn", "username": "brandon-s-byers", "url": "https://www.linkedin.com/in/brandon-s-byers/"},
                {"network": "GitHub", "username": "bsbyers", "url": "https://github.com/bsbyers"},
                {"network": "ResearchGate", "username": "Brandon-Byers", "url": "https://www.researchgate.net/profile/Brandon-Byers"},
            ],
        },
        "work": [
            {"name": "FedTech", "position": "Technology and ventures", "summary": "Current role."},
            {"name": "Zurich Institute", "url": "https://www.zurichinstitute.org/", "position": "Co-founder",
             "summary": "An independent think tank on knowledge, technology and human agency."},
            {"name": "ETH Zurich, Chair of Circular Engineering for Architecture", "url": "https://cea.ibi.ethz.ch/",
             "position": "Doctoral researcher", "startDate": "2021-09",
             "summary": "Doctoral research on decentralized building product passports for tracking and tracing reused materials (D.Sc. 2024)."},
            {"name": "AECOM", "position": "Engineer",
             "summary": "Eight months at Mosul Dam (2018 to 2019), on the grouting program for the foundation."},
        ],
        "education": [
            {"institution": "ETH Zurich", "studyType": "D.Sc. (Doctor of Sciences, equivalent to a PhD)", "endDate": "2024",
             "area": "Circular Construction Supply Chains: Implementing Decentralized Building Product Passports for Tracking and Tracing Reused Materials",
             "url": "https://doi.org/10.3929/ethz-b-000715671"},
            {"institution": "Stanford University", "studyType": "M.S."},
            {"institution": "Georgia Institute of Technology", "studyType": "B.S."},
        ],
        "publications": [
            {"name": p["title"], "publisher": p["venue"], "releaseDate": p["date"] or str(p["year"]), "url": p["url"],
             "doi": p["doi"], "type": p["type"], "authors": [a["name"] for a in p["authors"]] + (["et al."] if p["authors_truncated"] else []),
             "firstAuthor": p["first_author"], "summary": p["abstract"], "page": f"{SITE}/papers/{p['id']}/"}
            for p in papers
        ],
        "talks": [
            {"name": t["title"], "kind": t["kind"], "date": t.get("date"), "venue": t.get("venue"), "url": t.get("url"),
             "summary": t.get("description")}
            for t in talks
        ],
        "writing": [
            {"name": v["title"] + (f": {v['subtitle']}" if v["subtitle"] else ""), "date": v["date"], "version": v["v"],
             "url": f"{SITE}{v['url']}", "source": f"{SITE}{v['url']}essay.md", "sha256": v["sha256"],
             "originallyPublished": v["venue"], "originalUrl": v["original_url"], "summary": v["summary"],
             **({"supersededBy": v["superseded_by"]} if v.get("superseded_by") else {})}
            for s in writing["series"] for v in reversed(s["versions"])
        ] + [{"name": e["title"], "date": e["date"], "url": e["url"], "external": True} for e in writing["external"]],
        "meta": {"canonical": f"{SITE}/cv.json", "version": "1", "note": "Generated at build time from the site's data files. Only verified items are included."},
    }
    cv["basics"].pop("email")
    out = ROOT / "public" / "cv.json"
    out.write_text(json.dumps(cv, ensure_ascii=False, indent=1))
    print(f"cv.json: {len(cv['publications'])} publications, {len(cv['talks'])} talks, {len(cv['writing'])} writing items")


if __name__ == "__main__":
    main()
