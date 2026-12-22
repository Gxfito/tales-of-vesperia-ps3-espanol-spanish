"""Dibuja las letras espanolas en los FONTTEX y ajusta la tabla de anchos del ELF."""
import struct, math
import numpy as np
from PIL import Image, ImageDraw
import tex, es_enc as E
ANCHOS = 0x720860
def _trazo(kind, cx, base_y, w):
    k = 8; im = Image.new('L', (32*k, 32*k), 0); d = ImageDraw.Draw(im)
    if kind == 'agudo':
        d.polygon([((cx-1.6)*k, base_y*k), ((cx-1.6+w*.75)*k, base_y*k), ((cx+2.6+w*.35)*k, (base_y-4.6)*k), ((cx+2.2-w*.5)*k, (base_y-4.6)*k)], fill=255)
    elif kind == 'dier':
        r = w*.62
        for x in (cx-2.9, cx+2.9): d.ellipse([(x-r)*k, (base_y-1.8-r)*k, (x+r)*k, (base_y-1.8+r)*k], fill=255)
    else:
        for i in range(161):
            t = i/160; x = cx-4.5+9*t; y = base_y-2.2-1.25*math.sin(2*math.pi*t); r = w*.42
            d.ellipse([(x-r)*k, (y-r)*k, (x+r)*k, (y+r)*k], fill=255)
    return np.asarray(im.resize((32, 32), Image.BOX))
def glifo(cell, c):
    a = cell.copy(); b = E.base(c); rows = lambda z: np.flatnonzero(z.max(1) > 90)
    if c in '¿¡':
        r = rows(a); cols = np.flatnonzero(a.max(0) > 90); o = np.zeros_like(a)
        g = a[max(r[0]-1,0):r[-1]+2, max(cols[0]-1,0):cols[-1]+2][::-1, ::-1]; y = min(max(r[0]-1,0)+4, 32-g.shape[0]); x = max(cols[0]-1,0)
        o[y:y+g.shape[0], x:x+g.shape[1]] = g; return o
    if c in 'ºª':
        im = Image.fromarray(a); r = rows(a); g = np.asarray(im.resize((22, 22), Image.LANCZOS)); o = np.zeros_like(a)
        top = int(r[0]*22/32); y = max(0, r[0]-6-top); o[y:y+22, :22] = g; return o
    if b == 'i':                                    # quitar el punto
        s = a.max(1) > 40; r = np.flatnonzero(s)
        gaps = [y for y in range(r[0], r[-1]) if not s[y]]
        if gaps: a[:gaps[-1]+1] = 0
    r = rows(a); need = 7
    if r[0] < need:                                 # bajar un poco si no hay sitio arriba
        n = min(need-r[0], 31-r[-1]); a = np.roll(a, n, 0); a[:n] = 0; r = rows(a)
    cols = np.flatnonzero(a[r[0]:r[0]+max(4,(r[-1]-r[0])//2)].max(0) > 90); cx = (cols[0]+cols[-1]+1)/2
    peso = min(3.2, max(1.7, np.median([(row > 127).sum() for row in cell_i[0][12:22]]) if cell_i else 2.2))
    kind = 'dier' if c in 'üÜ' else 'tilde' if c in 'ñÑ' else 'agudo'
    return np.maximum(a, _trazo(kind, cx, r[0]-1.2, peso))
cell_i = []
def _alpha_block(px):
    hi, lo = int(px.max()), int(px.min())
    if hi == lo: return bytes((hi, hi)) + b'\0'*6
    pal = np.array([hi, lo] + [((7-i)*hi + i*lo)/7 for i in range(1, 7)])
    ix = np.abs(px.reshape(-1, 1).astype(float) - pal).argmin(1); v = 0
    for i, q in enumerate(ix): v |= int(q) << (3*i)
    return bytes((hi, lo)) + v.to_bytes(6, 'little')
def parchear(t, txv):
    out = bytearray(txv); sl = [np.array(s)[..., 3] for s in tex.ps3_volume_slices(t, txv)]
    def get(i): z, r, c = i//256, i//16%16, i%16; return sl[z][r*32:r*32+32, c*32:c*32+32].copy()
    cell_i[:] = [get(E.celda_ascii('l'))]
    for ch, cod in E.MAPA.items():
        g = glifo(get(E.celda_ascii(E.base(ch))), ch); i = E.celda(cod); z, r, c = i//256, i//16%16, i%16
        for by in range(8):
            for bx in range(8):
                o = t['loc'] + ((z//4)*4*128*128 + ((r*8+by)*128 + c*8+bx)*4 + z%4)*16
                out[o:o+16] = _alpha_block(g[by*4:by*4+4, bx*4:bx*4+4]) + b'\xff\xff\xff\xff\0\0\0\0'
    return bytes(out)
def anchos(elf):
    d = bytearray(elf)
    for f in range(6):
        for ch, cod in E.MAPA.items():
            w, = struct.unpack_from('>I', d, ANCHOS + f*0x880 + 4*E.celda_ascii(E.base(ch)))
            if ch in 'ºª': w = max(6, round(w*22/32)+1)
            struct.pack_into('>I', d, ANCHOS + f*0x880 + 4*E.celda(cod), w)
    return bytes(d)
