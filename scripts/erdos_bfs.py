"""Run by hand (not part of the build): python3 scripts/erdos_bfs.py. The checked result is data/erdos.json.

Bidirectional BFS on the OpenAlex co-author graph from Brandon S. Byers to Paul Erdős.
Works with more than MAXA authors are ignored as edges (hyper-authorship). Caches every API page."""
import json, pathlib, sys, time, urllib.parse, urllib.request, hashlib
CACHE = pathlib.Path(__file__).resolve().parent.parent / ".cache" / "erdos"; CACHE.mkdir(parents=True, exist_ok=True)
MAXA = 30
import re
BAD = re.compile(r"\b(problems?|solutions?|errata|erratum|corrigendum|editorial|obituary|book reviews?|reviews|index|contents|announcements?)\b", re.I)
SEL = "id,display_name,publication_year,authorships,doi"
calls = 0
def get(url):
    global calls
    h = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".json")
    if h.exists(): return json.loads(h.read_text())
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "erdos-bfs/1.0"}), timeout=60) as r:
                d = json.load(r); h.write_text(json.dumps(d)); calls += 1; return d
        except Exception as e:
            print("retry", e, file=sys.stderr); time.sleep(2 * (i + 1))
    raise SystemExit("api failed")
def works_of(ids):
    out = []
    ids = sorted(ids)
    def batch(chunk):
        f = "author.id:" + "|".join(chunk)
        first = get("https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": f, "select": SEL, "per-page": 200, "page": 1}))
        n = first["meta"]["count"]
        if n > 10000 and len(chunk) > 1:
            h = len(chunk) // 2
            return batch(chunk[:h]) + batch(chunk[h:])
        res = list(first["results"])
        for p in range(2, min(50, -(-n // 200)) + 1):
            res += get("https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": f, "select": SEL, "per-page": 200, "page": p}))["results"]
        return res
    for k in range(0, len(ids), 40):
        out += batch(ids[k:k+40])
    return out
def short(a): return a.rsplit("/", 1)[-1]
START, GOAL = "A5077410153", "A5077107126"
par = {0: {START: None}, 1: {GOAL: None}}   # node -> (prev node, work)
front = {0: {START}, 1: {GOAL}}
names = {}
depth = {0: 0, 1: 0}
meet = None
while not meet:
    side = 0 if len(front[0]) <= len(front[1]) else 1
    print(f"expand side {side} depth {depth[side]} frontier {len(front[side])}", file=sys.stderr)
    nxt = set()
    ws = works_of(front[side])
    print(f"  {len(ws)} works, calls so far {calls}", file=sys.stderr)
    for w in ws:
        au = [short(a["author"]["id"]) for a in w["authorships"] if a.get("author", {}).get("id")]
        if len(au) > MAXA or len(au) < 2: continue
        if BAD.search(w.get("display_name") or ""): continue   # problem sections list separate proposers, not co-authors
        for a in w["authorships"]:
            if a.get("author", {}).get("id"): names[short(a["author"]["id"])] = a["author"]["display_name"]
        inf = [a for a in au if a in front[side]]
        for x in inf:
            for y in au:
                if y not in par[side]:
                    par[side][y] = (x, w["id"], w.get("display_name"), w.get("publication_year"), w.get("doi"))
                    nxt.add(y)
    depth[side] += 1
    front[side] = nxt
    common = set(par[0]) & set(par[1])
    if common:
        def chain(n):
            a, x = [], n
            while par[0][x]: a.append(par[0][x]); x = par[0][x][0]
            return a
        best = min(common, key=lambda n: (len(chain(n)), n))
        meet = best
json.dump({"meet": meet, "par0": par[0], "par1": par[1], "names": names, "depth": depth}, open(CACHE / "result.json", "w"))
def walk(p, n):
    out = []
    while p[n]: out.append((n, p[n])); n = p[n][0]
    return out
left = list(reversed(walk(par[0], meet)))   # from Byers to meet
right = walk(par[1], meet)                   # from meet to Erdős
hops = [(prev, n, w) for n, (prev, *w) in left] + [(n, prev, w) for n, (prev, *w) in right]
print("Erdős number:", len(hops))
for a, b, w in hops:
    print(f"{names.get(a, a)} ({a}) -- {names.get(b, b)} ({b}): {w[1]} ({w[2]}) {w[0]} {w[3] or ''}")
print("API calls:", calls)
