"""Texturas TXM/TXV de Vesperia (PS3 y Definitive Edition).

TXM (big-endian en ambas): cabecera 0x18 (.., n_normales @0xC, n_cubemaps, n_volumenes) y entradas
  normal  0x1C: ancho, alto, mips, formato, nombre(rel), pos_txv, ?
  volumen 0x20: ancho, alto, profundidad, mips, formato, nombre(rel), pos_txv, ?
TXV PS3 = pixeles crudos en pos_txv.   TXV DE = por cada textura, u32 BE tamano + archivo DDS.
"""
import os, struct

def svo_index(path):
    with open(path, 'rb') as f:
        h = f.read(0x1C); n, hs, st, es = struct.unpack_from('>IIIH', h, 4)
        mult = 0x80 if h[0x16] == 0xFF else 1
        f.seek(hs); t = f.read(n * es)
    out = {}
    for i in range(n):
        o, p, s = struct.unpack_from('>III', t, i * es)
        nm = t[i * es + 12:i * es + 44].split(b'\0')[0].decode('latin1')
        if nm: out[nm] = (o * mult, p, s)
    return out

def svo_read(path, name, idx=None):
    o, p, s = (idx or svo_index(path))[name]
    with open(path, 'rb') as f: f.seek(o); return f.read(s)

FMT = {0x8602AAE4: 'DXT1', 0xA602AAE4: 'DXT1', 0x8804AAE4: 'DXT5', 0xA804AAE4: 'DXT5', 0x8504AAE4: 'ARGBm', 0xA504AAE4: 'ARGB',
       0x8101AAE4: 'L8', 0x8302AAE4: 'BPP16'}

def txm(d):
    nr, nc, nv = struct.unpack_from('>III', d, 0xC); p = 0x18; out = []
    def name(o): return d[o:d.index(b'\0', o)].decode('latin1')
    for i in range(nr):
        w, h, m, f, no, loc, u = struct.unpack_from('>7I', d, p)
        out.append(dict(name=name(p + 16 + no), w=w, h=h, d=1, mips=m, fmt=f, loc=loc)); p += 0x1C
    p += nc * 0x1C
    for i in range(nv):
        w, h, dd, m, f, no, loc, u = struct.unpack_from('>8I', d, p)
        out.append(dict(name=name(p + 20 + no), w=w, h=h, d=dd, mips=m, fmt=f, loc=loc)); p += 0x20
    return out

def de_dds(txv, n):
    """DDS de cada textura de un TXV de la DE."""
    p = 0; out = []
    for i in range(n):
        s, = struct.unpack_from('>I', txv, p); out.append(txv[p + 4:p + 4 + s]); p += 4 + s
    return out

# ---- decodificacion a PIL ----
def _dds_header(w, h, fourcc):
    hd = struct.pack('<4s7I44x', b'DDS ', 124, 0x1007, h, w, 0, 0, 0)
    hd += struct.pack('<2I4s5I', 32, 4, fourcc, 0, 0, 0, 0, 0) + struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    return hd

def dxt_image(data, w, h, kind):
    import io
    from PIL import Image
    return Image.open(io.BytesIO(_dds_header(w, h, kind.encode()) + data)).convert('RGBA')

def ps3_volume_slices(t, txv):
    """Volumen DXT5 de PS3 en orden VTC: por cada bloque 4x4, los 4 cortes seguidos."""
    w, h, d = t['w'], t['h'], t['d']; bs = 16 if FMT[t['fmt']] == 'DXT5' else 8
    import numpy as np
    a = np.frombuffer(txv, np.uint8, w // 4 * (h // 4) * d * bs, t['loc'])
    a = a.reshape(d // 4, h // 4 * (w // 4), 4, bs).transpose(0, 2, 1, 3).reshape(d, -1)
    return [dxt_image(a[i].tobytes(), w, h, FMT[t['fmt']]) for i in range(d)]

def morton_image(data, w, h):
    """ARGB8 intercalado (swizzle) de PS3, ancho y alto potencia de 2."""
    import numpy as np
    from PIL import Image
    x = np.arange(w, dtype=np.int64); y = np.arange(h, dtype=np.int64)
    k = min(w, h).bit_length() - 1
    def spread(v, s):
        r = np.zeros_like(v)
        for b in range(k): r |= ((v >> b) & 1) << (2 * b + s)
        return r | ((v >> k) << (2 * k))
    idx = spread(y, 1)[:, None] + spread(x, 0)[None, :]
    a = np.frombuffer(data, np.uint8, w * h * 4).reshape(-1, 4)[idx]
    return Image.fromarray(a[..., [1, 2, 3, 0]], 'RGBA')

def ps3_image(t, txv):
    k = FMT.get(t['fmt'])
    if k in ('DXT1', 'DXT5'): return dxt_image(txv[t['loc']:t['loc'] + t['w'] * t['h'] // (2 if k == 'DXT1' else 1)], t['w'], t['h'], k)
    if k == 'ARGBm': return morton_image(txv[t['loc']:], t['w'], t['h'])
    if k == 'ARGB':
        from PIL import Image
        import numpy as np
        return Image.fromarray(np.frombuffer(txv, np.uint8, t['w'] * t['h'] * 4, t['loc']).reshape(t['h'], t['w'], 4)[..., [1, 2, 3, 0]], 'RGBA')
    raise ValueError(k)
