"""scenario.dat (TO8SCEL) de Tales of Vesperia: lectura de los scripts TSS y de sus dialogos.

Sirve para PS3 (TSS big-endian, punteros de 32 bits, Shift-JIS) y para la Definitive Edition
(TSS little-endian, punteros de 64 bits, UTF-8). La tabla de TO8SCEL es big-endian en ambas.
Formatos segun HyoutaTools (ScenarioDat.cs, ScenarioFile.cs, Decompression.cs).
"""
import struct

def _init_dict():
    d = bytearray()
    for i in range(256): d += bytes((i, 0)) * 4
    for i in range(256): d += bytes((i, 255, i, 255, i, 255, i))
    return bytes(d).ljust(0x1000, b'\0')
_DICT = _init_dict()

def decompress(raw):
    """compto tipo 0 (sin comprimir) y tipo 1 (LZSS con diccionario inicial)."""
    t = raw[0]; cs, us = struct.unpack_from('<II', raw, 1)
    if t == 0: return raw[9:9 + us]
    if t != 1: raise ValueError(f'compto tipo {t}')
    # La ventana circular de 0x1000 empieza en 0xFEE: equivale a anteponer el diccionario
    # al buffer de salida y usar distancias hacia atras.
    base = _DICT[0xFEE:] + _DICT[:0xFEE]
    out = bytearray(base); end = 0x1000 + us; p = 9; stop = 9 + cs
    while len(out) < end and p < stop:
        flags = raw[p]; p += 1
        for _ in range(8):
            if len(out) >= end or p >= stop: break
            if flags & 1: out.append(raw[p]); p += 1
            else:
                a, b = raw[p], raw[p + 1]; p += 2
                off = a | (b & 0xF0) << 4; n = (b & 15) + 3
                cur = (0xFEE + len(out) - 0x1000) & 0xFFF
                dist = (cur - off) & 0xFFF or 0x1000
                s = len(out) - dist
                if dist >= n: out += out[s:s + n]
                else:
                    for i in range(n): out.append(out[s + i])
            flags >>= 1
    if len(out) < end: raise ValueError('datos truncados')
    return bytes(out[0x1000:end])

def entries(d):
    assert d[:8] == b'TO8SCEL\0'
    n, fo = struct.unpack_from('>II', d, 0x10)
    out = []
    for i in range(n):
        o, cs, us = struct.unpack_from('>3I', d, 0x20 + i * 0x20)
        out.append(d[fo + o:fo + o + cs] if cs else None)
    return out

def cstr(b, o): return b[o:b.index(b'\0', o)]

def dialogs(tss, pc):
    """[(pos_instruccion, ptr_registro, v1, v2, [4 punteros], [nombre_jp, texto_jp, nombre_en, texto_en])] en bytes."""
    assert tss[:4] == b'TSS\0', tss[:4]
    e, w, ps = ('<', 'Q', 8) if pc else ('>', 'I', 4)
    ts, = struct.unpack_from(e + 'I', tss, 0xC)
    want = struct.pack(e + 'I', 0x040C0000 + 8 + 4 * ps)
    out = []; p = tss.find(want, 0x20, ts)
    while p != -1:
        if p % 4 == 0:
            r, = struct.unpack_from(e + 'I', tss, p + 4)
            v1, v2 = struct.unpack_from(e + 'II', tss, ts + r)
            pt = struct.unpack_from(e + '4' + w, tss, ts + r + 8)
            if all(ts + q < len(tss) for q in pt):      # si no, es una coincidencia falsa en los datos
                out.append((p, r, v1, v2, pt, [cstr(tss, ts + q) for q in pt]))
        p = tss.find(want, p + 1, ts)
    return out
