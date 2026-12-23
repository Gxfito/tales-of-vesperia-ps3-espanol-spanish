"""Imagenes en espanol latino (_NSP) sobre los archivos del parche ingles.
  python -B tools/build_img.py ui|effect|chara|btl      -> output/es/PS3_GAME/USRDIR"""
import sys, os, struct, pickle, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import tex, img, pinta as Q, arbol as A, rotulos, nieve, botones, fuente_es as FU, build_es as B
OUT = B.OUT
NO = {'U_MENUBTLFONT00', 'MG_BS_FONT', 'E_A101_TITLE_CREDIT', 'E_A101_TITLE_CREDIT_E', 'COOK02', 'COOK_NA02'}       # otra distribucion / sin traducir / creditos de la DE
def de_nombres(m, v): return {t['name'].upper(): (m, v, k) for k, t in enumerate(tex.txm(m))}
def nsp(D, n):
    x = D.get(n.upper() + '_NSP'); return img.de_img(*x) if x else None
_c = {}
def chara_de(f):
    if f not in _c:
        D = {}
        for r, m, v in A.texturas(tex.svo_read(B.DE + 'chara.svo', f)):
            try: D.update(de_nombres(m, v))
            except ValueError: pass
        _c[f] = D
    return _c[f]
def jp_img(f, n):
    if (f, n) not in _c:
        for r, m, v in A.texturas(tex.svo_read(B.J + 'effect.svo', f)):
            for t in tex.txm(m): _c[f, t['name'].upper()] = Q.leer(t, v, 0) if Q.F.get(t['fmt'], 'x')[0] in 'DA' else None
    return _c[f, n]
TUT = {'SKILL_01': ('SKILL_NA01', 'E_A031.DAT'), 'SKILL_02_1': ('SKILL_NA02_01', 'E_A032.DAT'), 'SKILL_02_2': ('SKILL_NA02_02', 'E_A032.DAT'), 'SKILL_02_3': ('SKILL_NA02_03', 'E_A032.DAT'),
       'SKILL_02_4': ('SKILL_NA02_04', 'E_A032.DAT'), 'SKILL_03': ('SKILL_NA03', 'E_A033.DAT'), 'COOK01': ('COOK01', 'E_A057.DAT'), 'COOK03': ('COOK03', 'E_A059.DAT'), 'COOK04': ('COOK04', 'E_A060.DAT'), 'COOK05': ('COOK05', 'E_A061.DAT')}
for a, b in (('SKILL_NA01', 'SKILL_01'), ('SKILL_NA02_01', 'SKILL_02_1'), ('SKILL_NA02_02', 'SKILL_02_2'), ('SKILL_NA02_03', 'SKILL_02_3'), ('SKILL_NA02_04', 'SKILL_02_4'), ('SKILL_NA03', 'SKILL_03'),
             ('COOK_NA01', 'COOK01'), ('COOK_NA03', 'COOK03'), ('COOK_NA04', 'COOK04'), ('COOK_NA05', 'COOK05')): TUT[a] = TUT[b]
def tutorial(n):
    k, f = TUT[n]; j = next(q for q in ('SKILL_01', 'SKILL_02_1', 'SKILL_02_2', 'SKILL_02_3', 'SKILL_02_4', 'SKILL_03', 'COOK01', 'COOK03', 'COOK04', 'COOK05') if TUT[q] == (k, f))
    return botones.cambiar(nsp(chara_de('EP_050_010.DAT' if k[0] == 'S' else 'EP_060_040.DAT'), k), jp_img(f, j), 'hab' if k[0] == 'S' else 'coc')
def titulo(es, ps):
    """menu del titulo: filas de la DE (centradas en 512) llevadas al centro que usa PS3 (~162), sin pasar del ancho original"""
    e = Q.reduce(es, 512, 512); o = np.array(ps.convert('RGBA')); a = np.asarray(e)[..., 3]; f = .82
    for y0, y1 in FILAS:
        c = np.flatnonzero((a[y0:y1] > 12).any(0)); x0, x1 = c[0], c[-1] + 1; w = round((x1 - x0) * f); h = round((y1 - y0) * f)
        s = Q.reduce(es.crop((2 * x0, 2 * y0, 2 * x1, 2 * y1)), w, h); o[y0:y1, :330] = o[y0, 511]; o[y0:y1, :330, 3] = 0; yy = y0 + (y1 - y0 - h + 1) // 2; o[yy:yy + h, 162 - w // 2:162 - w // 2 + w] = np.asarray(s)
    return Image.fromarray(o, 'RGBA')
FILAS = [(8, 48), (62, 102), (232, 270)]
def pulsa(es, ps):
    """PULSA (DE) + START (imagen del parche)"""
    e = np.asarray(Q.reduce(es, 512, 64)); p = np.asarray(ps.convert('RGBA')); o = np.zeros_like(p); o[..., :3] = p[0, 0, :3]
    a, b = e[:, 172:287], p[:, 262:372]; x = 264 - (115 + 110) // 2; o[:, x:x + 115] = a; o[:, x + 115:x + 225] = b; return Image.fromarray(o, 'RGBA')
