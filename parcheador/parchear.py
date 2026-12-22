#!/usr/bin/env python3
"""Tales of Vesperia PS3 (BLJS10053) - parche al español latino.

  python3 parchear.py [carpeta del juego]              instala el español
  python3 parchear.py --restaurar [carpeta del juego]  vuelve a como estaba

Necesita Python 3.6 o posterior, sin nada más. parche_es.dat debe estar junto a este archivo."""
import hashlib, lzma, os, shutil, struct, sys, zipfile
VERSION = '1.0'
RESPALDO = '_RESPALDO_ESPANOL'
AQUI = os.path.dirname(os.path.abspath(__file__))
BLOQUE = 0x10000
NUEVO = 2**64 - 1
class Fallo(Exception): pass

def buscar(c):
    """carpeta USRDIR a partir de lo que indique el usuario"""
    c = os.path.abspath(os.path.expanduser(c.strip().strip('"\'')))
    for r in ('', 'USRDIR', os.path.join('PS3_GAME', 'USRDIR')):
        p = os.path.join(c, r) if r else c
        if os.path.isdir(p) and (os.path.isfile(os.path.join(p, 'chat.svo')) or os.path.isfile(os.path.join(p, 'map.svo'))): return p
    raise Fallo('No encuentro el juego en esa carpeta. Elige la que contiene PS3_GAME.')
def raiz(u):
    p = os.path.dirname(u); return os.path.dirname(p) if os.path.basename(p).upper() == 'PS3_GAME' else p
def es_bljs(u):
    s = os.path.join(os.path.dirname(u), 'PARAM.SFO')
    if not os.path.isfile(s): return True
    with open(s, 'rb') as f: return b'BLJS10053' in f.read()
def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        while True:
            b = f.read(1 << 22)
            if not b: return h.hexdigest()
            h.update(b)

# ---- diferencias ----
def aplicar_delta(z, n, viejo, nuevo, suma):
    ops = z.read(n + '.ops'); h = hashlib.md5()
    with z.open(n + '.dat') as dat, open(viejo, 'rb') as a, open(nuevo, 'wb') as o:
        for k in range(struct.unpack_from('<I', ops)[0]):
            org, l = struct.unpack_from('<QQ', ops, 4 + 16 * k); f = dat
            if org != NUEVO: f = a; a.seek(org)
            while l:
                b = f.read(min(l, 1 << 22))
                if not b: raise Fallo(n + ': faltan datos en el parche')
                h.update(b); o.write(b); l -= len(b)
    if h.hexdigest() != suma: raise Fallo(n + ': el resultado no es el esperado')

