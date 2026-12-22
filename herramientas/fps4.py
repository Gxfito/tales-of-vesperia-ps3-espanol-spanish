import struct, sys
def fps4(path):
    f = open(path, 'rb'); h = f.read(0x1c)
    assert h[:4] == b'FPS4'
    cnt, hsz, start, esz, mask = struct.unpack('>IIIHH', h[4:0x14])
    mult = 0x80 if h[0x16] == 0xff else 1  # DE uses sector-scaled offsets
    out = []
    f.seek(hsz)
    for i in range(cnt):
        e = f.read(esz)
        off, pad, size = struct.unpack('>III', e[:12])
        name = e[12:44].split(b'\0')[0].decode('ascii', 'replace')
        if name: out.append((name, off * mult, size))
    return out
if __name__ == '__main__':
    for n, o, s in fps4(sys.argv[1]): print(n, o, s)
