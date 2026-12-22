"""Ancho en pantalla (fuente 0) y reparto de los renglones que no caben. No cambia ninguna palabra."""
import re, struct, unicodedata, os
_d = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trabajo/eboot/EBOOT.elf'), 'rb').read()
W = struct.unpack_from('>544I', _d, 0x720860)
NOM = {'YUR':'Yuri','EST':'Estellise','EST_P':'Estelle','KAR':'Karol','RIT':'Rita','RAV':'Raven','JUD':'Judith','JUD_P':'Judy','RAP':'Repede','FRE':'Flynn','PAT':'Patty'}
def _w(c):
    c = unicodedata.normalize('NFD', c)[0]; c = {'¿':'?','¡':'!','º':'o','ª':'a','«':'"','»':'"','\xa0':' '}.get(c, c)
    u = '\u3000' if c == ' ' else {'"':'”',"'":'’','-':'－'}.get(c, chr(ord(c) + 0xFEE0) if 33 <= ord(c) < 127 else c)
    try: b = u.encode('cp932')
    except UnicodeEncodeError: return 20
    i = (b[0]-0x81)*0xC0 + b[1]-0x40 if len(b) == 2 else 999
    return W[i] if i < 544 else 20
def ancho(s):
    s = re.sub(r'\t\([^)]*\)', '', s)          # codigo de voz: no se ve
    s = re.sub(r'\x04\(([^)]*)\)', lambda m: NOM.get(m[1], 'Xxxxxx'), s); s = re.sub(r'\x06\([^)]*\)', 'MM', s)
    return sum(map(_w, re.sub(r'[\x01-\x08\x0b-\x1f](\([^)]*\))?', '', s)))
def repartir(s, lim):
    pag = []
    for p in s.split('\x0c'):
        L = []
        for l in p.split('\n'):
            n = -(-ancho(l) // lim)
            while n > 1:                       # n renglones lo mas parejos posible
                w = l.split(' '); obj = ancho(l) / n; o = ['']
                for x in w:
                    c = (o[-1] + ' ' + x).strip(' ')
                    if o[-1] and len(o) < n and (ancho(c) > lim or ancho(c) - obj > obj - ancho(o[-1])): o.append(x)
                    else: o[-1] = c
                if max(map(ancho, o)) <= lim: L += o; break
                n += 1
                if n > len(l.split(' ')) + 1: L += o; break      # una sola palabra mas ancha que el limite
            else: L.append(l)
        pag.append('\n'.join(L))
    return '\x0c'.join(pag)
