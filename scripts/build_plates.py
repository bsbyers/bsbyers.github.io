"""Map each essay, article and paper to its icon (src/data/generated/plates.json).

The icons themselves are 3D scenes rendered and simplified by hand-run tools in assets-src/icons3d (see its README);
this step only says which piece shows which icon, and fails if a file is missing.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "src" / "data" / "generated"
DIR = ROOT / "public" / "assets" / "plates"
ALT = {
    "hourglass": "An hourglass with its upper bulb still full",
    "slop": "Houses leaving a machine on a conveyor belt, each more warped than the last",
    "armory": "An armory with a sawtooth roof, and a share certificate standing in front of it",
    "entropy": "A neat cube of blocks beside the same blocks scattered on the ground",
    "neighborhood": "Houses on hexagonal plots, linked directly to one another by arcs",
    "chip": "A tower block standing in a computer chip socket",
    "target": "A large triangle beside an archery target with an arrow in it",
    "dome": "A geodesic dome made of mismatched timber struts",
    "globe": "A geodesic globe on a desk stand",
    "ot": "A water tower, a pump house and a locked control cabinet, its network cable unplugged",
    "phone": "A phone scanning the code on a salvaged beam",
    "jar": "A manuscript in a pickle jar",
    "crane": "A crane lifting a wall panel out of a building frame",
    "beamqr": "Stacked timber beams, one with a QR code plate",
    "tags": "A QR tag, a radio tag and a barcode tag hanging from a beam",
    "dna": "A DNA helix rising from a block of concrete",
    "dunes": "A concrete test cylinder standing in sand dunes",
    "moon": "A 3D-printed shelter among craters on the Moon",
    "magnet": "A horseshoe magnet pulling pieces of ore from a pile",
    "well": "A derrick over a cased well, shown in section",
    "bridge": "A drone inspecting an arch bridge and marking a crack",
    "key": "A key whose bow is a QR code",
    "phygital": "A cube, half solid and half wireframe",
    "vr": "A VR headset above the building frame it shows",
    "joint": "A timber joint coming apart",
    "book": "An open book with a building standing on its page",
    "truck": "A flatbed truck carrying salvaged beams",
    "mesh": "Blocks linked to each other in a network with no centre",
    "broken": "A broken bridge, its middle span being lifted back",
    "ibeams": "A stack of steel I-beams",
    "exploded": "A house taken apart into layers",
    "coins": "Stacks of tokens, one stamped with a house",
    "timberhouse": "A multi-storey timber frame",
    "chain": "A chain with one marked link",
    "magnifier": "A magnifying glass over reclaimed blocks",
    "pallet": "Reclaimed bricks stacked on a pallet",
    "oracle": "A house inside a crystal ball, wired to a chain of blocks",
    "scanner": "A laser scanner on a tripod measuring a steel column",
    "balance": "A balance weighing a building against a weight",
    "room": "A room in section, with a window, a chair, a plant and a lamp",
}
WRITING = {
    "from-armory-to-shareholder": "armory",
    "when-scarcity-inverts": "hourglass", "the-rise-of-the-slopitect": "slop", "circular-economy-is-about-mitigating-entropy": "entropy",
    "future-of-living-decentralized-sustainability": "neighborhood", "what-if-we-let-our-buildings-become-ubiquitous-computers": "chip",
    "green-triangle-greenwashing-and-goodharts-law": "target", "on-the-aesthetics-of-reuse": "dome",
    "buckminster-fuller-and-the-circular-economy": "globe", "get-your-operational-technology-off-the-internet": "ot",
    "x:academic": "phone", "x:mitspr": "jar", "x:holcim": "crane",
}
PAPERS = {
    "granito-2026-construction-memory-dna-passports": "dna", "melo-2026-desert-sands-cement": "dunes",
    "leon-miquel-2026-regolith-cementitious-reactivity": "moon", "byers-2026-rare-earths-secondary-feedstocks": "magnet",
    "li-2026-ai-aided-carbonated-well-cement": "well", "byers-2026-rare-earths-dataset": "magnet", "li-2026-bridgelvm": "bridge",
    "byers-2025-ssiot-self-sovereign-identity-of-things": "key", "earle-2025-gamified-vr-material-reuse": "vr",
    "byers-2025-decentralized-phygital-identifiers": "phygital", "byers-2025-xr-devices-disassembly-classroom": "joint",
    "byers-2025-crc-circular-economy-decarbonizing-construction": "book", "blum-2025-data-carrier-performance-realistic-experiments": "truck",
    "bucher-2025-decentralized-data-networks": "mesh", "byers-2025-post-hazard-infrastructure-restoration": "broken",
    "byers-2025-post-hazard-survey-dataset": "broken", "schonfelder-2025-steel-element-reuse-ontology": "ibeams",
    "byers-2025-data-carriers-circular-construction": "tags", "de-wolf-2024-d5-digital-circular-workflow": "exploded",
    "byers-2024-tokenized-product-passports-ec3": "coins", "rodionova-2024-ril-277-timber-lifecycle-design": "timberhouse",
    "byers-2024-data-carrier-analysis-dataset": "tags", "byers-2024-the-academic-construction-material-reuse": "phone",
    "byers-2024-tokenized-passports-survey-dataset": "coins", "byers-2024-phd-thesis-circular-construction-supply-chains": "chain",
    "byers-2024-spc-review-information-gap-material-reuse": "magnifier", "mollaei-2023-global-building-material-recovery": "pallet",
    "byers-2023-peer-review-in-a-pickle": "jar", "dounas-2023-blockchain-oracles-aec": "oracle", "byers-2023-qr-code-material-passports": "beamqr",
    "byers-2023-embodied-carbon-laser-scanning-ialcce": "scanner", "de-wolf-2023-whole-life-cycle-eu-levels": "balance",
    "xiong-2022-reality-capture-site-scanning-iass": "scanner", "byers-2022-engraved-qr-codes-ec3": "beamqr", "altaf-2022-crowdsourced-surveys-wellbeing": "room",
}
FALLBACK = {"passports": "beamqr", "decentral": "mesh", "reuse": "crane", "materials": "magnet", "education": "vr", "policy": "jar", "wellbeing": "room", "ai": "bridge"}


def entry(s):
    files = {"day": f"{s}-day.webp", "thumb": f"{s}-thumb.webp", "night": f"{s}-night.png"}
    for f in files.values():
        if not (DIR / f).exists():
            raise SystemExit(f"missing icon file {f}: run assets-src/icons3d (see README there)")
    if not (ROOT / "public" / "assets" / "og" / f"{s}.jpg").exists():
        raise SystemExit(f"missing share image for {s}: run node scripts/make_og.mjs")
    return {k: f"/assets/plates/{f}" for k, f in files.items()} | {"og": f"/assets/og/{s}.jpg", "alt": ALT[s] + "."}


def main():
    writing = json.loads((GEN / "writing.json").read_text())
    papers = json.loads((GEN / "papers.json").read_text())["papers"]
    out = {k: entry(WRITING[k]) for k in [s["slug"] for s in writing["series"]] + [e["key"] for e in writing["external"]]}
    for p in papers:
        out[f"paper:{p['id']}"] = entry(PAPERS.get(p["id"]) or FALLBACK[(p["topics"] or ["reuse"])[0]])
    (GEN / "plates.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"plates: {len({v['day'] for v in out.values()})} icons for {len(out)} items")


if __name__ == "__main__":
    main()
