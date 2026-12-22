"""Corta los renglones que no caben en su ventana, sin cambiar ninguna palabra (solo mueve saltos de linea).
Limite = renglon mas ancho que usan el japones o el parche ingles en esa clase de texto (unidades de anchos.ancho)."""
import re, anchos as A
# (id desde, id hasta, ancho, renglones por pagina)
REGLAS = [
 (33892490, 33892490, 804, 4), (33892509, 33892510, 804, 3),      # avisos de error y de red
 (40002, 43042, 725, 2),      # artes y habilidades
 (50002, 50829, 756, 2), (60000, 60125, 701, 2),
 (110003, 114123, 800, 2),    # objetos
 (160003, 160128, 700, 2),    # comidas
 (210000, 210077, 661, 2), (220002, 220889, 729, 2),
 (230002, 230309, 571, 10),   # sinopsis (caja fija)
 (240000, 240231, 810, 10), (280000, 280212, 752, 2),
 (310002, 310139, 496, 13),   # libro de batalla (caja fija)
 (320000, 320186, 817, 11), (330008, 331004, 800, 2),
 (370000, 930025, 700, 4), (940000, 940009, 700, 4)]     # habitantes: mismos globos que la historia
HISTORIA = (870, 3)
def mejor2(p):
    """el corte en dos renglones que deja mas corto el mas largo"""
    w = p.split(' '); return min((' '.join(w[:k]) + '\n' + ' '.join(w[k:]) for k in range(1, len(w))), key=lambda r: max(map(A.ancho, r.split('\n'))))
def pagina(p, lim, n):
    fin = p[len(p.rstrip('\n')):]; p = p[:len(p) - len(fin)]
    if all(A.ancho(l) <= lim for l in p.split('\n')): return p + fin
    q = re.sub(r'(\d) %', '\\1\ue000%', p); n = max(n, q.count('\n') + 1)      # "75 %" no se separa
    r = A.repartir(q, lim)
    if r.count('\n') + 1 > n:                    # descripciones de dos renglones: no hay sitio para un tercero
        J = [re.sub(r' *\n *', ' ', x) for x in q.split('\n\n')]      # se rehace cada parrafo entero
        r = mejor2(J[0]) if n == 2 else '\n\n'.join(A.repartir(x, lim) for x in J); assert r.count('\n') < n, p
        if max(map(A.ancho, r.split('\n'))) >= max(map(A.ancho, q.split('\n'))): r = q
    return r.replace('\ue000', ' ') + fin
def cortar(s, lim, n): return '\x0c'.join(pagina(p, lim, n) for p in s.split('\x0c'))
def regla(i): return next(((l, n) for a, b, l, n in REGLAS if a <= i <= b), None)
def dic(i, s, otros=()):
    """otros: textos japones e ingles de la misma entrada"""
    r = regla(i)
    if not r and otros and 33892113 <= i <= 33912765:        # menus: si el original usa varios renglones y el espanol menos
        n = min(max(p.rstrip('\n').count('\n') + 1 for p in o.split('\x0c')) for o in otros)
        if n > 1 and s.count('\n') + 1 < n and '\x0c' not in s: r = (max([641] + [A.ancho(l) for o in otros for l in o.split('\n')]), n)
    return cortar(s, *r) if r else s
def palabras(s): return re.sub(r'[ \n]+', ' ', s.replace('\x0c', ' \x0c ')).strip(' ')      # los codigos de control cuentan
