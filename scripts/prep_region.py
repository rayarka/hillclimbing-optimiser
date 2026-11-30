"""Build a region data file from a 1-degree FABDEM tile.

usage: python3 scripts/prep_region.py regions/paris.json path/to/tile.tif [--out data/paris.bin] [--list-peaks N]

The region json supplies: bbox [lon_w, lat_s, lon_e, lat_n], cell_m (grid spacing in metres),
sigma_m (smoothing), sea (true if cells <= 0.5 m are sea), names [[name, lat, lon, optional min prominence in m], ...], name_radius_m.
The output grid is square in metres (local equirectangular projection), so the app can treat cells as square.
"""
import sys, json, argparse, os, numpy as np, rasterio
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hcpack import pack

ap = argparse.ArgumentParser()
ap.add_argument("cfg"); ap.add_argument("tif")
ap.add_argument("--out"); ap.add_argument("--list-peaks", type=int, default=0)
ap.add_argument("--min-prom", type=float, default=0.3)
a_ = ap.parse_args()
cfg = json.load(open(a_.cfg))
out = a_.out or "data/%s.bin" % cfg["id"]
SCALE = 100
lon_w, lat_s, lon_e, lat_n = cfg["bbox"]
CELL = float(cfg.get("cell_m", 60)); SIG = float(cfg.get("sigma_m", 60))
SEA = bool(cfg.get("sea", False))
lat0 = (lat_s + lat_n) / 2
M_LAT = 111200.0; M_LON = 111320.0 * np.cos(np.radians(lat0))
dlat, dlon = CELL / M_LAT, CELL / M_LON
W = int(round((lon_e - lon_w) / dlon)); H = int(round((lat_n - lat_s) / dlat))

r = rasterio.open(a_.tif); src = r.read(1).astype(np.float64)
src[src < -100] = 0
left, top = r.bounds.left, r.bounds.top           # pixel centres sit half a pixel inside
def scol(lon): return (lon - left) * 3600 - 0.5
def srow(lat): return (top - lat) * 3600 - 0.5
assert scol(lon_w) >= 0 and scol(lon_e) <= src.shape[1] and srow(lat_n) >= 0 and srow(lat_s) <= src.shape[0], "bbox leaves the tile"
if SEA:
    land_src = src > 0.5; src[~land_src] = 0
else:
    land_src = np.ones_like(src, bool)
cosl = np.cos(np.radians(lat0))
sy, sx = SIG / 30.9, SIG / (30.9 * cosl)            # gaussian sigma in source cells, per axis
sm = ndi.gaussian_filter(src, (sy, sx), mode="nearest")
lf = ndi.gaussian_filter(land_src.astype(np.float64), (sy, sx), mode="nearest") if SEA else None
jj, ii = np.mgrid[0:H, 0:W]
lon = lon_w + (ii + 0.5) * dlon; lat = lat_n - (jj + 0.5) * dlat
coords = np.array([srow(lat), scol(lon)])
sub = ndi.map_coordinates(sm, coords, order=1, mode="nearest")
land = ndi.map_coordinates(land_src.astype(np.float64), coords, order=1, mode="nearest") > 0.5 if SEA else np.ones((H, W), bool)
sub[~land] = 0
q = np.round(sub * SCALE).astype(np.int64)
q[land] = np.maximum(q[land], 1); q[~land] = 0
assert q.max() < 65535

# local maxima + prominence by descending flood (total order = (q, flat index))
flat = q.ravel(); land_idx = np.flatnonzero(land.ravel())
order = land_idx[np.lexsort((land_idx, flat[land_idx]))][::-1]
parent = {}; peak_of = {}; prom = {}; seen = np.zeros(H * W, bool)
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
off = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
for idx in order.tolist():
    y, x = divmod(idx, W); roots = set()
    for dy, dx in off:
        yy, xx = y + dy, x + dx
        if 0 <= yy < H and 0 <= xx < W:
            j = yy * W + xx
            if seen[j]: roots.add(find(j))
    seen[idx] = True
    if not roots:
        parent[idx] = idx; peak_of[idx] = idx; continue
    roots = sorted(roots, key=lambda rt: (flat[peak_of[rt]], peak_of[rt]), reverse=True)
    top_ = roots[0]; parent[idx] = top_
    for rt in roots[1:]:
        pk = peak_of[rt]; prom[pk] = (flat[pk] - flat[idx]) / SCALE; parent[rt] = top_
for rt in {find(i) for i in parent}:
    pk = peak_of[rt]
    # the highest point of a landmass: above sea level if there is sea, above the lowest cell otherwise
    prom[pk] = flat[pk] / SCALE if SEA else (flat[pk] - flat[land_idx].min()) / SCALE
peaks = [p for p in sorted(prom, key=lambda p: -flat[p]) if prom[p] >= a_.min_prom]
rec = np.zeros((len(peaks), 4), np.uint16)
for k, p in enumerate(peaks):
    y, x = divmod(p, W); rec[k] = (x, y, flat[p], min(65535, int(round(prom[p] * 100))))

if a_.list_peaks:
    print("top peaks (name me!):")
    for k in range(min(a_.list_peaks, len(peaks))):
        x, y, qq, pc = rec[k]
        print("  %2d  %.4f, %.4f   %6.1f m   prom %6.1f m" % (k, lat_n - (y + .5) * dlat, lon_w + (x + .5) * dlon, qq / SCALE, pc / 100))
    print("  by prominence:")
    for k in sorted(range(len(peaks)), key=lambda k: -int(rec[k][3]))[:a_.list_peaks]:
        x, y, qq, pc = rec[k]
        print("  %2d  %.4f, %.4f   %6.1f m   prom %6.1f m" % (k, lat_n - (y + .5) * dlat, lon_w + (x + .5) * dlon, qq / SCALE, pc / 100))

named = []; rad = cfg.get("name_radius_m", 500) / CELL
for ent in cfg.get("names", []):
    nm, la, lo = ent[:3]; mp = ent[3] if len(ent) > 3 else cfg.get("name_min_prom_m", 8)
    cx = (lo - lon_w) / dlon - 0.5; cy = (lat_n - la) / dlat - 0.5; best = None
    for k in range(len(peaks)):
        x, y, qq, pc = rec[k]
        if (x - cx) ** 2 + (y - cy) ** 2 <= rad ** 2 and pc >= mp * 100:
            if best is None or qq > rec[best][2]: best = k
    if best is None: print("no peak for", nm)
    else:
        named.append({"name": nm, "peak": int(best)})
        print("named %-28s -> %6.1f m (prom %5.1f)" % (nm, rec[best][2] / SCALE, rec[best][3] / 100))
meta = {"id": cfg["id"], "W": W, "H": H, "lon_w": lon_w, "lat_n": lat_n, "dlat": dlat, "dlon": dlon, "cell_m": CELL,
        "scale": SCALE, "npeaks": len(peaks), "named": named, "max_m": float(q.max() / SCALE),
        "min_m": float(q[land].min() / SCALE), "land_cells": int(land.sum())}
blob = pack(meta, q.astype("<u2").tobytes(), rec.astype("<u2").tobytes())
os.makedirs(os.path.dirname(out) or ".", exist_ok=True); open(out, "wb").write(blob)
print("W,H", W, H, "cell", CELL, "m; land", int(land.sum()), "peaks", len(peaks), "max %.1f min %.1f" % (q.max() / SCALE, q[land].min() / SCALE), "-> %s %.2f MB" % (out, len(blob) / 1e6))
