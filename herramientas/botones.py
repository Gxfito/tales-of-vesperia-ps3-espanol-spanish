"""Tutoriales de habilidades/cocina (_NSP): cambia los botones de Xbox por los de PlayStation de la imagen japonesa de PS3."""
import numpy as np
from PIL import Image
import pinta
Y0, Y1 = 632, 678
# (x0,x1 a borrar en NSP), (x0,x1 del icono en la imagen PS3), centro destino, escala
HAB = [((193, 224), (102, 133), 209, 1), ((341, 377), (317, 358), 357, 1), ((573, 624), (459, 538), 595, .76), ((740, 815), (686, 765), 775, .96), ((960, 990), (939, 984), 968, .98)]
COC = [((376, 407), (341, 373), 391, 1), ((544, 573), (450, 479), 558, 1), ((653, 682), (555, 584), 668, 1), ((793, 829), (720, 764), 809, 1)]
def _bg(a, x0, x1):
    l, r = a[Y0:Y1, x0 - 2:x0].mean(1), a[Y0:Y1, x1:x1 + 2].mean(1); k = np.linspace(0, 1, x1 - x0)[None, :, None]; return l[:, None] * (1 - k) + r[:, None] * k
def cambiar(nsp, jp, modo):
    a = np.asarray(pinta.reduce(nsp, 1280, 720)).astype(np.float32).copy(); j = np.asarray(jp.convert('RGBA')).astype(np.float32); L = HAB if modo == 'hab' else COC
    for (x0, x1), _, _, _ in L: a[Y0:Y1, x0:x1] = _bg(a, x0, x1)
    for _, (s0, s1), c, e in L:
        d = j[Y0:Y1, s0:s1] - _bg(j, s0, s1); w = round((s1 - s0) * e); h = round((Y1 - Y0) * e)
        if e != 1: d = np.stack([np.asarray(Image.fromarray(d[..., k].astype(np.float32), 'F').resize((w, h), Image.LANCZOS)) for k in range(4)], -1)
        x = round(c - w / 2); y = Y0 + round((Y1 - Y0 - h) * .62); a[y:y + h, x:x + w] += d
    a[..., 3] = 255; return Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8), 'RGBA')
