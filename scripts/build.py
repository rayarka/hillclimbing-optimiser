"""Assemble the page.

usage: python3 scripts/build.py [--audio path/to/clip.mp3] [--out index.html]

Reads regions/index.json (the order of the tabs), regions/<id>.json (labels, places, scenarios, colours),
src/template.html, and data/<id>.bin (made by scripts/prep_region.py).
Cities with "embed": true are baked into index.html; the others are fetched from data/<id>.bin when their tab is opened.
Without --audio the page has no built-in chase clip (assets/chase.mp3 is used if present).
"""
import argparse, base64, json, mimetypes, os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--audio", help="optional audio clip to embed for Benny Hill mode")
ap.add_argument("--out", default=os.path.join(root, "index.html"))
a = ap.parse_args()

PREP_ONLY = {"bbox", "names", "name_radius_m", "name_min_prom_m", "sigma_m", "cell_m", "sea", "tif"}
regions, embed = [], {}
for rid in json.load(open(os.path.join(root, "regions", "index.json"))):
    cfg = json.load(open(os.path.join(root, "regions", rid + ".json"), encoding="utf-8"))
    binp = os.path.join(root, "data", rid + ".bin")
    if not os.path.exists(binp):
        raise SystemExit("missing %s: run scripts/prep_region.py for %s first" % (binp, rid))
    if cfg.get("embed"):
        embed[rid] = base64.b64encode(open(binp, "rb").read()).decode()
    regions.append({k: v for k, v in cfg.items() if k not in PREP_ONLY})

audio = "null"
if a.audio:
    mime = mimetypes.guess_type(a.audio)[0] or "audio/mpeg"
    audio = json.dumps({"name": os.path.basename(a.audio), "mime": mime,
                        "b64": base64.b64encode(open(a.audio, "rb").read()).decode()}, separators=(",", ":"))
dump = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
html = open(os.path.join(root, "src", "template.html"), encoding="utf-8").read()
def datauri(n):
    return "data:image/png;base64," + base64.b64encode(open(os.path.join(root, "assets", n), "rb").read()).decode()
html = html.replace("__PHX128__", datauri("phoenix-icon-128.png")).replace("__PHX64__", datauri("phoenix-icon-64.png"))
html = html.replace("__AUDIO__", audio).replace("__REGIONS__", dump(regions)).replace("__EMBED__", dump(embed))
open(a.out, "w", encoding="utf-8").write(html)
print(a.out, round(len(html) / 1e6, 2), "MB;", "embedded:", list(embed), "| fetched:", [r["id"] for r in regions if r["id"] not in embed])
