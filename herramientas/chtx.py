"""Subtitulos de skits TO8CHTX.  PS3: BE, 32 bits, [nombre, jp, en, u32].  DE: LE, 64 bits, [nombre, 11 idiomas, u32]."""
import struct
DE_LANGS = ['JPN', 'ENG', 'BRA', 'FRA', 'ITA', 'DEU', 'ESP', 'ESN', 'RUS', 'KOR', 'ZHT']   # comprobado leyendo VC001J

def fps4_subs(d):
    n, hs, st, es = struct.unpack_from('>IIIH', d, 4); mult = 0x80 if d[0x16] == 0xFF else 1; o = []
    for i in range(n):
        a, b, c = struct.unpack_from('>III', d, hs + i * es)
        if c: o.append(d[a * mult:a * mult + c])
    return o

def load(b, pc):
    """[(nombre, [textos], u32)] en bytes"""
    e = '<' if pc else '>'
    fs, n, unk, ts = struct.unpack_from(e + '4I', b, 8)
    nl, w, sz = (11, 'Q', 100) if pc else (2, 'I', 16)
    assert n == 0 or ts == 0x20 + n * sz, (n, ts)
    s = lambda o: b[ts + o:b.index(b'\0', ts + o)]
    out = []
    for i in range(n):
        v = struct.unpack_from(e + f'{nl + 1}{w}I', b, 0x20 + i * sz)
        out.append((s(v[0]), [s(x) for x in v[1:1 + nl]], v[-1]))
    return out
