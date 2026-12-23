"""Reune trabajo/delta, los subtitulos de los skits y el EBOOT firmado del zip del usuario en parcheador/parche_es.dat"""
import sys, os, struct, zipfile, hashlib, glob; sys.path[:0] = ['tools', 'parcheador']
import parchear as P
O = 'output/es/PS3_GAME/USRDIR/'; Z = zipfile.ZipFile(glob.glob('output/*(BLJS10053).zip')[0]); eb = Z.read('PS3_GAME/USRDIR/EBOOT.BIN'); assert eb[:4] == b'SCE\0'
S = b''; n = 0
with open(O + 'chat.svo', 'rb') as f:
    for nm, a, s in P.indice(f)[1]:
        if nm.startswith('VC'): f.seek(a); d = P.subtitulos(P.Tlzc(f.read(s)))[5]; S += nm.encode().ljust(16, b'\0') + struct.pack('<I', len(d)) + d; n += 1
L = ['delta ' + open('trabajo/delta/%s.inf' % x).read() for x in ('UI.svo', 'btl.svo', 'chara.svo', 'effect.svo', 'scenario.dat', 'string.svo')] + ['skits chat.svo', 'entero EBOOT.BIN %d %s' % (len(eb), hashlib.md5(eb).hexdigest())]
with zipfile.ZipFile('parcheador/parche_es.dat', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    def w(a, b): i = zipfile.ZipInfo(a, (2026, 12, 22, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, b)
    w('lista.txt', '\n'.join(L)); w('skits.bin', struct.pack('<I', n) + S); w('EBOOT.BIN', eb)
    for x in L[:6]:
        x = x.split()[1]
        for e in ('.ops', '.dat'): w(x + e, open('trabajo/delta/' + x + e, 'rb').read())
print(n, 'skits', len(S), 'parche', os.path.getsize('parcheador/parche_es.dat') / 1e6, 'MB'); print('\n'.join(L))
