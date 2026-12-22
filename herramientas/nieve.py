"""Hoja de controles del snowboard (_NSP) sin las columnas de Xbox/teclado y con START en lugar de OPTIONS."""
import numpy as np
from PIL import Image, ImageFilter
def adaptar(im):
    s = im.convert('RGBA'); o = s.copy()
    o.paste(s.crop((1400, 256, 1480, 936)).resize((1345, 680), Image.BILINEAR), (586, 256))          # celdas vacias
    c = s.crop((1046, 330, 1400, 932)); o.paste(c, (596, 330))                                          # columna del mando
    y0, y1 = 712, 780; bl = s.crop((1400, y0, 1480, y1))                                                # fila Pausar
    o.paste(bl.resize((220, y1 - y0), Image.BILINEAR), (710, y0))
    osc = Image.new('L', (300, 48)); x = 14                                                             # S T A R T
    for a, b, cy in ((1312, 1335, 744), (1223, 1248, 744), (716, 742, 818), (1172, 1195, 440), (1223, 1248, 744)):
        q = s.crop((a, cy - 24, b, cy + 24)).convert('L').point(lambda v: max(0, min(255, (205 - v) * 255 // 110))); osc.paste(q, (x, 0)); x += b - a + 4
    halo = osc.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(1))
    o.paste((255, 255, 255, 255), (704, 720, 1004, 768), halo); o.paste((29, 45, 54, 255), (704, 720, 1004, 768), osc)
    a = np.array(o).astype(float); y0, y1 = 942, 1006; k = np.linspace(0, 1, y1 - y0)[:, None, None]    # notas al pie sobre Xbox/DS4
    a[y0:y1, 112:1084] = a[y0 - 2, 112:1084] * (1 - k) + a[y1 + 1, 112:1084] * k; return Image.fromarray(a.round().astype(np.uint8), 'RGBA')
