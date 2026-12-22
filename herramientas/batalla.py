"""Dialogos de historia dentro de las batallas: BTL_PACK.DAT/0003 (SCFOMBIN). Solo los registros que ya existen en PS3."""
import struct, re, difflib
import arbol as A, stringdic as D, es_enc as E, tex
import escenas as X
def registros(d):
    """[(pos, [nombre_jp, texto_jp, nombre_en, texto_en])]"""
    ts, b = struct.unpack_from('>II', d, 0x20); b -= 0x400; fin = struct.unpack_from('>I', d, 0xC)[0]; o = []; z = 0x80
    ok = lambda p: p and ts <= p + b < min(fin, len(d)) and (d[p + b - 1] == 0 or d[p + b] == 0 or p + b == ts)
    s = lambda p: d[p + b:d.index(b'\0', p + b)]
    while z + 24 <= ts:
        v = struct.unpack_from('>6I', d, z)
        if v[0] in (0, 1, 2, 3, 4, 1000) and v[1] < 0x4000 and all(ok(p) for p in v[2:]) and s(v[3]) and (max(s(v[3])) > 0x80 or b' ' in s(v[3]) or b'\t(' in s(v[3])): o.append((z, v[2:], [s(p) for p in v[2:]])); z += 24
        else: z += 4
    return o, b
def dicc(p):
    en = {x[0]: x[2] for x in D.load(open(p + 'language/string_dic_ENG.so', 'rb').read()) if x[0] and x[2]}
    es = {x[0]: x[2] for x in D.load(open(p + 'language/string_dic_ESN.so', 'rb').read()) if x[0] and x[2]}
    ids = [i for i in sorted(en) if 966000 <= i <= 966999 and i in es]
    voz = {}
    for i in ids:
        for t in X.VOZ.findall(en[i].decode())[:1]: voz.setdefault(t, i)
    return {i: en[i].decode() for i in ids}, {i: es[i].decode() for i in ids}, voz
def traducir(ingles, tx, D3):
    """texto espanol del registro, o None"""
    en, es, voz = D3; t = ingles.decode('cp932'); v = X.VOZ.findall(t)
    if v: return (voz[v[0]], es[voz[v[0]]], 1.0) if v[0] in voz else None
    n = X.norm(t); m = max(en, key=lambda i: difflib.SequenceMatcher(None, n, X.norm(en[i]), autojunk=False).ratio() if not X.VOZ.findall(en[i]) else 0)
    r = difflib.SequenceMatcher(None, n, X.norm(en[m]), autojunk=False).ratio()
    return (m, es[m], r) if r > .6 else None
def emparejar(textos, D3):
    """textos ingleses del archivo, en orden -> [id de la DE]. Van seguidos (id = base + 2k); la voz manda si discrepa."""
    import collections
    t = [traducir(x, 0, D3) if x else None for x in textos]; en = D3[0]
    c = collections.Counter(q[0] - 2*k for k, q in enumerate(t) if q and q[2] > .85); base = c.most_common(1)[0][0] if c else None
    if base is None: q = [(x[0] - 2*k) for k, x in enumerate(t) if x]; base = q[0] if q else None
    r = []
    for k, x in enumerate(textos):
        v = X.VOZ.findall(x.decode('cp932')) if x else []; i = base + 2*k if base else None
        w = X.VOZ.findall(en.get(i, '')) if i else []
        r.append(D3[2].get(v[0]) if v and v[0] != (w[0] if w else None) else i if i in en else None)
    return r, c.most_common(3)
def reinsertar(d, nuevos):
    """nuevos {pos_registro: (nombre, texto)} en bytes. Reutiliza el sitio de los textos viejos; si no cabe, crece como el parche ingles."""
    R, b = registros(d); d = bytearray(d); libre = set()
    for z, p, s in R:
        for q, t in zip(p, s): libre |= set(range(q + b, q + b + len(t) + 1))
    seg = []
    for k in sorted(libre):
        d[k] = 0
        if seg and seg[-1][1] == k: seg[-1][1] = k + 1
        else: seg.append([k, k + 1])
    cero = next(s[0] for s in seg); seg[0][0] += 1; vis = {b'': cero}; crece = 0
    todos = sorted({t for v in nuevos.values() for t in v if t}, key=len, reverse=True)
    for t in todos:
        n = len(t) + 1; h = [s for s in seg if s[1] - s[0] >= n]
        if h: s = min(h, key=lambda s: s[1] - s[0]); o = s[0]; s[0] += n; d[o:o+n] = t + b'\0'
        else: d += b'\0'; o = len(d); d += t + b'\0'; crece = 1
        vis[t] = o
    if crece: d += b'\0' * (-len(d) % 16); struct.pack_into('>I', d, 0xC, len(d))
    for z, p, s in R: n, t = nuevos[z]; struct.pack_into('>4I', d, z + 8, *[vis[n] - b, vis[t] - b] * 2)
    return bytes(d)
