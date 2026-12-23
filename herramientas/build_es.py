"""Port completo del espanol latino (ESN) de la DE a la version japonesa original de PS3.
  python -B tools/build_es.py texto|batalla|skits|...    -> output/es/PS3_GAME/USRDIR
Base: copia de seguridad japonesa. Lo que la DE no tiene en espanol: texto del parche ingles."""
import sys, os, struct, json, re, collections, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenario as S, stringdic as D, fps4, tex, es_enc as E, escenas as X, codigos as C, batalla as T, arbol as A, tlzc_enc, anchos as AN, instalacion, cortes, pegadas
from build_prueba import compress, G, P, DE, FMT
J = G + 'Backup version japonesa original/PS3_GAME/USRDIR/'
OUT = 'output/es/PS3_GAME/USRDIR/'
rd = lambda p: open(p, 'rb').read()
def dic(p):
    r = rd(p + 'string.svo'); n, o, s = next(x for x in fps4.fps4(p + 'string.svo') if x[0] == 'STRING_DIC.SO'); return r, o, s, r[o:o+s]
def conocidos():
    c = set()
    for p in (J, P): c |= set(re.findall(r'\x06\([A-Za-z0-9_]*\)', dic(p)[3].decode('cp932', 'replace')))
    for v in X.cargar()['ps3'].values():
        for x in v or []: c |= set(C.BOT.findall(x[5]))
    return c
LETRA_COMBATE = range(180047, 180058)      # resultados y contador de golpes: se dibujan con 0x28CCF8, que solo conoce 74 caracteres ASCII
HUECO_COMBATE = {'Á': '&', 'Ó': 'Q', 'ñ': 'z'}      # caracteres que esos textos no usan y miden igual; build_img.letra_combate dibuja ahi la letra espanola
def utf8(b):
    try: b.decode('utf8'); return True
    except UnicodeError: return False
def diccionario(K):
    svo, o, sz, dj = dic(J); lj, lp = D.load(dj), D.load(dic(P)[3])
    de = D.load(rd(DE + 'language/string_dic_ESN.so')); es = {g: b for g, a, b, *_ in de if b and utf8(b)}      # lo que no es utf8 es japones sin traducir
    igual = collections.defaultdict(set)       # la DE cambio el numero de algunos textos: vale si el ingles es el mismo y solo tiene una traduccion
    for g, a, b, *_ in de:
        if a and b: igual[a.decode('utf8', 'replace').strip().lower()].add(b.decode('utf8', 'replace').strip())
    for g, b, *_ in lp:
        q = igual.get(b.decode('cp932', 'replace').strip().lower(), ()) if b and g is not None and g not in es else ()
        if len(q) == 1:
            t = next(iter(q))
            if t.lower() != b.decode('cp932', 'replace').strip().lower() and (not t.isupper() or b.isupper()): es[g] = (t + '\n' * b.endswith(b'\n')).encode('utf8')
    for g in LETRA_COMBATE: s = es[g].decode('utf8'); assert not set(HUECO_COMBATE.values()) & set(s); es[g] = s.translate(str.maketrans(HUECO_COMBATE)).encode('ascii')
    ts, = struct.unpack_from('>I', dj, 0xC); d = bytearray(dj[:ts]); txt = bytearray(0x20); vis = {b'': 0}; c = collections.Counter(); resto = []
    for a, b in zip(lj, lp):
        assert a[0] == b[0]
        if a[1] is None: continue
        s = None
        if a[1] and a[0] in es:
            try: s = E.encode(cortes.dic(a[0], C.ajustar(es[a[0]].decode('utf8'), b[1].decode('cp932', 'replace'), K), (a[1].decode('cp932', 'replace'), b[1].decode('cp932', 'replace'))))
            except UnicodeError: c['no utf8'] += 1
            if s is not None and FMT.findall(s) != FMT.findall(a[1]):
                s2 = re.sub(rb'(\d) ?%o', rb'\1% o', s)
                if FMT.findall(s2.replace(b'% o', b'')) == FMT.findall(a[1]): s = s.replace(b' %o', b'% o')
                else: s = None; c['formato'] += 1
        if a[0] in instalacion.SISTEMA: s = instalacion.texto(C.ajustar(es[a[0]].decode('utf8'), b[1].decode('cp932', 'replace'), K)).encode('ascii'); assert FMT.findall(s) == FMT.findall(a[1])
        if s is not None: c['espanol'] += 1
        else:
            s = b[1] if a[1] else a[1]
            if a[1]: resto.append((a[0], s.decode('cp932', 'replace')))
        if s not in vis: vis[s] = len(txt); txt += s + b'\0'
        for q in a[3:5]:
            if q: struct.pack_into('>I', d, q, vis[s])
    m = len(dj) - ts; assert len(txt) <= m
    struct.pack_into('>I', d, 0x18, m); open(OUT + 'string.svo', 'wb').write(svo[:o] + bytes(d) + bytes(txt.ljust(m, b'\0')) + svo[o+sz:])
    json.dump(resto, open('trabajo/dic_sin_es.json', 'w', encoding='utf8'), ensure_ascii=False); print('diccionario', dict(c), 'sin espanol', len(resto), 'texto', len(txt), '/', m, flush=True)
