"""Small aggregates of the public Spotify profile for /listening/. data/spotify.json itself is never shipped.

Writes src/data/generated/music.json (kept under 150 KB) and src/data/generated/world.json (land outline).
"""
import json, random, pathlib, re, subprocess
from collections import Counter
from itertools import combinations

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "src" / "data" / "generated"
ORDER = ["classical", "jazz", "electronic", "indie", "dark", "folk", "soul", "hiphop", "world"]  # stacking order, chosen with the palette so neighbours stay distinct
SHORT = {"hiphop": "hip-hop", "soul": "soul & R&B", "jazz": "jazz", "electronic": "electronic", "dark": "dark electronic",
         "indie": "indie & rock", "folk": "folk & blues", "classical": "classical", "world": "world"}
# The fifteen travel and heritage playlists, placed by hand (approximate centre of the place named).
TRAVEL = {
    "2tPwXNoXWdBNX7AJ2RDBBc": ("Egypt", 26.8, 30.8), "3fYCGXBlSyee4JP3QyY0uC": ("Switzerland", 46.8, 8.2),
    "1guAKvwJTgfK9muto8qgMa": ("Native America", 39.5, -105.0), "2SRTZrv79xsu6Qv743M1A0": ("Ukraine", 49.0, 31.4),
    "5W52HzXpr2ExPPt7dy3gFr": ("The Norse world", 62.0, 10.0), "1pDfiXUMlz1QDkeJqmlSC1": ("Ottoman Turkey", 41.0, 29.0),
    "3dmaql6PJidpmHhOQHr8yJ": ("Japan", 36.2, 138.3), "2M8tJAhPShnUtae46Iw2IN": ("Italy", 42.5, 12.5),
    "3Pyyh4I3WJcf6QjUvLHsO3": ("Brazil", -14.2, -51.9), "6KITahoowXA6j6uBoUnITA": ("Scotland", 56.8, -4.2),
    "5OEz9OKF7jIxbVTlSKQq6z": ("Singapore", 1.35, 103.8), "2d5nPooTa6lTnN0Fo8bpZQ": ("India", 21.0, 78.0),
    "5k6CZZrgvjRTS7i5Tleseq": ("Latin America", 19.4, -99.1), "6AQDxMzvmTusMTAbKEmVuM": ("The Middle East", 33.3, 44.4),
    "2xeImHKyVnwnNhzh76TXvk": ("Africa", -1.3, 36.8),
}
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\U000E0000-\U000E007F\uFE0F\u200d]")


def clean(name):
    return re.sub(r"\s+", " ", EMOJI.sub("", name)).strip()


def main():
    s = json.loads((ROOT / "data" / "spotify.json").read_text())
    years = sorted(s["added_by_year_cluster"])
    river = []
    for y in years:
        row = s["added_by_year_cluster"][y]
        tot = sum(v for k, v in row.items() if k in ORDER) or 1
        river.append({"year": int(y), "total": sum(row.values()), **{k: round(row.get(k, 0) / tot, 4) for k in ORDER}})
    own = [p for p in s["playlists"] if p["kind"] in ("thematic", "annual") and p["tracks"]]
    top = sorted([a for a in s["artists"] if a.get("cluster") in ORDER], key=lambda a: (-a["track_count"], a["name"]))[:150]
    names = {a["name"] for a in top}
    co = Counter()
    for p in own:
        present = sorted({ar for t in p["tracks"] for ar in (t.get("artists") or [])[:1] if ar in names})
        for a, b in combinations(present, 2):
            co[(a, b)] += 1
    edges = [{"a": a, "b": b, "w": w} for (a, b), w in co.most_common(600)]
    # per cluster, a fixed sample of tracks from my own playlists for the "play something" buttons
    rnd = random.Random(1977)
    picks = {}
    for k in ORDER:
        seen, pool = set(), []
        for p in own:
            for t in p["tracks"]:
                if t.get("cluster") == k and t.get("uri", "").startswith("spotify:track:") and t["uri"] not in seen:
                    seen.add(t["uri"])
                    pool.append({"id": t["uri"].split(":")[-1], "title": clean(t["name"]), "artist": ", ".join((t.get("artists") or [])[:2])})
        pool.sort(key=lambda x: x["id"])
        picks[k] = rnd.sample(pool, min(40, len(pool)))
    travel = []
    for p in s["playlists"]:
        if p["id"] in TRAVEL:
            place, lat, lon = TRAVEL[p["id"]]
            travel.append({"id": p["id"], "name": clean(p["name"]), "place": place, "lat": lat, "lon": lon, "tracks": p["track_count"], "url": p["url"]})
    stats = {k: {"label": SHORT[k], "long": s["clusters"][k]["label"], "pct": s["cluster_stats"][k]["pct"],
                 "median_year": s["cluster_stats"][k]["median_year"], "median_bpm": s["cluster_stats"][k]["median_bpm"],
                 "top": [a for a, _ in s["cluster_stats"][k]["top_artists"][:5]]} for k in ORDER}
    out = {
        "order": ORDER, "clusters": stats, "river": river,
        "artists": [{"name": a["name"], "cluster": a["cluster"], "tracks": a["track_count"],
                     "playlists": [clean(n) for n, _ in Counter(p["name"] for p in own for t in p["tracks"] if a["name"] in (t.get("artists") or [])[:1]).most_common(3)]}
                    for a in top],
        "picks": picks,
        "edges": edges, "travel": sorted(travel, key=lambda t: t["lon"]),
        "now": s["profile"]["recently_played_artists_at_fetch"][:5],
        "voyager": [
            {"uri": "spotify:track:12EazBCuka2FhDM9E6xuF6", "id": "12EazBCuka2FhDM9E6xuF6", "title": "Brandenburg Concerto No. 2, first movement",
             "artist": "J. S. Bach; Karl Richter, Münchener Bach-Orchester", "record_track": 1},
            {"uri": "spotify:track:2P9nh9pTK96dE0b6NBbTSs", "id": "2P9nh9pTK96dE0b6NBbTSs", "title": "Dark Was the Night, Cold Was the Ground",
             "artist": "Blind Willie Johnson", "record_track": 26},
        ],
        "profile": {"playlists": s["profile"]["public_playlists"], "tracks": s["profile"]["track_entries_all_playlists"],
                    "unique_tracks": s["profile"]["unique_tracks_own_playlists"], "artists": s["profile"]["unique_artists_own_playlists"],
                    "url": s["profile"]["url"], "fetched": s["fetched_at"][:10]},
    }
    data = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    (GEN / "music.json").write_text(data)
    subprocess.run(["node", str(ROOT / "scripts" / "layout_artists.mjs"), str(GEN / "music.json")], check=True)
    subprocess.run(["node", str(ROOT / "scripts" / "build_worldmap.mjs"), str(GEN / "world.json")], check=True)
    print(f"music.json: {len(data) / 1024:.0f} KB, {len(out['artists'])} artists, {len(edges)} edges, {len(travel)} travel playlists")
    assert len(data) < 150 * 1024


if __name__ == "__main__":
    main()
