"""Monta la prueba en espanol sobre la version japonesa original. Escribe solo en output/."""
import sys, os, struct, json, re, shutil, collections
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenario as S, stringdic as D, fps4, tex, fuente_es as F, es_enc as E
G = "G:/PS3 ROMS/Tales of Vesperia BLJS/"
J = G + "テイルズ オブ ヴェスペリア [BLJS10053]/PS3_GAME/USRDIR/"
P = G + "Tales of Vesperia BLJS10053 English Patched/PS3_GAME/USRDIR/"
DE = "C:/Steam/steamapps/common/Tales of Vesperia Definitive Edition/Data64/"
OUT = "output/prueba/PS3_GAME/USRDIR/"
RANGO = range(545, 625)
COD = re.compile(rb'[\x01-\x08\x0b\x0e-\x1f]\([A-Za-z0-9_]*\)')
FMT = re.compile(rb'%[-+0-9.]*[a-zA-Z%]')

def compress(data):
    """compto tipo 1: LZSS, ventana 0x1000, longitud 3-18, con el diccionario inicial."""
    pre = S._DICT[0xFEE:] + S._DICT[:0xFEE]; b = pre + data; n = len(b); tab = {}
    def add(i):
        k = b[i:i+3]; l = tab.get(k)
        if l is None: tab[k] = [i]
        else:
            l.append(i)
            if len(l) > 96: del l[:48]
    for i in range(0x1000 - 2): add(i)
    i = 0x1000; out = bytearray(); done = i - 2
    def best(i):
        bl = 0; bd = 0; m = min(18, n - i)
        if m < 3: return 0, 0
        for j in reversed(tab.get(b[i:i+3], ())):
            if i - j > 0xFFF: break
            if bl and b[j+bl:j+bl+1] != b[i+bl:i+bl+1]: continue
            l = 3
            while l < m and b[j+l] == b[i+l]: l += 1
            if l > bl:
                bl, bd = l, j
                if l == m: break
        return bl, bd
    while i < n:
        fp = len(out); out.append(0); fl = 0
        for k in range(8):
            if i >= n: break
            while done < i: add(done); done += 1
            l, j = best(i)
            if 3 <= l < 18 and i + 1 < n:
                add(i); done = i + 1
                if best(i + 1)[0] > l: l = 0
            if l >= 3:
                off = (0xFEE + j - 0x1000) & 0xFFF
                out += bytes((off & 255, (off >> 4) & 0xF0 | l - 3)); i += l
            else: fl |= 1 << k; out.append(b[i]); i += 1
        out[fp] = fl
    r = b'\x01' + struct.pack('<II', len(out), len(data)) + bytes(out)
    assert S.decompress(r) == data
    return r

def escena(a):
    i, raw, es, en, codigos = a
    t = bytearray(S.decompress(raw)); rec = S.dialogs(bytes(t), False)
    if len(rec) != len(es) or [[x[2], x[3]] for x in rec] != [x[:2] for x in es]: return i, None, 0, 0, 'no coincide'
    ts, = struct.unpack_from('>I', t, 0xC); u0 = len(t); vis = {}; fb = 0
    if ts + struct.unpack_from('>I', t, 0x18)[0] != len(t): return i, None, 0, 0, 'cabecera distinta'
    def ptr(s):
        if s not in vis: vis[s] = len(t) - ts; t.extend(s + b'\0')
        return vis[s]
    for k, x in enumerate(rec):
        nom, txt = E.encode(es[k][4]), E.encode(es[k][5])
        if (x[5][1] and not txt) or any(c not in codigos for c in COD.findall(txt)):
            fb += 1; txt = en[k][3].encode('cp932') if en and len(en) == len(es) else x[5][1]
        a, b = ptr(nom), ptr(txt); struct.pack_into('>4I', t, ts + x[1] + 8, a, b, a, b)
    t.extend(b'\0' * (-len(t) % 4)); struct.pack_into('>I', t, 0x18, len(t) - ts)
    return i, compress(bytes(t)), u0, len(t), fb