def _esc(a):
    i, raw, L = a; t = bytearray(S.decompress(raw)); rec = S.dialogs(bytes(t), False)
    assert len(rec) == len(L), i
    ts, = struct.unpack_from('>I', t, 0xC); assert ts + struct.unpack_from('>I', t, 0x18)[0] == len(t), i
    vis = {}; u0 = len(t)
    def ptr(s):
        if s not in vis: vis[s] = len(t) - ts; t.extend(s + b'\0')
        return vis[s]
    for x, (n, s) in zip(rec, L): p, q = ptr(n), ptr(s); struct.pack_into('>4I', t, ts + x[1] + 8, p, q, p, q)
    t.extend(b'\0' * (-len(t) % 4)); struct.pack_into('>I', t, 0x18, len(t) - ts)
    return i, compress(bytes(t)), len(t), len(t) - u0
def escenas(K):
    o = X.todo(); ps3 = X.cargar()['ps3']; c = collections.Counter(); resto = []; job = []
    D3 = T.dicc(DE); col = {X.norm(t): D3[1][966277 + 2*k] for k, t in enumerate(coliseo())}
    nom = collections.defaultdict(collections.Counter)
    for i, v in o.items():
        for k, z in enumerate(v):
            if z[2] == 'es': nom[ps3[i][k][4]][z[0]] += 1
    sc = bytearray(rd(J + 'scenario.dat')); ent = S.entries(sc)
    for i, v in o.items():
        L = []
        for k, (n, s, w) in enumerate(v):
            p = ps3[i][k]
            if w == 'en' and X.norm(p[5]) in col: s = col[X.norm(p[5])]; w = 'es*'
            if w != 'es': n = nom[p[4]].most_common(1)[0][0] if p[4] in nom else p[4]
            c[w] += 1
            if w == 'en': resto.append((i, k, s)); b = s.encode('cp932')
            else: b = E.encode(cortes.cortar(C.ajustar(s, p[5], K), *cortes.HISTORIA))
            L.append((E.encode(n), b))
        job.append((int(i), bytes(ent[int(i)]), L))
    fo, = struct.unpack_from('>I', sc, 0x14); R = {}; mx = 0
    with Pool(6) as pool:
        for i, r, u, g in pool.imap_unordered(_esc, job, chunksize=4): R[i] = (r, u); mx = max(mx, g)
    import pickle, rotulos; x0, nf = rotulos.aplicar(S.decompress(bytes(ent[0])), pickle.load(open('trabajo/rotulos.pkl', 'rb'))[0]); assert 0 not in R; R[0] = (compress(x0), len(x0)); assert S.decompress(R[0][0]) == x0; print('rotulos', nf)
    out = bytearray(sc[:fo])                       # se reescribe seguido, en el orden original
    for i in sorted((i for i in range(len(ent)) if ent[i]), key=lambda i: struct.unpack_from('>I', sc, 0x20 + i*32)[0]):
        r, u = R.get(i) or (bytes(ent[i]), struct.unpack_from('>I', sc, 0x28 + i*32)[0])
        struct.pack_into('>3I', out, 0x20 + i*32, len(out) - fo, len(r), u); out += r; out += b'\0' * (-len(out) % 16)
    struct.pack_into('>I', out, 8, len(out)); open(OUT + 'scenario.dat', 'wb').write(out)
    json.dump(resto, open('trabajo/esc_sin_es.json', 'w', encoding='utf8'), ensure_ascii=False); print('escenas', dict(c), 'guiones', len(R), 'crecimiento max', mx, 'tamano', len(sc), '->', len(out), flush=True)
LB = (154,156,157,159,160,161,165,166,167,170,172,173,176,177,178,179,180,182,183,184,185,190,191,192,193,196)
def _b3(p): pk = tex.svo_read(p + 'btl.svo', 'BTL_PACK.DAT'); return pk, {i: x for i, n, x in A.subs({i: x for i, n, x in A.subs(pk)}[3])}
def _ing(j, e):
    bb = {x[0]: x for x in T.registros(e)[0]}; return [(x[0], bb[x[0]][2][0] if x[0] in bb else x[2][2], bb[x[0]][2][1] if x[0] in bb else x[2][3]) for x in T.registros(j)[0]]
