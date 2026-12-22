"""Build the English-voiced PS3 chat.svo and stream/VOCHT.nub from the ported skits.

  python build_chat.py chat ORIG_chat.svo PORTED_DAT_DIR OUT_chat.svo
      FPS4 rebuild (same header/order/name string, files padded to 0x800); every VC####J.DAT
      found in PORTED_DAT_DIR replaces the original. Without replacements it is byte-identical.
  python build_chat.py vocht ORIG_VOCHT.nub MAP_CSV IS14_DIR OUT_VOCHT.nub
      Replaces each skit's VOCHT entry (skit_final_map.csv vocht_idx) with the English IS14
      stream written by skit_port.py (IS14_DIR/VC####.is14 = u32 BE samples + frames).
      Header and entry headers keep their layout; data stays contiguous in entry order.
"""
import os, sys, csv, struct

def build_chat(src, ported, dst):
    f = open(src, 'rb')
    head = f.read(0x1C)
    cnt, hs, start, esz = struct.unpack_from('>IIIH', head, 4)
    f.seek(0); pre = bytearray(f.read(start))
    replaced = 0
    with open(dst, 'wb') as out:
        out.write(b'\0' * start); pos = start
        for i in range(cnt - 1):
            e = pre[hs + i * esz:hs + (i + 1) * esz]
            off, pad, size = struct.unpack_from('>III', e)
            name = bytes(e[12:44]).split(b'\0')[0].decode()
            p = os.path.join(ported, name) if ported else None
            if p and os.path.exists(p):
                data = open(p, 'rb').read(); replaced += 1
            else:
                f.seek(off); data = f.read(size)
            padded = -(-len(data) // 0x800) * 0x800
            struct.pack_into('>III', pre, hs + i * esz, pos, padded, len(data))
            out.write(data + b'\0' * (padded - len(data))); pos += padded
        struct.pack_into('>I', pre, hs + (cnt - 1) * esz, pos)
        out.seek(0); out.write(pre)
    print(f'{dst}: {cnt - 1} files, {replaced} replaced, {pos} bytes')

def build_vocht(src, mapcsv, is14dir, dst):
    d = open(src, 'rb').read()
    assert d[:4] == b'\x00\x02\x01\x00'
    cnt, so, ss, tb = struct.unpack_from('>4I', d, 0x0C)
    head = bytearray(d[:so])
    offs = struct.unpack_from(f'>{cnt}I', d, tb)
    repl = {}
    for r in csv.DictReader(open(mapcsv)):
        b = open(os.path.join(is14dir, r['skit'] + '.is14'), 'rb').read()
        repl[int(r['vocht_idx'])] = (struct.unpack_from('>I', b)[0], b[4:])
    datas = []
    order = sorted(range(cnt), key=lambda i: struct.unpack_from('>I', d, offs[i] + 0x18)[0])
    assert order == list(range(cnt)), 'entries not stored in index order'
    pos = 0
    for i in range(cnt):
        e = offs[i]
        assert head[e:e + 4] == b'is14' and head[e + 0xBC:e + 0xC0] == b'BNSF'
        size, soff = struct.unpack_from('>II', head, e + 0x14)
        if i in repl:
            ns, data = repl[i]
            struct.pack_into('>I', head, e + 0x14, len(data))
            struct.pack_into('>I', head, e + 0xC0, len(data) + 0x28)
            struct.pack_into('>I', head, e + 0xD8, ns)
            struct.pack_into('>I', head, e + 0xE8, len(data))
        else:
            data = d[so + soff:so + soff + size]
        struct.pack_into('>I', head, e + 0x18, pos)
        datas.append(data); pos += len(data)
    struct.pack_into('>I', head, 0x14, pos)
    with open(dst, 'wb') as out:
        out.write(head)
        for x in datas: out.write(x)
    print(f'{dst}: {cnt} entries, {len(repl)} replaced, stream {pos} bytes, total {so + pos}')

if __name__ == '__main__':
    if sys.argv[1] == 'chat': build_chat(sys.argv[2], sys.argv[3] if sys.argv[3] != '-' else None, sys.argv[4])
    elif sys.argv[1] == 'vocht': build_vocht(*sys.argv[2:6])