# ---- skits: solo se cambia el bloque de subtítulos (TO8CHTX); voz y tiempos quedan como estén ----
class Tlzc:
    """TLZC tipo 4: bloques LZMA independientes de 64 KB; tamaño 0 = sin comprimir"""
    def __init__(s, r):
        if r[:4] != b'TLZC' or r[5] != 4: raise Fallo('formato de skit desconocido')
        s.r = r; s.n, = struct.unpack_from('<I', r, 12); s.props = r[0x18:0x1D]; nb = -(-s.n // BLOQUE)
        s.tam = list(struct.unpack_from('<%dH' % nb, r, 0x1D)); s.pos = []; p = 0x1D + 2 * nb
        for i, t in enumerate(s.tam): s.pos.append(p); p += t or s.largo(i)
    def largo(s, i): return min(BLOQUE, s.n - i * BLOQUE)
    def crudo(s, i): return s.r[s.pos[i]:s.pos[i] + (s.tam[i] or s.largo(i))]
    def bloque(s, i):
        b = s.crudo(i)
        if s.tam[i] == 0: return b
        q = s.props[0]; f = {'id': lzma.FILTER_LZMA1, 'lc': q % 9, 'lp': q // 9 % 5, 'pb': q // 45, 'dict_size': struct.unpack_from('<I', s.props, 1)[0]}
        d = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[f]).decompress(b, s.largo(i))
        if len(d) != s.largo(i): raise Fallo('skit dañado')
        return d
    def leer(s, a, b): i = a // BLOQUE; return b''.join(s.bloque(k) for k in range(i, -(-b // BLOQUE)))[a - i * BLOQUE:b - i * BLOQUE]
def subtitulos(t):
    """(cabecera, [(offset, hueco, tamaño)], posición de la tabla, ancho de entrada, índice de TO8CHTX, datos actuales)"""
    c = bytearray(t.leer(0, 0x200)); n, hs, st, es = struct.unpack_from('>IIIH', c, 4)
    if c[:4] != b'FPS4' or c[0x16] == 0xFF or hs + n * es > 0x200: raise Fallo('formato de skit desconocido')
    T = [struct.unpack_from('>III', c, hs + i * es) for i in range(n)]
    for i, (a, b, s) in enumerate(T):
        if 0x20 < s < 0x10000:
            d = t.leer(a, a + s)
            if d[:7] == b'TO8CHTX': return c, T, hs, es, i, d
    raise Fallo('skit sin subtítulos')
def cambiar_skit(r, nuevo):
    t = Tlzc(r); c, T, hs, es, i, d = subtitulos(t)
    if d == nuevo: return r
    if d[0xC:0x10] != nuevo[0xC:0x10]: raise Fallo('los subtítulos no corresponden a este skit')
    a, hueco, _ = T[i]; h2 = max(hueco, -(-len(nuevo) // 0x80) * 0x80); dif = h2 - hueco
    struct.pack_into('>III', c, hs + i * es, a, h2, len(nuevo))
    if dif:
        for k, (x, y, w) in enumerate(T):
            if k != i and x > a: struct.pack_into('>I', c, hs + k * es, x + dif)
    n2 = t.n + dif; nb = -(-n2 // BLOQUE); p0 = a // BLOQUE; fin = nb if dif else -(-(a + h2) // BLOQUE)
    cola = nuevo.ljust(h2, b'\0') + t.leer(a + hueco, t.n if dif else min(fin * BLOQUE, t.n)); zona = t.leer(p0 * BLOQUE, a) + cola if a % BLOQUE else cola
    tam = []; cuerpo = []
    for k in range(nb):
        if p0 <= k < fin: b = zona[(k - p0) * BLOQUE:(k - p0 + 1) * BLOQUE]; s = 0
        else: b = None
        if k * BLOQUE < 0x200:
            if b is None: b = t.bloque(k)
            b = bytes(c) + b[0x200:]; s = 0
        if b is None: b = t.crudo(k); s = t.tam[k]
        tam.append(s); cuerpo.append(b)
    x = t.props + struct.pack('<%dH' % nb, *tam) + b''.join(cuerpo); o = r[:8] + struct.pack('<II', 0x18 + len(x), n2) + r[16:24] + x
    if subtitulos(Tlzc(o))[5] != nuevo: raise Fallo('comprobación del skit fallida')
    return o
def leer_skits(z):
    b = z.read('skits.bin'); p = 4; o = {}
    for _ in range(struct.unpack_from('<I', b)[0]):
        l, = struct.unpack_from('<I', b, p + 16); o[b[p:p+16].rstrip(b'\0').decode()] = b[p+20:p+20+l]; p += 20 + l
    return o
def indice(f):
    c = f.read(0x1C)
    if c[:4] != b'FPS4': raise Fallo('chat.svo no es válido')
    n, hs, st, es = struct.unpack_from('>IIIH', c, 4); f.seek(0); pre = bytearray(f.read(st)); T = []
    for i in range(n - 1): a, b, s = struct.unpack_from('>III', pre, hs + i * es); T.append((pre[hs+i*es+12:hs+i*es+44].split(b'\0')[0].decode('latin1'), a, s))
    return pre, T, hs, es
def skits_listos(p, S):
    with open(p, 'rb') as f:
        T = indice(f)[1]
        if not set(S) <= {x[0] for x in T}: raise Fallo('chat.svo no tiene todos los skits: no es el de este juego')
        for n, a, s in T:
            if n in S:
                f.seek(a)
                if subtitulos(Tlzc(f.read(s)))[5] != S[n]: return False
    return True
def aplicar_skits(viejo, nuevo, S):
    with open(viejo, 'rb') as f, open(nuevo, 'wb') as o:
        pre, T, hs, es = indice(f); o.write(pre); p = len(pre)
        for i, (n, a, s) in enumerate(T):
            f.seek(a); d = f.read(s)
            if len(d) != s: raise Fallo('chat.svo está incompleto')
            if n in S: d = cambiar_skit(d, S[n])
            h = -(-len(d) // 0x800) * 0x800; struct.pack_into('>III', pre, hs + i * es, p, h, len(d)); o.write(d.ljust(h, b'\0')); p += h
        struct.pack_into('>I', pre, hs + len(T) * es, p); o.seek(0); o.write(pre)

# ---- instalar y restaurar ----
def recuperar(u, resp, n):
    """si un corte dejó el archivo a medio cambiar, vuelve el original"""
    if not os.path.exists(os.path.join(u, n)) and os.path.exists(os.path.join(resp, n)): os.replace(os.path.join(resp, n), os.path.join(u, n))
def guardar(u, resp, n):
    d = os.path.join(resp, n)
    if os.path.exists(d):                     # nunca se pisa un respaldo anterior
        k = 1
        while os.path.exists('%s.anterior%d' % (d, k)): k += 1
        os.replace(d, '%s.anterior%d' % (d, k))
    os.replace(os.path.join(u, n), d)
def instalar(carpeta, di=print):
    u = buscar(carpeta); resp = os.path.join(raiz(u), RESPALDO)
    if not es_bljs(u): raise Fallo('Este juego no es BLJS10053 (la versión japonesa de PS3).')
    dat = os.path.join(AQUI, 'parche_es.dat')
    if not os.path.isfile(dat): raise Fallo('Falta parche_es.dat junto al parcheador.')
    with zipfile.ZipFile(dat) as z:
        L = [x.split() for x in z.read('lista.txt').decode().splitlines() if x]; S = leer_skits(z); hacer = []; di('Comprobando los archivos del juego...')
        for x in L:
            n = x[1]; p = os.path.join(u, n); recuperar(u, resp, n)
            if not os.path.isfile(p): raise Fallo('Falta el archivo ' + n)
            if x[0] == 'skits': listo = skits_listos(p, S)
            else:
                t = os.path.getsize(p); m = md5(p) if t in (int(x[-2]), int(x[2])) else ''; listo = m == x[-1]
                if x[0] == 'delta' and not listo and m != x[3]: raise Fallo(n + ' no es el original japonés.\nEste parche necesita la versión japonesa sin otros parches de texto (el doblaje sí es compatible).\nNo se ha cambiado nada.')
            di('  %-13s %s' % (n, 'ya está en español' if listo else 'listo para parchear'))
            if not listo: hacer.append(x)
        if not hacer: di('El juego ya está en español. No hay nada que hacer.'); return
        falta = sum(int(x[-2]) if x[0] != 'skits' else os.path.getsize(os.path.join(u, x[1])) + (150 << 20) for x in hacer); libre = shutil.disk_usage(u).free
        if libre < falta + (50 << 20): raise Fallo('Falta espacio en el disco: hacen falta %.1f GB y hay %.1f GB.' % (falta / 1e9, libre / 1e9))
        os.makedirs(resp, exist_ok=True); tmp = [os.path.join(u, x[1] + '.nuevo') for x in hacer]
        try:
            for x, t in zip(hacer, tmp):     # primero se crean y comprueban todos; solo después se cambian
                n = x[1]; p = os.path.join(u, n); di('Creando %s...' % n)
                if x[0] == 'delta': aplicar_delta(z, n, p, t, x[-1])
                elif x[0] == 'skits': aplicar_skits(p, t, S)
                else:
                    with z.open(n) as a, open(t, 'wb') as o: shutil.copyfileobj(a, o)
                    if md5(t) != x[-1]: raise Fallo(n + ': el resultado no es el esperado')
            for x, t in zip(hacer, tmp): guardar(u, resp, x[1]); os.replace(t, os.path.join(u, x[1]))
        finally:
            for t in tmp:
                if os.path.exists(t): os.remove(t)
    di('Listo: el juego está en español.\nLos archivos anteriores están en ' + resp)
def restaurar(carpeta, di=print):
    u = buscar(carpeta); resp = os.path.join(raiz(u), RESPALDO)
    N = [n for n in sorted(os.listdir(resp)) if '.anterior' not in n] if os.path.isdir(resp) else []
    if not N: raise Fallo('No hay respaldo que restaurar en este juego.')
    for n in N: os.replace(os.path.join(resp, n), os.path.join(u, n)); di('  restaurado ' + n)
    if not os.listdir(resp): os.rmdir(resp)
    di('Listo: el juego está como antes del parche.')
def main():
    a = sys.argv[1:]; r = '--restaurar' in a; a = [x for x in a if x != '--restaurar']; print('Tales of Vesperia PS3 (BLJS10053) - Español latino v%s\n' % VERSION)
    try:
        c = a[0] if a else input('Carpeta del juego (la que contiene PS3_GAME): ')
        (restaurar if r else instalar)(c)
    except (Fallo, OSError, zipfile.BadZipFile) as e: print('\nERROR: %s' % e); return 1
    except (KeyboardInterrupt, EOFError): print('\nCancelado.'); return 1
    return 0
if __name__ == '__main__': sys.exit(main())
