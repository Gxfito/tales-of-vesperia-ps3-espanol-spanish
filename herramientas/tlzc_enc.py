"""TLZC type 4 (PS3 Tales of Vesperia) compressor.

Each 0x10000 block is an independent raw LZMA1 stream (lc=3 lp=0 pb=2 dict=0x10000) WITHOUT
end-of-stream marker, like the original files. Python's lzma module always writes the marker,
so this uses liblzma's LZMA1EXT filter (liblzma >= 5.4, from Git for Windows) through ctypes,
with the uncompressed size given so no marker is written. A block whose compressed size does
not fit in 16 bits (or would not shrink) is stored raw (size 0), as the format allows.
"""
import ctypes, os, struct, lzma

BLOCK = 0x10000
PROPS = bytes([0x5D]) + struct.pack('<I', 0x10000)
_DLL = os.environ.get('LIBLZMA', r'C:\Program Files\Git\ucrt64\bin\liblzma-5.dll')
_lib = ctypes.CDLL(_DLL)
LZMA_FILTER_LZMA1EXT = 0x4000000000000002
LZMA_VLI_UNKNOWN = 0xFFFFFFFFFFFFFFFF

class OptLZMA(ctypes.Structure):
    _fields_ = [('dict_size', ctypes.c_uint32), ('preset_dict', ctypes.c_void_p), ('preset_dict_size', ctypes.c_uint32),
                ('lc', ctypes.c_uint32), ('lp', ctypes.c_uint32), ('pb', ctypes.c_uint32), ('mode', ctypes.c_int),
                ('nice_len', ctypes.c_uint32), ('mf', ctypes.c_int), ('depth', ctypes.c_uint32),
                ('ext_flags', ctypes.c_uint32), ('ext_size_low', ctypes.c_uint32), ('ext_size_high', ctypes.c_uint32),
                ('reserved_int4', ctypes.c_uint32), ('reserved_enum1', ctypes.c_int), ('reserved_enum2', ctypes.c_int),
                ('reserved_enum3', ctypes.c_int), ('reserved_enum4', ctypes.c_int),
                ('reserved_ptr1', ctypes.c_void_p), ('reserved_ptr2', ctypes.c_void_p)]

class Filter(ctypes.Structure):
    _fields_ = [('id', ctypes.c_uint64), ('options', ctypes.c_void_p)]

_lib.lzma_lzma_preset.argtypes = [ctypes.POINTER(OptLZMA), ctypes.c_uint32]
_lib.lzma_raw_buffer_encode.argtypes = [ctypes.POINTER(Filter), ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t,
                                        ctypes.c_char_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_size_t]
_lib.lzma_raw_buffer_encode.restype = ctypes.c_int

def lzma1_block(data, preset=9):
    opt = OptLZMA()
    if _lib.lzma_lzma_preset(ctypes.byref(opt), preset): raise RuntimeError('preset')
    opt.dict_size = 0x10000; opt.lc, opt.lp, opt.pb = 3, 0, 2
    opt.ext_flags = 0; opt.ext_size_low = len(data); opt.ext_size_high = 0
    filters = (Filter * 2)(Filter(LZMA_FILTER_LZMA1EXT, ctypes.cast(ctypes.pointer(opt), ctypes.c_void_p)), Filter(LZMA_VLI_UNKNOWN, None))
    cap = len(data) + len(data) // 2 + 1024
    out = ctypes.create_string_buffer(cap); pos = ctypes.c_size_t(0)
    r = _lib.lzma_raw_buffer_encode(filters, None, data, len(data), out, ctypes.byref(pos), cap)
    if r != 0: raise RuntimeError(f'lzma_raw_buffer_encode error {r}')
    return out.raw[:pos.value]

def compress(data, byte4=1):
    blocks, sizes = [], []
    for o in range(0, len(data), BLOCK):
        raw = data[o:o + BLOCK]
        c = lzma1_block(raw)
        if len(c) >= min(len(raw), 0x10000):
            blocks.append(raw); sizes.append(0)
        else:
            blocks.append(c); sizes.append(len(c))
    body = PROPS + struct.pack(f'<{len(sizes)}H', *sizes) + b''.join(blocks)
    total = 0x18 + len(body)
    return b'TLZC' + bytes([byte4, 4, 0, 0]) + struct.pack('<II', total, len(data)) + b'\0' * 8 + body

def recompress(orig, old, new):
    """TLZC tipo 4 de new, reutilizando los bloques comprimidos de orig (= old) que no cambian."""
    assert orig[:4] == b'TLZC' and orig[5] == 4
    n = -(-len(old) // BLOCK); sz = struct.unpack_from(f'<{n}H', orig, 0x18 + 5); p = 0x18 + 5 + 2*n; B = []
    for i, s in enumerate(sz):
        l = s or len(old[i*BLOCK:(i+1)*BLOCK]); B.append(orig[p:p+l]); p += l
    blocks, sizes = [], []
    for i in range(-(-len(new) // BLOCK)):
        raw = new[i*BLOCK:(i+1)*BLOCK]
        if i < n and raw == old[i*BLOCK:(i+1)*BLOCK]: c, s = B[i], sz[i]
        else:
            c = lzma1_block(raw); s = len(c)
            if s >= min(len(raw), 0x10000): c, s = raw, 0
        blocks.append(c); sizes.append(s)
    body = orig[0x18:0x1D] + struct.pack(f'<{len(sizes)}H', *sizes) + b''.join(blocks)
    return orig[:8] + struct.pack('<II', 0x18 + len(body), len(new)) + orig[16:24] + body

def check_block(c, n):
    """True if c decodes to exactly n bytes and has no end marker."""
    f = [{'id': lzma.FILTER_LZMA1, 'lc': 3, 'lp': 0, 'pb': 2, 'dict_size': 0x10000}]
    d = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=f)
    out = d.decompress(c, max_length=n)
    return len(out) == n and not d.eof
