"""Rotulos de zona (U_MAP_*): tabla de trozos (script 0 de scenario.dat) hecha a partir de las imagenes _NSP."""
import sys, struct, os; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, tex, img
from PIL import Image, ImageFilter
MAXT = 24; COMP = 10; X0 = 106
def runs(b, hueco=0):
    r = []; k = 0
    while k < len(b):
        if b[k]:
            s = k
            while k < len(b) and b[k]: k += 1
            if r and s - r[-1][1] <= hueco: r[-1][1] = k
            else: r.append([s, k])
        else: k += 1
    return r
def bandas(im):
    a = np.asarray(im).astype(int); osc = (a[..., 3] > 120) & (a[..., :3].sum(2) < 330)
    osc[:28] = 0; osc[290:] = 0
    return osc, runs(osc.any(1), 5)
FINMAX = 1010   # borde derecho maximo que ya usaba el juego
def componer(im, tmax):
    """im = imagen _NSP; devuelve (imagen 512x512 recompuesta, trozos). Mismas letras, con el espaciado final ya aplicado."""
    hi = im.convert('RGBA').resize((1024, 1024), Image.LANCZOS) if im.size != (1024, 1024) else im.convert('RGBA'); base = hi.resize((512, 512), Image.LANCZOS)
    osc, B = bandas(base); T = []; x = X0
    if any(b[0] < 80 for b in B):
        c = np.flatnonzero(osc[32:80].any(0)); w = min(512, (int(c[-1]) + 10 + 3) // 4 * 4); T.append([100, 0, 32, w, 48, x, -4, 0]); x += w + 20
    M = np.asarray(Image.fromarray(osc.astype('u1') * 255).filter(ImageFilter.MaxFilter(17))) > 0     # solo letras (abajo esta el emblema)
    A = np.array(hi); m2 = M.repeat(2, 0).repeat(2, 1); A[448:][~m2[448:]] = 0; hi = Image.fromarray(A); filas = sorted({96 + 64 * ((max(b[0], 96) - 96 + 8) // 64) for b in B if b[0] >= 80}); 
    tira = Image.new('RGBA', (4096, 128)); X = 18; cor = [0]; esp = []
    for nf, v in enumerate(filas):
        h = 64
        R = runs(osc[v:v + 64].any(0))
        for q, (s, e) in enumerate(R):
            l = max(0, s - 9, 0 if q == 0 else (R[q - 1][1] + s) // 2); r = min(512, e + 9, 512 if q == len(R) - 1 else (e + R[q + 1][0] + 1) // 2)
            if q == 0:
                if nf: X += 2 * 23                                   # espacio entre palabras al cambiar de renglon
                xl = X
            else: xl = X + 2 * (s - R[q - 1][1] - COMP)               # hueco original menos la compresion del juego
            if q or nf: cor.append((xl + X) // 2); esp.append((xl - X, len(cor) - 1))
            tira.alpha_composite(hi.crop((2 * l, 2 * v, 2 * r, 2 * (v + h))), (max(0, xl - 2 * (s - l)), 0)); X = xl + 2 * (e - s)
    W = X + 18; cor.append(W); tira = tira.crop((0, 0, W, 128)); fac = min(1, (FINMAX - x) * 2 / W)
    if fac < 1:
        nw, nh = round(W * fac), round(128 * fac); t2 = Image.new('RGBA', (nw, 128)); t2.paste(tira.resize((nw, nh), Image.LANCZOS), (0, round(96 * (1 - fac)))); tira = t2; cor = [round(c * fac) for c in cor]; W = nw
    lo = tira.resize(((W + 1) // 2, 64), Image.LANCZOS); cor = sorted({c // 2 for c in cor}); cor[-1] = lo.width
    piez = [[a, b] for a, b in zip(cor, cor[1:])]
    while len(piez) + len(T) > MAXT:
        k = min(range(len(piez) - 1), key=lambda k: piez[k + 1][1] - piez[k][0]); piez[k][1] = piez.pop(k + 1)[1]
    b2 = np.array(base); b2[96:224] = (255, 240, 211, 0); b2[224:][M[224:]] = (255, 240, 211, 0); out = Image.fromarray(b2); fila = 0; ini = 0; ns = len(T)
    for a, b in piez:
        if b - ini > 512: fila += 1; ini = a
        assert fila < 2, 'no cabe'
        out.paste(lo.crop((a, 0, b, 64)), (a - ini, 96 + 64 * fila)); T.append([0, a - ini, 96 + 64 * fila, b - a, 64, x + a, -16, 0])
    n = len(piez); t0 = 120 if ns else 100; paso = max(3, min(12, (tmax - t0) // max(1, n - 1)))
    for k in range(n): T[ns + k][0] = t0 + k * paso
    return out, [tuple(t) for t in T], fac
def aplicar(d, tablas):
    """d = script 0 PS3 (big endian); tablas {nombre: trozos}. Escribe la lista 'japonesa' y hace que la inglesa sea la misma."""
    d = bytearray(d); b = struct.unpack_from('>I', d, 12)[0]; u = lambda o: struct.unpack_from('>i', d, o)[0]
    tJ, tE, oJ, oE, inf = [b + u(o) for o in (0x156DC, 0x15710, 0x156E4, 0x15718, 0x156BC)]
    assert (u(0x156DC), u(0x15710)) == (0x560, 0x3780); total = 582; k = 0; F = []
    for i in range(0x31):
        I = inf + i * 0xAC; nm = d[I:d.index(b'\0', I)].decode(); T = tablas[nm] if u(I + 0xA4) else []
        struct.pack_into('>i', d, oJ + i * 8, k); struct.pack_into('>i', d, oE + 4 + i * 8, k); struct.pack_into('>2i', d, I + 0xA4, len(T), len(T)); F += T; k += len(T)
    assert k <= total, k
    for q in range(total): struct.pack_into('>8i', d, tJ + q * 32, *(F[q] if q < k else (0,) * 8))
    struct.pack_into('>i', d, 0x15710, 0x560); return bytes(d), k
