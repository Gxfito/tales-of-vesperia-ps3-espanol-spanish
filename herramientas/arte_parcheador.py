"""Fondo e icono del parcheador, con las imagenes de titulo del juego (trabajo/logo, las saca trabajo/logo1.py)."""
from PIL import Image, ImageFilter, ImageChops
import numpy as np, random
W, H = 720, 560; L = 'trabajo/logo/E_A101_TITLE_'; O = 'parcheador/fuente/'
im = lambda n: Image.open(L + n + '.png').convert('RGBA')
y, x = np.mgrid[0:H, 0:W].astype('f4'); t = (y / H)[..., None]
f = np.array([24, 14, 48]) * (1 - t) + np.array([66, 36, 104]) * t                         # noche morada
f += np.exp(-(((x - W/2) / 330) ** 2 + ((y - 105) / 120) ** 2))[..., None] * np.array([92, 56, 120])      # brillo tras el logo
F = Image.fromarray(np.clip(f, 0, 255).astype('u1'), 'RGB').convert('RGBA')
random.seed(7); e = Image.new('RGBA', (W, H)); 
for _ in range(120): a, b = random.randrange(W), random.randrange(215); e.putpixel((a, b), (255, 245, 255, random.randrange(50, 190)))
F.alpha_composite(e)
def poner(i, w, cx, cy, op=1.0):
    i = i.crop(i.getchannel('A').getbbox()); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); i.putalpha(i.getchannel('A').point(lambda v: int(v * op))); F.alpha_composite(i, (cx - i.width // 2, max(0, cy - i.height // 2)))
s = im('P007'); s.putalpha(s.convert('L')); s = s.resize((520, 520), Image.LANCZOS); s.putalpha(s.getchannel('A').point(lambda v: int(v * .10))); F.alpha_composite(s.crop((0, 0, 400, 400)), (320, 160))      # sello de agua
poner(im('P009'), 190, W // 2, 108)
g = im('P004'); g = g.crop(g.getchannel('A').getbbox()); lw = 500; g = g.resize((lw, round(g.height * lw / g.width)), Image.LANCZOS); c = Image.new('RGBA', (lw + 60, g.height + 60)); c.alpha_composite(g, (30, 30))
for r, k in ((9, 1.3), (3, 1.6)):                 # halo claro: las letras azules se leen sobre morado
    m = c.getchannel('A').filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * k))); h = Image.new('RGBA', c.size, (255, 244, 255, 0)); h.putalpha(m); F.alpha_composite(h, (W // 2 - c.width // 2, 100 - c.height // 2))
F.alpha_composite(c, (W // 2 - c.width // 2, 100 - c.height // 2)); F.convert('RGB').save(O + 'fondo.png', optimize=True)
i = im('P003'); i = i.crop(i.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox()); q = Image.new('RGBA', (max(i.size),) * 2); q.alpha_composite(i, ((q.width - i.width) // 2, 0))
b = Image.new('RGBA', (256, 256)); d = Image.new('L', (1024, 1024)); __import__('PIL.ImageDraw').ImageDraw.Draw(d).rounded_rectangle((8, 8, 1015, 1015), 200, 255); b.paste((62, 34, 100, 255), (0, 0), d.resize((256, 256), Image.LANCZOS)); q = q.resize((236, 236), Image.LANCZOS); b.alpha_composite(q, (10, 10))
b.save(O + 'icono.ico', sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
