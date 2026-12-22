"""Recorre y reconstruye contenedores anidados (FPS4 / TLZC) de Vesperia, en PS3 y en la DE."""
import struct, zlib
import tlzc, tlzc_enc
def dec(b): return tlzc.decompress(b) if b[:4] == b'TLZC' else b
def tabla(d):
    """[(indice, offset, pad, size, nombre)] de un FPS4"""
    n, hs, st, es, mk = struct.unpack_from('>IIIHH', d, 4); mult = 0x80 if d[0x16] == 0xFF else 1; o = []
    for i in range(n):
        a, b, c = struct.unpack_from('>III', d, hs + i * es)
        nm = d[hs + i*es + 12:hs + i*es + 44].split(b'\0')[0].decode('latin1') if es >= 0x2C and mk & 8 else ''
        o.append((i, a * mult, b, c, nm))
    return o
def subs(d): return [(i, nm, d[a:a + c]) for i, a, b, c, nm in tabla(d) if c and a + c <= len(d)]
def rebuild(d, rep):
    """FPS4 con los subarchivos de rep {indice: bytes} cambiados. Si no cambia el tamano, parchea en el sitio."""
    if not rep: return d
    T = [t for t in tabla(d)]; n, hs, st, es = struct.unpack_from('>IIIH', d, 4)
    assert d[0x16] != 0xFF
    if all(len(rep[t[0]]) <= t[2] for t in T if t[0] in rep):
        o = bytearray(d)
        for i, a, b, c, _ in T:
            if i in rep:
                o[a:a + b] = rep[i].ljust(b, b'\0'); struct.pack_into('>I', o, hs + i*es + 8, len(rep[i]))
        return bytes(o)
    first = min(t[1] for t in T if t[3]); o = bytearray(d[:first]); fin = max(t[1] + t[2] for t in T if t[3])
    for i, a, b, c, _ in sorted((t for t in T if t[3]), key=lambda t: t[1]):
        x = rep.get(i, d[a:a + c]); al = 0x80; pad = max(-(-len(x) // al) * al, b if i not in rep else 0)
        struct.pack_into('>III', o, hs + i*es, len(o), pad, len(x)); o += x.ljust(pad, b'\0')
    for i, a, b, c, _ in T:                      # entradas vacias (la ultima marca el final)
        if not c and a >= fin: struct.pack_into('>I', o, hs + i*es, len(o) + a - fin)
    return bytes(o + d[fin:])
def texturas(d, ruta=()):
    """Genera (ruta, txm, txv) por cada pareja TXM/TXV; ruta = indices por nivel. TXM se reconoce por su cabecera."""
    d = dec(d)
    if d[:4] != b'FPS4': return
    s = subs(d)
    for k, (i, nm, x) in enumerate(s):
        y = dec(x) if x[:4] == b'TLZC' else x
        if y[:4] == b'FPS4': yield from texturas(y, ruta + (i,))
        elif es_txm(y) and k + 1 < len(s): yield ruta + (i, s[k + 1][0]), y, s[k + 1][2]
def es_txm(y):
    if len(y) < 0x34 or y[:4] not in (b'\0\1\0\0', b'\0\2\0\0') and struct.unpack_from('>I', y, 0)[0] >> 16 > 4: return False
    a, b, c, x, z, w = struct.unpack_from('>6I', y, 0); return 0 < x + z + w < 500 and len(y) < 0x20000 and len(y) >= 0x18 + (x + z) * 0x1C + w * 0x20 and _nom(y)
def _nom(y):
    x = struct.unpack_from('>I', y, 0xC)[0]
    try: o = struct.unpack_from('>I', y, 0x18 + 16)[0] + 0x18 + 16 if x else struct.unpack_from('>I', y, 0x18 + 20)[0] + 0x18 + 20; return 0 < o < len(y) and 32 < y[o] < 127
    except struct.error: return False
