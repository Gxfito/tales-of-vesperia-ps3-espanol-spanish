"""TLZC (Namco Tales) decompressor. Type 2 = zlib, type 4 = LZMA in 0x10000 blocks."""
import lzma, struct, sys, zlib

BLOCK = 0x10000

def decompress(data, limit=None):
    assert data[:4] == b'TLZC', 'not TLZC'
    typ = data[5]
    csize, dsize = struct.unpack_from('<II', data, 8)
    if typ == 2:
        return zlib.decompress(data[0x18:csize])
    if typ == 4:
        props = data[0x18:0x1D]
        nblk = -(-dsize // BLOCK)
        sizes = struct.unpack_from(f'<{nblk}H', data, 0x1D)
        pos = 0x1D + 2 * nblk
        lc = props[0] % 9; lp = (props[0] // 9) % 5; pb = props[0] // 45
        dict_size, = struct.unpack_from('<I', props, 1)
        out = bytearray()
        for i, s in enumerate(sizes):
            if limit is not None and len(out) >= limit: break
            want = min(BLOCK, dsize - len(out))
            if s == 0:                      # stored block
                out += data[pos:pos + want]; pos += want; continue
            d = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[{'id': lzma.FILTER_LZMA1, 'lc': lc, 'lp': lp, 'pb': pb, 'dict_size': dict_size}])
            chunk = d.decompress(data[pos:pos + s], max_length=want)
            if len(chunk) != want:
                raise ValueError(f'block {i}: got {len(chunk)} want {want}')
            out += chunk; pos += s
        return bytes(out)
    raise ValueError(f'unknown TLZC type {typ}')

if __name__ == '__main__':
    src, dst = sys.argv[1:3]
    open(dst, 'wb').write(decompress(open(src, 'rb').read()))
