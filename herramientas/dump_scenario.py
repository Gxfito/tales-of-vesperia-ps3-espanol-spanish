"""Vuelca los dialogos de scenario.dat a JSON.  python dump_scenario.py scenario.dat ps3|pc salida.json"""
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenario as S

def work(a):
    i, raw, pc = a
    if raw is None: return i, None
    enc = 'utf-8' if pc else 'cp932'
    t = S.decompress(raw)
    return i, [[v1, v2] + [s.decode(enc, 'backslashreplace') for s in st] for _, _, v1, v2, _, st in S.dialogs(t, pc)]

if __name__ == '__main__':
    src, kind, dst = sys.argv[1:4]
    es = S.entries(open(src, 'rb').read())
    with ProcessPoolExecutor() as ex:
        r = dict(ex.map(work, ((i, x, kind == 'pc') for i, x in enumerate(es)), chunksize=8))
    json.dump(r, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    ok = [v for v in r.values() if v is not None]
    print(src[-30:], 'scripts', len(ok), 'con dialogo', sum(1 for v in ok if v), 'lineas', sum(map(len, ok)))
