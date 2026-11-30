"""Shared packer for region data files.

File layout (gzip-compressed):  u32 little-endian metaLen | meta JSON (utf-8) | dem (u16 LE, W*H) | peaks (u16 LE, npeaks*4)
"""
import gzip, json, struct

def pack(meta, dem_bytes, peaks_bytes):
    mj = json.dumps(meta, separators=(",", ":")).encode()
    return gzip.compress(struct.pack("<I", len(mj)) + mj + dem_bytes + peaks_bytes, 9)

def unpack(blob):
    raw = gzip.decompress(blob)
    n = struct.unpack_from("<I", raw, 0)[0]
    meta = json.loads(raw[4:4 + n])
    o = 4 + n
    dem = raw[o:o + meta["W"] * meta["H"] * 2]
    peaks = raw[o + len(dem):]
    return meta, dem, peaks
