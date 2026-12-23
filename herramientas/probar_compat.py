"""Prueba el parcheador con el del doblaje en los dos ordenes. Necesita dos copias del juego original en trabajo/pr/A y B.
Uso: python tools/probar_compat.py <parcheador español> <parcheador del doblaje> <Data64 de la DE>"""
import sys, os, hashlib, struct, subprocess, time, threading
from concurrent.futures import ProcessPoolExecutor as P, ThreadPoolExecutor as H
sys.path.insert(0, 'tools'); from fps4 import fps4; from tlzc import decompress
T = 'trabajo/pr/'; U = '/PS3_GAME/USRDIR/'; ES, DUB, DE = ([os.path.abspath(a) for a in sys.argv[1:]] + [''] * 3)[:3]; ini = time.time()
def md5(p):
    with open(p, 'rb') as f: return hashlib.file_digest(f, 'md5').hexdigest()
def foto(g):
    r = T + g + '/PS3_GAME/'; L = sorted(os.path.relpath(os.path.join(d, f), r) for d, _, F in os.walk(r) for f in F)
    with H(4) as h: return dict(zip(L, h.map(lambda f: md5(r + f), L)))
def corre(g, paso, exe, *a):
    log = T + g + '_' + paso + '.txt'; t = time.time(); s = subprocess.run([exe, a[0], os.path.abspath(T + g), *a[1:], os.path.abspath(log)]).returncode
    x = open(log, encoding='utf8').read().strip(); print('%4ds %s %-22s sale %d (%ds) | %s' % (time.time() - ini, g, paso, s, time.time() - t, ' / '.join(x.split('\n')[-3:])[:230]), flush=True); return s, x
def es(g, p, o='/instalar'): return corre(g, p, ES, o)
def dub(g, p): return corre(g, p, DUB, '/install', DE)
def undub(g, p): return corre(g, p, DUB, '/restore')
def ok(c, m): print('   ', 'BIEN' if c else 'MAL ', m, flush=True); FALLOS.append(m) if not c else None
FALLOS = []
def partes(x):
    p, a, s = x; f = open(p, 'rb'); f.seek(a); d = decompress(f.read(s)); return [hashlib.md5(d[o:o + l]).hexdigest() for o, _, l in (struct.unpack_from('>III', d, 0x1C + 16 * i) for i in range(5))]
def skits(ex, g): p = T + g + U + 'chat.svo' if len(g) == 1 else g; L = [x for x in fps4(p) if x[0].startswith('VC') and x[0].endswith('J.DAT')]; return dict(zip([x[0] for x in L], ex.map(partes, [(p, a, s) for _, a, s in L], chunksize=8)))
if __name__ == '__main__':
    orig = foto('A'); esp = {f: md5('output/es' + U + f) for f in ('UI.svo', 'btl.svo', 'chara.svo', 'effect.svo', 'scenario.dat', 'string.svo')}
    with P(8) as ex, H(2) as h:
        jo = skits(ex, 'A'); jes = skits(ex, 'output/es' + U + 'chat.svo'); print(len(jo), 'skits', flush=True)
        a = h.submit(dub, 'A', '1 doblaje'); b = h.submit(es, 'B', '1 español'); ok(b.result()[0] == 0, 'B español'); fb = foto('B')
        ok(all(fb['USRDIR' + os.sep + f] == m for f, m in esp.items()), 'B: los 6 archivos son los del port'); ok(skits(ex, 'B') == jes, 'B: skits = los del port')
        ok({f for f in fb if fb[f] != orig[f]} == {'USRDIR' + os.sep + f for f in [*esp, 'chat.svo', 'EBOOT.BIN']} | {'PARAM.SFO'}, 'B: solo cambian los 8 archivos y el nombre'); ok(fb['PARAM.SFO'] == '35adc32bf4344cfed46f69e770345c24', 'B: PARAM.SFO igual que el del parche ingles'); ok(a.result()[0] == 0, 'A doblaje'); fa = foto('A')
        b = h.submit(dub, 'B', '2 doblaje'); a = h.submit(es, 'A', '2 español'); ok(a.result()[0] == 0, 'A español encima del doblaje'); ok(b.result()[0] == 0, 'B doblaje encima del español')
        a = h.submit(foto, 'A'); b = h.submit(foto, 'B'); fa2, fb2 = a.result(), b.result(); ok(all(fa2[f] == fb2[f] for f in fa2 if not f.endswith('chat.svo')), 'mismo juego en los dos ordenes'); ja, jb = skits(ex, 'A'), skits(ex, 'B')
        ok(ja == jb, 'chat.svo: mismo contenido en los dos ordenes'); ok(all(ja[k][3] == jes[k][3] for k in ja), 'subtitulos en español'); ok(sum(ja[k][4] != jo[k][4] for k in ja) == len(ja), 'voces inglesas en todos')
        s, x = es('B', '3 repetir'); ok(s == 0 and 'No hay nada que hacer' in x, 'repetir no hace nada')
        s, x = es('B', '4 quitar mal orden', '/restaurar'); ok(s == 1 and foto('B') == fb2, 'se niega sin cambiar nada')
        s, x = undub('A', '3 quitar doblaje'); ok(s == 1 and foto('A') == fa2, 'el doblaje se niega sin cambiar nada')
        a = h.submit(es, 'A', '4 quitar español', '/restaurar'); b = h.submit(undub, 'B', '5 quitar doblaje'); a.result(), b.result(); ok(foto('A') == fa, 'A vuelve al doblaje, identico'); ok(foto('B') == fb, 'B vuelve al español, identico')
        a = h.submit(undub, 'A', '5 quitar doblaje'); b = h.submit(es, 'B', '6 quitar español', '/restaurar'); a.result(), b.result(); ok(foto('A') == orig, 'A vuelve al original'); ok(foto('B') == orig, 'B vuelve al original'); ok(sorted(os.listdir(T + 'B')) == ['PS3_GAME'], 'no quedan restos')
    print('FALLOS:', FALLOS or 'ninguno', '%ds' % (time.time() - ini))