def elegir(n, D, t, v):
    """imagen espanola para la textura n (o None)"""
    n = n.upper()
    if n in NO: return None
    if n in TUT: return tutorial(n)
    if n == 'U_MINIGAMEISHI01J': n = 'U_MINIGAMEISHI01E'
    if n == 'U_MINIGAMEISHI02J': n = 'U_MINIGAMEISHI02E'
    x = nsp(D, n)
    if x is None and n in COMUN: x = nsp(comun(), n)
    if x is None: return None
    if n == 'U_MINIGAMESNOW03': return nieve.adaptar(x)
    if n == 'E_A101_TITLE_P001': return titulo(x, Q.leer(t, v, 0))
    if n == 'E_A101_TITLE_PUSH': return pulsa(nsp(push_de(), n), Q.leer(t, v, 0))
    return x
COMUN = {'E_A018_LVUP_00': 'E_A018.DAT', 'E_A019_NEW_00': 'E_A019.DAT', 'E_A024_LEARNING_00': 'E_A024.DAT', 'E_A027_MISSION_00': 'E_A027.DAT', 'E_A062_TITLE_00': 'E_A062.DAT', 'U_MINIGAMEISHI02E': 'E_MG_STONERESULT02.DAT', 'E_W049_00_00': 'E_W049.DAT'}
def comun():
    if 'comun' not in _c:
        _c['comun'] = {}
        for f in COMUN.values():
            for r, m, v in A.texturas(tex.svo_read(B.DE + 'effect.svo', f)): _c['comun'].update(de_nombres(m, v))
    return _c['comun']
def push_de():
    if 'push' not in _c:
        _c['push'] = {}
        for r, m, v in A.texturas(tex.svo_read(B.DE + 'effect.svo', 'E_A101_TITLE.DAT')): _c['push'].update(de_nombres(m, v))
    return _c['push']
