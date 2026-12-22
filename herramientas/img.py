"""Acceso comun a las texturas: UI.svo (TXM/TXV sueltos) y contenedores anidados."""
import io, struct
import numpy as np
from PIL import Image
import tex, arbol as A
def ui_load(path, base, ix=None):
    ix = ix or tex.svo_index(path); return tex.svo_read(path, base + '.TXM', ix), tex.svo_read(path, base + '.TXV', ix)
def de_img(m, v, k):
    """textura k (indice) de un TXM/TXV de la DE"""
    t = tex.txm(m)[k]; p = 0
    for i in range(k): p += 4 + struct.unpack_from('>I', v, p)[0]
    s, = struct.unpack_from('>I', v, p); return Image.open(io.BytesIO(v[p+4:p+4+s])).convert('RGBA')