def main():
    os.makedirs(OUT, exist_ok=True)
    # --- diccionario
    def dic(p):
        n, o, s = next(x for x in fps4.fps4(p + 'string.svo') if x[0] == 'STRING_DIC.SO')
        r = open(p + 'string.svo', 'rb').read(); return r, o, s, r[o:o+s]
    svo, o, sz, dj = dic(J); lj, lp = D.load(dj), D.load(dic(P)[3])
    es = {g: b for g, a, b, *_ in D.load(open(DE + 'language/string_dic_ESN.so', 'rb').read()) if b}
    codigos = set(COD.findall(dj)) | set(COD.findall(dic(P)[3]))
    assert [x[0] for x in lj] == [x[0] for x in lp]
    ts, = struct.unpack_from('>I', dj, 0xC); d = bytearray(dj[:ts]); txt = bytearray(0x20); vis = {b'': 0}; c = collections.Counter(); raros = []
    for a, b in zip(lj, lp):
        if a[1] is None: c['sin texto'] += 1; continue
        s = None
        if a[0] in es:
            try: s = E.encode(es[a[0]].decode('utf8')).replace(b'\x06(RBS)', b'\x06(RBU)').replace(b'\x06(RBX)', b'\x06(RBL)')  # botones de la DE -> PS3 (segun el parche ingles)
            except UnicodeError: c['no codificable'] += 1
            if s and a[1] and FMT.findall(s) != FMT.findall(a[1]): c['formato %'] += 1; print('  %', a[0], FMT.findall(s), s); s = None
            if s is not None and any(q not in codigos for q in COD.findall(s)): raros.append(a[0]); s = None
        if s is not None and a[1]: c['espanol'] += 1
        else: s = b[1] if a[1] else a[1]; c['ingles/original' if a[1] else 'vacio'] += 1
        if s not in vis: vis[s] = len(txt); txt += s + b'\0'
        for q in a[3:5]:
            if q: struct.pack_into('>I', d, q, vis[s])
    print('diccionario', dict(c), 'codigos raros en', raros, 'texto', len(txt), 'de', len(dj) - ts)
    assert len(txt) <= len(dj) - ts
    struct.pack_into('>I', d, 0x18, len(dj) - ts); nd = bytes(d + txt.ljust(len(dj) - ts, b'\0'))
    open(OUT + 'string.svo', 'wb').write(svo[:o] + nd + svo[o+sz:])
    # --- escenas
    sc = bytearray(open(J + 'scenario.dat', 'rb').read()); ent = S.entries(sc); esn, eng = (json.load(open(f'trabajo/sc_{x}.json', encoding='utf8')) for x in ('ESN', 'ps3'))
    codigos |= {m for v in eng.values() for x in v or [] for m in COD.findall(x[3].encode('cp932', 'replace'))}
    job = [(i, bytes(ent[i]), esn[str(i)], eng.get(str(i)), codigos) for i in RANGO if ent[i] and esn.get(str(i))]
    fo, = struct.unpack_from('>I', sc, 0x14); n = 0
    with Pool(6) as pool:
        for i, r, u0, u1, info in pool.imap(escena, job):
            if r is None: print('  escena', i, 'sin tocar:', info); continue
            sc.extend(b'\0' * (-(len(sc) - fo) % 16)); struct.pack_into('>3I', sc, 0x20 + i*32, len(sc) - fo, len(r), u1); sc += r; n += 1
            if info: print('  escena', i, info, 'lineas en ingles')
    sc.extend(b'\0' * (-len(sc) % 0x800)); struct.pack_into('>I', sc, 8, len(sc)); open(OUT + 'scenario.dat', 'wb').write(sc); print('escenas en espanol', n, 'de', len(job))
    # --- ejecutable: anchos y orden de fuentes del parche ingles + letras espanolas
    j, p = open('trabajo/eboot/JP.elf', 'rb').read(), open('trabajo/eboot/EBOOT.elf', 'rb').read()
    open(OUT + 'EBOOT.BIN', 'wb').write(F.anchos(j[:0x720860] + p[0x720860:0x739F40] + j[0x739F40:]))
    # --- fuentes
    shutil.copyfile(J + 'UI.svo', OUT + 'UI.svo'); ix, ip = tex.svo_index(J + 'UI.svo'), tex.svo_index(P + 'UI.svo'); off = {a: (b, c) for a, b, c in fps4.fps4(J + 'UI.svo')}
    with open(OUT + 'UI.svo', 'r+b') as f:
        for k in ['%02d' % z for z in (0,1,2,3,4,5,10,11,12,13,14,15)]:
            nm = 'FONTTEX' + k; v = F.parchear(tex.txm(tex.svo_read(P + 'UI.svo', nm + '.TXM', ip))[0], tex.svo_read(P + 'UI.svo', nm + '.TXV', ip))
            assert len(v) == off[nm + '.TXV'][1]; f.seek(off[nm + '.TXV'][0]); f.write(v)
if __name__ == '__main__': main()
