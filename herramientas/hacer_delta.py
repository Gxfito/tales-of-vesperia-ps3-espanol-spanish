"""Diferencias entre un archivo japones original y el espanol: lista de (origen, largo) o datos nuevos.
ops: u32 n, luego n x (u64 origen | 2^64-1 = datos nuevos, u64 largo); los datos nuevos van seguidos aparte."""
import sys, os, struct, hashlib, mmap, numpy as np, lzma, zlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
R = 'G:/PS3 ROMS/Tales of Vesperia BLJS/Backup version japonesa original/PS3_GAME/USRDIR/'; O = 'output/es/PS3_GAME/USRDIR/'; W = 32; NUEVO = 2**64 - 1
K = [np.uint64(x) for x in (0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9, 0xD6E8FEB86659FD93)]
def ent(m):
    n, hs, st, es = struct.unpack_from('>IIIH', m, 4); return [(m[hs+i*es+12:hs+i*es+44].split(b'\0')[0], *struct.unpack_from('>III', m, hs+i*es)) for i in range(n - 1)], st
def firmas(b, paso):
    n = len(b) - W + 1
    if n <= 0: return np.zeros(0, 'u8')
    if paso == W: w = np.frombuffer(b, '<u8', len(b) // W * 4).reshape(-1, 4); return sum((w[:, k] * K[k] for k in range(1, 4)), w[:, 0] * K[0])
    q = np.zeros(len(b) - 7, 'u8')
    for s in range(8): c = np.frombuffer(b, '<u8', (len(b) - s) // 8, s); q[s::8][:len(c)] = c
    return q[:n] * K[0] + q[8:8+n] * K[1] + q[16:16+n] * K[2] + q[24:24+n] * K[3]
def dif(a, b, base):
    """ops para b a partir de a (que empieza en base)"""
    if a == b: return [(base, len(b))], []
    if len(b) < W or len(a) < W: return [(NUEVO, len(b))], [b]
    fa = firmas(a, W); fb = firmas(b, 1); orden = np.argsort(fa, kind='stable'); fs = fa[orden]
    j = np.minimum(np.searchsorted(fs, fb), len(fs) - 1); hit = np.flatnonzero(fs[j] == fb); org = orden[j[hit]] * W
    A, B = np.frombuffer(a, 'u1'), np.frombuffer(b, 'u1'); ops = []; dat = []; p = 0; k = 0; prev = None
    def igual(x, y):
        t = 0
        while x + t < len(a) and y + t < len(b):
            c = min(65536 if t else 256, len(a) - x - t, len(b) - y - t); d = np.flatnonzero(A[x+t:x+t+c] != B[y+t:y+t+c])
            if len(d): return t + int(d[0])
            t += c
        return t
    while k < len(hit):
        y, x = int(hit[k]), int(org[k])
        if prev is not None and 0 <= prev + y < len(a) and igual(prev + y, y) >= W: x = prev + y      # mismo desplazamiento que antes
        l = igual(x, y); r = 0
        while y - r > p and x - r > 0 and a[x-r-1] == b[y-r-1]: r += 1
        x -= r; y -= r; l += r
        if l < W: k += 1; continue
        if y > p: ops.append((NUEVO, y - p)); dat.append(b[p:y])
        ops.append((base + x, l)); prev = x - y; p = y + l; k = int(np.searchsorted(hit, p))
    if p < len(b): ops.append((NUEVO, len(b) - p)); dat.append(b[p:])
    return ops, dat
def archivo(n):
    t = time.time(); fa, fb = open(R + n, 'rb'), open(O + n, 'rb'); a = mmap.mmap(fa.fileno(), 0, access=1); b = mmap.mmap(fb.fileno(), 0, access=1); ops = []; dat = []
    def mas(x):
        ops.extend(x[0]); dat.extend(x[1])
    if a[:4] == b'FPS4' and len(a) > 5e6:
        ea, sa = ent(a); eb, sb = ent(b); ma = {x[0]: x for x in ea}; mas(dif(a[:sa], b[:sb], 0)); p = sb
        for nm, o, pad, sz in eb:
            assert o >= p
            if o > p: ops.append((NUEVO, o - p)); dat.append(b[p:o])
            x = ma.get(nm); mas(dif(a[x[1]:x[1] + x[2]], b[o:o+pad], x[1]) if x else ([(NUEVO, pad)], [b[o:o+pad]])); p = o + pad
        if p < len(b): ops.append((NUEVO, len(b) - p)); dat.append(b[p:])
    else: mas(dif(a[:], b[:], 0))
    u = []
    for o, l in ops:                      # junta trozos seguidos
        if u and (o == NUEVO == u[-1][0] or o != NUEVO and u[-1][0] != NUEVO and u[-1][0] + u[-1][1] == o): u[-1][1] += l
        else: u.append([o, l])
    d = b''.join(dat); assert sum(l for _, l in u) == len(b)
    h = lambda m: hashlib.md5(m).hexdigest()
    open('trabajo/delta/' + n + '.ops', 'wb').write(struct.pack('<I', len(u)) + b''.join(struct.pack('<QQ', *x) for x in u)); open('trabajo/delta/' + n + '.dat', 'wb').write(d)
    open('trabajo/delta/' + n + '.inf', 'w').write(f'{n} {len(a)} {h(a)} {len(b)} {h(b)}'); print(n, 'ops', len(u), 'nuevos', len(d), 'deflate', len(zlib.compress(d[:20_000_000], 6)), 'de', min(len(d), 20_000_000), round(time.time() - t), 's', flush=True)
if __name__ == '__main__': archivo(sys.argv[1])
