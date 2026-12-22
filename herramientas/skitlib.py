"""PS3 Tales of Vesperia skit (chat.svo VC####J.DAT) helpers.

DAT = TLZC(type 4) -> FPS4 (no names, entry 0x10) -> [SWG, texture table, textures, TO8CHTX, SE3]

SWG (big-endian) timeline records, 0x14 bytes, stored right before the character table
(header 0x7C = char table offset, 0x80 = count):
    kind, labels_ptr, n_labels, frames_ptr, n_frames
frames_ptr -> n_frames x (state_ptr, count)   (precomputed display state per frame)
labels_ptr -> n_labels x (label_index, frame)
"""
import struct
from tlzc import decompress

def u32(d, o): return struct.unpack_from('>I', d, o)[0]

def split_fps4(d):
    assert d[:4] == b'FPS4'
    cnt, hsz, start, esz = struct.unpack_from('>IIIH', d, 4)
    out = []
    for i in range(cnt):
        off, pad, size = struct.unpack_from('>III', d, hsz + i * esz)
        if size == 0 and off == 0: continue
        out.append((off, pad, size))
    return [(o, p, s) for o, p, s in out if s]

def load_dat(raw):
    d = decompress(raw)
    ents = split_fps4(d)
    return d, ents, [d[o:o + s] for o, p, s in ents]

def timeline_records(swg):
    """Timeline records = character-table entries of kind 5 (header 0x7C/0x80: (kind, ptr) pairs).
    Returns (records_start, [ [off, labels_ptr, n_labels, frames_ptr, n_frames, kind], ... ]);
    the root timeline is the last one."""
    assert swg[:4] == b'SWG\0'
    ct, cn = u32(swg, 0x7C), u32(swg, 0x80)
    ptrs = sorted(p for k, p in (struct.unpack_from('>II', swg, ct + 8 * i) for i in range(cn)) if k == 5)
    recs = []
    for p in ptrs:
        k, lp, nl, fp, nf = struct.unpack_from('>5I', swg, p)
        recs.append([p, lp, nl, fp, nf, k])
    return (ptrs[0] if ptrs else ct), recs

def swg_strings(swg):
    n, tp = u32(swg, 0xA0), u32(swg, 0xA4)
    out = []
    for i in range(n):
        o = u32(swg, tp + 4 * i); out.append(swg[o:swg.index(b'\0', o)].decode('latin1'))
    return out

def swg_only(raw):
    """Decompress just enough of a DAT to get its SWG (first FPS4 subfile)."""
    d = decompress(raw, 0x10000)
    o, p, s = split_fps4(d)[0]
    if o + s > len(d): d = decompress(raw, o + s)
    return d[o:o + s]

def frame_table(swg, fp, nf):
    return [struct.unpack_from('>II', swg, fp + 8 * i) for i in range(nf)]

def labels(swg, lp, nl):
    return [struct.unpack_from('>II', swg, lp + 8 * i) for i in range(nl)]
