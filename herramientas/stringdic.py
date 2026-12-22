"""STRING_DIC.SO (TSS): textos de menus, objetos, artes, NPC...

PS3: big-endian, Shift-JIS, dentro de string.svo.  DE: little-endian, UTF-8, language/string_dic_XXX.so.
Instrucciones separadas por 0xFFFFFFFF; cada entrada lleva 0x02820000 <ptr> (1.o = japones, 2.o = ingles/idioma)
y su id de juego dos palabras antes de 0x0E000007 (segun HyoutaTools TSSFile.cs).
"""
import struct
import numpy as np

def load(d):
    """[(id o None, texto1 o None, texto2 o None, pos_ptr1, pos_ptr2)] ; textos en bytes; pos = offset en el archivo."""
    assert d[:4] == b'TSS\0'
    le = struct.unpack_from('<I', d, 4)[0] == 0x20
    e = '<' if le else '>'
    ts, = struct.unpack_from(e + 'I', d, 0xC)
    w = np.frombuffer(d, e + 'u4', (ts - 0x20) // 4, 0x20)
    ends = np.flatnonzero(w == 0xFFFFFFFF).tolist() + [len(w)]
    out = []; a = 0
    W = w.tolist()
    def s(k):
        o = ts + W[k]; return d[o:d.index(b'\0', o)]
    for b in ends:
        gid = p1 = p2 = None
        for k in range(a, b):
            v = W[k]
            if v == 0x0E000007 and gid is None and k - 2 >= a: gid = W[k - 2]
            elif v == 0x02820000 and k + 1 < b:
                if p1 is None: p1 = k + 1
                elif p2 is None: p2 = k + 1
        out.append((gid, s(p1) if p1 else None, s(p2) if p2 else None,
                    0x20 + 4 * p1 if p1 else None, 0x20 + 4 * p2 if p2 else None))
        a = b + 1
    return out
