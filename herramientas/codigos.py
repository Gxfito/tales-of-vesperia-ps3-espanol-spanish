"""Botones: la DE nombra algunos que PS3 no conoce; se cambian por el que usa PS3 en ese mismo texto."""
import re, pegadas
BOT = re.compile(r'\x06\([A-Za-z0-9_]*\)')
FIJOS = {'RBS': 'RBU', 'RBX': 'RBL', 'RBR': 'CCL', 'RBD': 'ETR'}
def ajustar(es, ps3, conocidos):
    """texto con botones validos en PS3. conocidos = conjunto de codigos '\\x06(XXX)' que aparecen en PS3"""
    es = pegadas.separar(es); es = es.replace('x6(', '\x06(') if '\x06' not in es else es
    es = re.sub(r'(?<!\x06)\(([A-Z][A-Z0-9_]{1,5})\)', lambda m: '\x06' + m[0] if '\x06' + m[0] in ps3 else m[0], es)
    a, b = BOT.findall(es), BOT.findall(ps3)
    if all(x in conocidos for x in a): return es
    it = iter(range(len(a)))
    def f(m):
        k = next(it)
        if m[0] in conocidos: return m[0]
        return b[k] if len(a) == len(b) else '\x06(%s)' % FIJOS[m[0][2:-1]]
    return BOT.sub(f, es)