def coliseo(): return [t.decode('cp932') for z, n, t in _ing(A.dec(_b3(J)[1][165]), A.dec(_b3(P)[1][165]))]
def btl_texto(K):
    """devuelve {indice: SCFOMBIN comprimido} para 0003"""
    D3 = T.dicc(DE); j, e = _b3(J)[1], _b3(P)[1]; R = {}; n = f = 0
    for k in LB:
        d = A.dec(j[k]); L = _ing(d, A.dec(e[k])); ids = T.emparejar([x[2] for x in L], D3)[0]; N = {}
        if k == 165: ids = [966277 + 2*q for q in range(len(L))]
        for (z, nm, tx), i in zip(L, ids):
            nm = nm.decode('cp932'); assert i, (k, tx); s = C.ajustar(D3[1][i], tx.decode('cp932'), K); n += 1
            N[z] = (E.encode(nm if nm.startswith('\x04') or i - 1 not in D3_nom else D3_nom[i - 1]), E.encode(s))
        x = T.reinsertar(d, N); f += len(x) > len(d); R[k] = tlzc_enc.compress(x) if j[k][:4] == b'TLZC' else x; assert A.dec(R[k]) == x
        bb = struct.unpack_from('>I', x, 0x24)[0] - 0x400
        for z, (q, t) in N.items():
            v = struct.unpack_from('>4I', x, z + 8); assert [x[y + bb:x.index(b'\0', y + bb)] for y in v] == [q, t, q, t], (k, hex(z))
    print('batalla', n, 'textos; archivos que crecen', f, flush=True); return R
def dat(raw):
    """(datos descomprimidos, funcion que vuelve a comprimir)"""
    if raw[:4] != b'TLZC': return raw, lambda x: x
    d = A.dec(raw); return d, lambda x: tlzc_enc.recompress(raw, d, x)
def _skit(a):
    n, e, L, K = a; raw = tex.svo_read(J + 'chat.svo', n, {n: e}); d, cmp = dat(raw); s = A.subs(d)
    k, t = next((i, x) for i, _, x in s if x[:7] == b'TO8CHTX'); num, = struct.unpack_from('>I', t, 0xC); assert num == len(L), n
    ts = 0x20 + 16 * num; o = bytearray(t[:ts]); txt = bytearray(b'\0'); vis = {b'': 0}; rep = 0
    def ptr(q):
        if q not in vis: vis[q] = len(txt); txt.extend(q + b'\0')
        return vis[q]
    for i, (q, w) in enumerate(L):
        x, = struct.unpack_from('>I', t, 0x20 + 16*i); nom = t[ts + x:t.index(b'\0', ts + x)]     # el hablante se deja como esta
        r = AN.repartir(q, 740); rep += r != q
        p = ptr(E.encode(C.ajustar(r, w, K))); struct.pack_into('>3I', o, 0x20 + 16*i, ptr(nom), p, p)
    o += txt; struct.pack_into('>I', o, 8, len(o)); y = cmp(A.rebuild(d, {k: bytes(o)})); d2 = A.dec(y)
    import chtx; v = [x for i, _, x in A.subs(d2)]; assert chtx.load(v[k], 0)[0][1][0] and [x for i, _, x in A.subs(d2) if i != k] == [x for i, _, x in s if i != k], n
    open(OUT_SK + n, 'wb').write(y); return n, len(o) - len(t), rep
OUT_SK = 'trabajo/skits/'
def skits(K):
    import build_chat; os.makedirs(OUT_SK, exist_ok=True); ix = tex.svo_index(J + 'chat.svo'); R = json.load(open('trabajo/chat.json', encoding='utf8'))
    job = [(n, ix[n], [(pegadas.separar(y[1]), x[1]) for x, y in zip(a, b)], K) for n, a, b in R]
    with Pool(6) as p: r = p.map(_skit, job, chunksize=4)
    print('skits', len(r), 'crecimiento max', max(x[1] for x in r), 'repartidas', sum(x[2] for x in r), flush=True)
    build_chat.build_chat(J + 'chat.svo', OUT_SK, OUT + 'chat.svo')
D3_nom = {}
def main(que):
    global D3_nom
    os.makedirs(OUT, exist_ok=True); K = conocidos(); t = time.time()
    if 'dic' in que: diccionario(K)
    if 'esc' in que: escenas(K)
    if 'skits' in que: skits(K)
    if 'btl' in que:
        D3_nom = {x[0]: x[2].decode() for x in D.load(rd(DE + 'language/string_dic_ESN.so')) if x[0] and x[2] and 966000 <= x[0] < 967000}
        import pickle; pickle.dump(btl_texto(K), open('trabajo/btl_es.pkl', 'wb'))
    print(round(time.time() - t), 's')
if __name__ == '__main__': main(sys.argv[1:])
