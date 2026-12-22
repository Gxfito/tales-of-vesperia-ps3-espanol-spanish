"""Zip para publicar: output/Vesperia-PS3-Espanol-Latino-v<version>.zip"""
import zipfile, os, re
V = re.search(r"VERSION = '([^']+)'", open('parcheador/parchear.py', encoding='utf8').read())[1]
assert 'Version = "%s"' % V in open('parcheador/fuente/Parcheador.cs', encoding='utf8').read()
N = 'Vesperia-PS3-Espanol-Latino-v' + V; Z = 'output/' + N + '.zip'
with zipfile.ZipFile(Z, 'w') as z:
    for f, m in (('Parchear (Windows).exe', 0o755), ('parchear.py', 0o755), ('parche_es.dat', 0o644), ('LEEME.txt', 0o644)):
        d = open('parcheador/' + f, 'rb').read()
        if f == 'LEEME.txt': d = b'\xef\xbb\xbf' + d.replace(b'\r', b'').replace(b'\n', b'\r\n')
        i = zipfile.ZipInfo(N + '/' + f, (2026, 12, 22, 6, 0, 0)); i.create_system = 3; i.external_attr = (0o100000 | m) << 16
        i.compress_type = zipfile.ZIP_STORED if f.endswith('.dat') else zipfile.ZIP_DEFLATED; z.writestr(i, d)
with zipfile.ZipFile(Z) as z: assert z.testzip() is None; print(Z, os.path.getsize(Z) / 1e6, 'MB', z.namelist())
