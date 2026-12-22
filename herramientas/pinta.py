"""Escribe imagenes en texturas de PS3 (DXT1, DXT5, ARGB lineal y ARGB intercalado, con mipmaps)."""
import numpy as np, tex
from PIL import Image
F = tex.FMT
def reduce(im, w, h):
    """cambio de tamano respetando la transparencia"""
    if im.size == (w, h): return im.convert('RGBA')
    a = np.asarray(im.convert('RGBA')).astype(np.float32); al = a[..., 3:] / 255
    r = lambda x: np.stack([np.asarray(Image.fromarray(x[..., k], 'F').resize((w, h), Image.LANCZOS)) for k in range(x.shape[2])], -1)
    p = r(a[..., :3] * al); q = np.clip(r(al), 0, 1); c = np.asarray(im.convert('RGBA').resize((w, h), Image.BOX))[..., :3]
    rgb = np.where(q > 2 / 255, p / np.maximum(q, 1e-3), c); return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), q * 255]).round().astype(np.uint8), 'RGBA')
def _bl(a):
    h, w, c = a.shape; H, W = -(-h // 4) * 4, -(-w // 4) * 4; a = np.pad(a, ((0, H - h), (0, W - w), (0, 0)), 'edge')
    return a.reshape(H // 4, 4, W // 4, 4, c).transpose(0, 2, 1, 3, 4).reshape(-1, 16, c)
def _565(c): c = np.clip(c, 0, 255); q = np.round(c * [31 / 255, 63 / 255, 31 / 255]).astype(int); return q[:, 0] << 11 | q[:, 1] << 5 | q[:, 2]
def _rgb(v): r, g, b = v >> 11, v >> 5 & 63, v & 31; return np.stack([r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2], -1).astype(np.float32)
def color(B, w):
    """B (n,16,3) float, w (n,16) pesos -> (n,8) bytes, modo de 4 colores"""
    n = len(B); W = w[..., None] + 1e-4; m = (B * W).sum(1) / W.sum(1); d = B - m[:, None]
    C = np.einsum('nki,nkj,nk->nij', d, d, W[..., 0]); ax = np.linalg.eigh(C)[1][..., 2]; t = np.einsum('nki,ni->nk', d, ax); v = w > 0
    v = np.where(v.any(1, keepdims=True), v, True); lo = np.where(v, t, 1e9).min(1); hi = np.where(v, t, -1e9).max(1)
    best = np.full(n, np.inf); out = [np.zeros(n, int), np.zeros(n, int), np.zeros((n, 16), int)]; e0, e1 = m + ax * hi[:, None], m + ax * lo[:, None]
    for it in range(5):
        a, b = _565(e0), _565(e1); s = a < b; a, b = np.where(s, b, a), np.where(s, a, b); ca, cb = _rgb(a), _rgb(b)
        P = np.stack([ca, cb, (2 * ca + cb) / 3, (ca + 2 * cb) / 3], 1); E = ((B[:, :, None] - P[:, None]) ** 2).sum(-1); ig = a == b; E[ig, :, 1:] = 1e12
        k = E.argmin(-1); er = (np.take_along_axis(E, k[..., None], -1)[..., 0] * W[..., 0]).sum(1); u = er < best
        best[u] = er[u]
        for o, x in zip(out, (a, b, k)): o[u] = x[u]
        f = np.array([1, 0, 2 / 3, 1 / 3])[k]; g = 1 - f; aa, bb, ab = (W[..., 0] * f * f).sum(1), (W[..., 0] * g * g).sum(1), (W[..., 0] * f * g).sum(1)
        X, Y = (W * f[..., None] * B).sum(1), (W * g[..., None] * B).sum(1); D = aa * bb - ab * ab; ok = abs(D) > 1e-6; D = np.where(ok, D, 1)[:, None]
        e0, e1 = np.where(ok[:, None], (X * bb[:, None] - Y * ab[:, None]) / D, ca), np.where(ok[:, None], (Y * aa[:, None] - X * ab[:, None]) / D, cb)
    a, b, k = out; r = np.zeros((n, 8), np.uint8); r[:, 0], r[:, 1], r[:, 2], r[:, 3] = a & 255, a >> 8, b & 255, b >> 8
    bits = (k << (2 * np.arange(16))).sum(1)
    for q in range(4): r[:, 4 + q] = bits >> 8 * q & 255
    return r
def alfa(A):
    n = len(A); mx, mn = A.max(1).astype(int), A.min(1).astype(int); w = np.array([7, 0, 6, 5, 4, 3, 2, 1]); P = (mx[:, None] * w + mn[:, None] * (7 - w)) / 7
    k = abs(A[:, :, None].astype(float) - P[:, None]).argmin(-1); k[mx == mn] = 0; b = np.zeros(n, np.uint64)
    for q in range(16): b |= k[:, q].astype(np.uint64) << np.uint64(3 * q)
    r = np.zeros((n, 8), np.uint8); r[:, 0], r[:, 1] = mx, mn
    for q in range(6): r[:, 2 + q] = (b >> np.uint64(8 * q)) & np.uint64(255)
    return r
def dxt(im, kind):
    b = _bl(np.asarray(im.convert('RGBA'))); c = b[..., :3].astype(np.float32)
    if kind == 'DXT1': assert b[..., 3].min() == 255, 'DXT1 con transparencia'; return color(c, np.ones(b.shape[:2], np.float32)).tobytes()
    return np.hstack([alfa(b[..., 3]), color(c, b[..., 3].astype(np.float32) / 255)]).tobytes()
def orden(w, h):
    k = min(w, h).bit_length() - 1; x, y = np.arange(w), np.arange(h)
    def sp(v, s):
        r = np.zeros_like(v)
        for b in range(k): r |= ((v >> b) & 1) << (2 * b + s)
        return r | ((v >> k) << (2 * k))
    return sp(y, 1)[:, None] + sp(x, 0)[None]
def nivel(im, k):
    if k in ('DXT1', 'DXT5'): return dxt(im, k)
    a = np.asarray(im.convert('RGBA'))[..., [3, 0, 1, 2]]
    if k == 'ARGB': return a.tobytes()
    o = np.empty((a.shape[0] * a.shape[1], 4), np.uint8); o[orden(im.width, im.height)] = a; return o.tobytes()
def tam(w, h, k): return -(-w // 4) * -(-h // 4) * (8 if k == 'DXT1' else 16) if k[0] == 'D' else w * h * 4
def niveles(t):
    """[(pos, w, h)] de cada mipmap"""
    w, h, p = t['w'], t['h'], t['loc']; o = []
    for _ in range(t['mips']): o.append((p, w, h)); p += tam(w, h, F[t['fmt']]); w, h = max(1, w // 2), max(1, h // 2)
    return o
def leer(t, v, n): p, w, h = niveles(t)[n]; return tex.ps3_image(dict(t, loc=p, w=w, h=h), v)
def poner(t, v, im):
    """escribe im (se ajusta al tamano) en el bytearray v; devuelve el error medio visible"""
    k = F[t['fmt']]
    for n, (p, w, h) in enumerate(niveles(t)):
        q = reduce(im, w, h); b = nivel(q, k); assert p + len(b) <= len(v), (t, len(v)); v[p:p + len(b)] = b
        if n == 0: r = np.asarray(leer(t, bytes(v), 0)).astype(float); o = np.asarray(q).astype(float); a = o[..., 3:] / 255; e = float(abs(r[..., :3] * r[..., 3:] / 255 - o[..., :3] * a).mean() + abs(r[..., 3] - o[..., 3]).mean())
    return e