LETRA = {'Á': (64, 560, 0), 'Ó': (384, 640, 0), 'ñ': (0, 800, 1)}      # sitio en la hoja de la DE (el doble de grande) y puntos que se corre a la izquierda
SITIO = {'&': (352, 200), 'Q': (64, 40), 'z': (384, 120)}      # tabla del EBOOT en 0x73B6F8: 74 x (caracter, ancho, x, y), alto 36
def letra_combate(t, v, de):
    """dibuja las letras espanolas en los huecos de B.HUECO_COMBATE; solo cambia los bloques de esas casillas, en todos los mipmaps"""
    im = Q.leer(t, bytes(v), 0)
    for c, h in B.HUECO_COMBATE.items():
        x, y, dx = LETRA[c]; g = Q.reduce(de.crop((x, y, x + 64, y + 72)), 32, 36); o = Image.new('RGBA', (32, 40), (60, 60, 60, 0)); o.paste(g.crop((dx, 0, 32, 36)), (0, 0)); im.paste(o, SITIO[h])
    for p, w, h in Q.niveles(t):
        b = Q.nivel(Q.reduce(im, w, h), Q.F[t['fmt']]); k = 512 // w; n = -(-w // 4)
        for x, y in SITIO.values():
            for f in range(y // k // 4, -(-(y + 40) // k // 4)):
                for c in range(x // k // 4, -(-(x + 32) // k // 4)):
                    q = (f * n + c) * 16
                    if q < len(b) and c < n: v[p + q:p + q + 16] = b[q:q + 16]
def svo(src, rep, dst):
    """reescribe un .svo con archivos cambiados {nombre: bytes}; sin cambios sale identico"""
    with open(src, 'rb') as f, open(dst, 'wb') as out:
        cnt, hs, st, es = struct.unpack('>IIIH', f.read(0x1C)[4:18]); f.seek(0); pre = bytearray(f.read(st)); out.write(b'\0' * st); pos = st; k = 0
        for i in range(cnt - 1):
            e = hs + i * es; o, pad, sz = struct.unpack_from('>III', pre, e); nm = bytes(pre[e + 12:e + 44]).split(b'\0')[0].decode(); assert o == pos or k, (nm, o, pos)
            if nm in rep: x = rep[nm]; k += 1; q = max(-(-len(x) // 0x800) * 0x800, pad); out.write(x.ljust(q, b'\0')); n = len(x)
            else:
                f.seek(o); q = pad; n = sz; r = pad
                while r: b = f.read(min(r, 1 << 24)); assert b; out.write(b); r -= len(b)
            struct.pack_into('>III', pre, e, pos, q, n); pos += q
        assert k == len(rep); struct.pack_into('>I', pre, hs + (cnt - 1) * es, pos); f.seek(0, 2); assert not rep or True
        out.seek(0); out.write(pre)
    print(dst, cnt - 1, 'archivos,', k, 'cambiados,', pos, 'bytes', flush=True)
def nido(raw, rep):
    """rep {ruta: bytes} dentro de un contenedor anidado (TLZC/FPS4), recomprimiendo solo lo que cambia"""
    if () in rep: return rep[()] if raw[:4] != b'TLZC' else B.dat(raw)[1](rep[()])
    d, cmp = B.dat(raw); S = {i: x for i, _, x in A.subs(d)}; G = {}
    for r, x in rep.items(): G.setdefault(r[0], {})[r[1:]] = x
    return cmp(A.rebuild(d, {i: nido(S[i], q) for i, q in G.items()}))
def archivo(a):
    s, f, base = a; raw = tex.svo_read(base + s + '.svo', f) if isinstance(base, str) else base; D = {}
    for r, m, v in A.texturas(tex.svo_read(B.DE + s + '.svo', f)):
        try: D.update({k: x for k, x in de_nombres(m, v).items() if k.endswith('_NSP')})
        except ValueError: pass
    rep = {}; inf = []
    for r, m, v in A.texturas(raw):
        try: T = tex.txm(m)
        except ValueError: continue
        w = None
        for t in T:
            x = elegir(t['name'], D, t, v) if Q.F.get(t['fmt'], 'x')[0] in 'DA' else None
            if x is None: continue
            if Q.F[t['fmt']] == 'DXT1': x = x.convert('RGB').convert('RGBA')
            w = bytearray(v) if w is None else w; inf.append((t['name'], round(Q.poner(t, w, x), 2)))
        if w is not None: rep[r[:-2] + (r[-1],)] = bytes(w)
    return f, nido(raw, rep) if rep else None, inf, list(rep)
def grupo(s):
    import json; inv = json.load(open('trabajo/inv_ps3_%s.svo.json' % s)); de = json.load(open('trabajo/inv_de_%s.svo.json' % s))
    F = sorted({f for f, L in de.items() if any(t[1].upper().endswith('_NSP') for t in L)} | {f for f, L in inv.items() if any(len(t) > 2 and (str(t[1]).upper() in TUT or str(t[1]).upper() in COMUN) for t in L)}); R = {}
    with B.Pool(6) as p:
        for f, x, inf, r in p.imap_unordered(archivo, [(s, f, B.P) for f in F]):
            print(s, f, inf, flush=True)
            if x: R[f] = x
    svo(B.P + s + '.svo', R, OUT + s + '.svo')
def btl():
    pk = tex.svo_read(B.J + 'btl.svo', 'BTL_PACK.DAT'); f, x, inf, r = archivo(('btl', 'BTL_PACK.DAT', pk)); print(inf); txt = pickle.load(open('trabajo/btl_es.pkl', 'rb'))
    s3 = {i: y for i, _, y in A.subs(x)}[3]; x = A.rebuild(x, {3: A.rebuild(s3, txt)}); svo(B.J + 'btl.svo', {'BTL_PACK.DAT': x}, OUT + 'btl.svo')
def ui():
    ip, ij, id_ = [tex.svo_index(p + 'UI.svo') for p in (B.P, B.J, B.DE)]; _, IM = pickle.load(open('trabajo/rotulos.pkl', 'rb')); R = {}; hechos = 0
    for n in [k[:-4] for k in ip if k.endswith('.TXM')]:
        if n.startswith('FONTTEX') and n[7:] in ('00', '01', '02', '03', '04', '05', '10', '11', '12', '13', '14', '15'):
            m, v = img.ui_load(B.P + 'UI.svo', n, ip); R[n + '.TXV'] = bytes(FU.parchear(tex.txm(m)[0], v)); continue
        if n.startswith('TOWNMAP'):
            m, v = img.ui_load(B.J + 'UI.svo', n, ij); w = bytearray(v); z = n[7:]
            if z not in IM: print('sin rotulo', n); continue
            for t in tex.txm(m): Q.poner(t, w, IM[z]); hechos += 1
            R[n + '.TXM'] = m; R[n + '.TXV'] = bytes(w); continue
        if n + '.TXM' not in id_: continue
        m, v = img.ui_load(B.P + 'UI.svo', n, ip); D = de_nombres(*img.ui_load(B.DE + 'UI.svo', n, id_)); w = None
        for t in tex.txm(m):
            if t['name'] == 'U_MENUBTLFONT00': w = bytearray(v) if w is None else w; letra_combate(t, w, nsp(D, t['name'])); continue
            x = elegir(t['name'], D, t, v)
            if x is None: continue
            w = bytearray(v) if w is None else w; e = Q.poner(t, w, x); hechos += 1; print(n, t['name'], round(e, 2))
        if w is not None: R[n + '.TXV'] = bytes(w)
    svo(B.P + 'UI.svo', R, OUT + 'UI.svo'); print('texturas', hechos)
if __name__ == '__main__':
    t = time.time(); os.makedirs(OUT, exist_ok=True)
    for q in sys.argv[1:]: {'ui': ui, 'btl': btl}.get(q, lambda: grupo(q))()
    print(round(time.time() - t), 's')
