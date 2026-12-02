# Diff the user's live CapCut draft against our packaged zip: what did they change by hand?
import json, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capcut_kit import drafts_dir
name, zp = sys.argv[1], sys.argv[2]
live = json.load(open(os.path.join(drafts_dir(), name, "draft_content.json"), encoding="utf-8"))
orig = json.loads(zipfile.ZipFile(zp).read(f"{name}/draft_content.json").decode("utf-8"))
def segs(d):
    mats = {m["id"]: os.path.basename(m["path"]) for k in ("videos", "audios") for m in d["materials"].get(k, [])}
    out = {}
    for tr in d["tracks"]:
        out[tr.get("name") or tr["type"]] = sorted((round(s["target_timerange"]["start"] / 1e6, 3), round(s["target_timerange"]["duration"] / 1e6, 3),
              mats.get(s["material_id"], s["material_id"][:6]), round(s["source_timerange"]["start"] / 1e6, 3) if s.get("source_timerange") else None,
              round(s.get("volume", 1), 2)) for s in tr["segments"])
    return out
L, O = segs(live), segs(orig)
snap = lambda x: (round(x[0] * 30) / 30, round(x[1] * 30) / 30, x[2], None if x[3] is None else round(x[3] * 30) / 30, x[4])
for k in sorted(set(L) | set(O)):
    a, b = [snap(x) for x in O.get(k, [])], [snap(x) for x in L.get(k, [])]
    if a != b:
        print("TRACK", k, len(a), "->", len(b))
        for x in a:
            if x not in b: print("   - ", x)
        for x in b:
            if x not in a: print("   + ", x)
