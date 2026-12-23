"""Zip para publicar: output/Vesperia-PS3-Espanol-Latino-v<version>.zip"""
import zipfile, os, re
A = 'parcheador/avalonia/'; V = re.search(r'<Version>(\d+\.\d+)', open(A + 'Parchear.csproj', encoding='utf8').read())[1]
N = 'Vesperia-PS3-Espanol-Latino-v' + V; Z = 'output/' + N + '.zip'
with zipfile.ZipFile(Z, 'w') as z:
    for o, f, m in ((A + 'bin/win-x64/Parchear.exe', 'Parchear (Windows).exe', 0o755), (A + 'bin/linux-x64/Parchear', 'Parchear (Linux)', 0o755), ('parcheador/parche_es.dat', 'parche_es.dat', 0o644), ('parcheador/LEEME.txt', 'LEEME.txt', 0o644)):
        d = open(o, 'rb').read()
        if f == 'LEEME.txt': d = b'\xef\xbb\xbf' + d.replace(b'\r', b'').replace(b'\n', b'\r\n')
        i = zipfile.ZipInfo(N + '/' + f, (2026, 12, 22, 23, 0, 0)); i.create_system = 3; i.external_attr = (0o100000 | m) << 16      # Linux: permiso de ejecutar
        i.compress_type = zipfile.ZIP_STORED if f.endswith('.dat') else zipfile.ZIP_DEFLATED; z.writestr(i, d)
with zipfile.ZipFile(Z) as z: assert z.testzip() is None; print(Z, os.path.getsize(Z) / 1e6, 'MB', z.namelist())
