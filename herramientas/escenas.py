"""Empareja cada linea de dialogo de PS3 con la de la DE (por voz, hablante y texto ingles) y devuelve el espanol."""
import json, re, difflib, os
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trabajo')
def cargar(): return {k: json.load(open(f'{T}/sc_{k}.json', encoding='utf8')) for k in ('ps3', 'ENG', 'ESN')}
VOZ = re.compile(r'\t\(([^)]*)\)')
NOM = {'YUR':'Yuri','EST':'Estelle','KAR':'Karol','RIT':'Rita','RAV':'Raven','JUD':'Judith','RAP':'Repede','FRE':'Flynn','PAT':'Patty'}
def norm(s):
    s = VOZ.sub('', s); s = re.sub(r'\x04\((\w+)\)', lambda m: NOM.get(m[1], m[1]), s)
    return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()
def sim(a, b):
    va, vb = VOZ.findall(a[5]), VOZ.findall(b[5])
    if va and vb: return 1.0 if va[0] == vb[0] else 0.0
    if va or vb: return 0.0
    x, y = norm(a[5]), norm(b[5])
    if x == y: return 1.0
    r = difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()
    return r if r > .5 else .3 if a[0] == b[0] == 0 and a[1] == b[1] else 0.0
def emparejar(p, g):
    """indice DE para cada linea PS3 (o None): alineacion global que respeta el orden"""
    n, m = len(p), len(g)
    if n == m and all(a[:2] == b[:2] for a, b in zip(p, g)): return list(range(n))
    S = [[sim(a, b) for b in g] for a in p]
    M = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1): M[i][j] = max(M[i+1][j], M[i][j+1], M[i+1][j+1] + S[i][j] if S[i][j] else 0)
    r = [None] * n; i = j = 0
    while i < n and j < m:
        if S[i][j] and M[i][j] == M[i+1][j+1] + S[i][j]: r[i] = j; i += 1; j += 1
        elif M[i][j] == M[i+1][j]: i += 1
        else: j += 1
    libres = [k for k in range(n) if r[k] is None]     # segunda vuelta: iguales aunque cambien de sitio
    for k in libres:
        c = [q for q in range(m) if S[k][q] >= .97]
        if c: r[k] = min(c, key=lambda q: abs(q - k))
    usados = {x for x in r if x is not None}; k = 0           # huecos del mismo tamano entre dos lineas emparejadas
    while k < n:
        if r[k] is not None: k += 1; continue
        f = k
        while f < n and r[f] is None: f += 1
        a = r[k-1] + 1 if k else 0; b = r[f] if f < n else m
        if b - a == f - k and all(p[k+z][:2] == g[a+z][:2] and a + z not in usados for z in range(f - k)):
            for z in range(f - k): r[k+z] = a + z
        k = f
    return r
def todo():
    """{script: [(nombre, texto, origen)]} para PS3; origen: es / es* (misma frase en otro sitio) / en"""
    d = cargar(); par = {}; mem = {}
    clave = lambda x: (VOZ.findall(x[5])[:1] or [''])[0] + '|' + x[5]
    import collections
    for i, p in d['ps3'].items():
        if not p: continue
        par[i] = emparejar(p, d['ENG'].get(i) or [])
        for k, x in enumerate(par[i]):
            if x is not None and d['ESN'][i][x][5]: mem.setdefault(clave(p[k]), collections.Counter())[(d['ESN'][i][x][4], d['ESN'][i][x][5])] += 1
    o = {}
    for i, r in par.items():
        o[i] = []
        for k, x in enumerate(r):
            p = d['ps3'][i][k]; e = d['ESN'][i][x] if x is not None else None
            if e and (e[5] or not p[5]): o[i].append((e[4], e[5], 'es'))
            elif p[5] and clave(p) in mem: q = mem[clave(p)].most_common(1)[0][0]; o[i].append((q[0], q[1], 'es*'))
            else: o[i].append((p[4], p[5], 'en' if p[5] else 'es'))
    return o
if __name__ == '__main__':
    d = cargar(); tot = fal = 0; global_ = {}
    for i, v in d['ENG'].items():
        for a, b in zip(v or [], d['ESN'][i] or []): global_.setdefault((VOZ.findall(a[5])[:1] or [''])[0] + norm(a[5]), b[5])
    for i, p in d['ps3'].items():
        if not p: continue
        g = d['ENG'].get(i) or []; r = emparejar(p, g); tot += len(p); f = [k for k, x in enumerate(r) if x is None or not d['ESN'][i][x][5]]
        if len(p) != len(g) or f: print(i, len(p), len(g), 'sin pareja', len(f))
        for k in f:
            fal += 1; q = global_.get((VOZ.findall(p[k][5])[:1] or [''])[0] + norm(p[k][5])); print('    ', k, p[k][:2], repr(p[k][5])[:110], '| otro sitio:' if q else '', repr(q)[:70] if q else '')
    print(tot, fal)
