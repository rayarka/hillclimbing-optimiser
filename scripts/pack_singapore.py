"""Pack the original Singapore files (data/fabdem.*, made by scripts/prep.py) into data/singapore.bin.
usage: python3 scripts/pack_singapore.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hcpack import pack
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = os.path.join(root, "data")
m = json.load(open(os.path.join(d, "fabdem.meta.json")))
m.update(id="singapore", dlat=1 / 3600, dlon=1 / 3600, cell_m=30.8)
blob = pack(m, open(os.path.join(d, "fabdem.dem.u16"), "rb").read(), open(os.path.join(d, "fabdem.peaks.u16"), "rb").read())
open(os.path.join(d, "singapore.bin"), "wb").write(blob)
print("data/singapore.bin", round(len(blob) / 1e6, 2), "MB")
