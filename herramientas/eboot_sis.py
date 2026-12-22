"""Tildes en las ventanas de la propia PS3 (lista de partidas, avisos).
La funcion 0x3f9098 pasa el texto del juego a UTF-8; alli nuestros huecos griegos salen como letras griegas.
Se cambia 1 instruccion (0x3f90f0) por un salto a un trozo nuevo que cambia cada letra griega (CE/CF xx) por la espanola (C2/C3 xx).
Las dos ocupan 2 bytes, asi que el largo no cambia. El trozo va en el relleno a cero que sigue al segmento de codigo, que se alarga.
  python -B tools/eboot_sis.py   -> output/es/PS3_GAME/USRDIR/EBOOT.BIN y EBOOT.elf"""
import struct, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import es_enc as E
BASE = 0x10000; FIN = 0x874DC8; GANCHO = 0x3F90F0; TABLA = 0x874E00; COD = 0x874F00; NFIN = 0x874F80
def tabla():
    t = bytearray(256)
    for c, h in E.MAPA.items():
        g, l = h.decode('cp932').encode('utf8'), c.encode('utf8'); assert len(g) == len(l) == 2 and g[0] in (0xCE, 0xCF)
        i = ((g[0] & 1) << 6 | g[1] & 63) * 2; assert t[i:i+2] == b'\0\0'; t[i:i+2] = l
    return bytes(t)
def codigo():
    D = lambda op, a, b, i: op << 26 | a << 21 | b << 16 | i & 0xFFFF
    X = lambda a, b, c, xo: 31 << 26 | a << 21 | b << 16 | c << 11 | xo << 1
    c = []; et = {}; sal = []
    def bc(bo, bi, e): sal.append((len(c), e)); c.append(16 << 26 | bo << 21 | bi << 16)
    c += [X(28, 9, 28, 444), X(10, 28, 0, 266), D(15, 7, 0, TABLA >> 16), D(24, 7, 7, TABLA)]      # mr r9,r28; add r10,r28,r0; lis/ori r7
    et['otra'] = len(c); c.append(X(7 << 2, 9, 10, 32)); bc(4, 28, 'fin')                         # cmplw cr7,r9,r10; bge cr7
    c.append(D(34, 8, 9, 0)); c.append(D(11, 7 << 2, 8, 0xCE)); bc(12, 28, 'uno')                  # lbz r8,0(r9); cmpwi; blt
    c.append(D(11, 7 << 2, 8, 0xCF)); bc(12, 29, 'uno')                                            # cmpwi; bgt
    c += [D(34, 11, 9, 1), 21 << 26 | 8 << 21 | 8 << 16 | 7 << 11 | 24 << 6 | 24 << 1,             # lbz r11,1(r9); rlwinm r8,r8,7,24,24
          21 << 26 | 11 << 21 | 11 << 16 | 1 << 11 | 25 << 6 | 30 << 1, X(8, 8, 11, 444),          # rlwinm r11,r11,1,25,30; or r8,r8,r11
          X(11, 7, 8, 279), D(11, 7 << 2, 11, 0)]; bc(12, 30, 'uno')                               # lhzx r11,r7,r8; cmpwi; beq
    c += [D(44, 11, 9, 0), D(14, 9, 9, 1)]                                                         # sth r11,0(r9); addi r9,r9,1
    et['uno'] = len(c); c.append(D(14, 9, 9, 1)); q = len(c); c.append(18 << 26 | (et['otra'] - q) * 4 & 0x3FFFFFC)
    et['fin'] = len(c); c.append(X(28, 28, 0, 266)); q = COD + 4 * len(c); c.append(18 << 26 | (GANCHO + 4 - q) & 0x3FFFFFC)
    for k, e in sal: c[k] |= (et[e] - k) * 4 & 0xFFFC
    return struct.pack('>%dI' % len(c), *c)
def parchar(b):
    b = bytearray(b); k = codigo(); assert COD + len(k) <= NFIN
    assert struct.unpack_from('>I', b, GANCHO - BASE)[0] == 0x7F9C0214 and not any(b[FIN - BASE:0x870000])
    ph, = struct.unpack_from('>Q', b, 32); assert struct.unpack_from('>QQ', b, ph + 32) == (FIN - BASE,) * 2 and struct.unpack_from('>I', b, ph + 4)[0] & 1
    struct.pack_into('>QQ', b, ph + 32, NFIN - BASE, NFIN - BASE)
    struct.pack_into('>I', b, GANCHO - BASE, 18 << 26 | (COD - GANCHO) & 0x3FFFFFC)
    b[TABLA - BASE:TABLA - BASE + 256] = tabla(); b[COD - BASE:COD - BASE + len(k)] = k
    return bytes(b)
if __name__ == '__main__':
    U = 'output/es/PS3_GAME/USRDIR/'; o = 'trabajo/eboot/ES_v1.elf'
    if not os.path.exists(o): open(o, 'wb').write(open(U + 'EBOOT.BIN', 'rb').read())      # base: anchos ya puestos
    r = parchar(open(o, 'rb').read())
    for n in ('EBOOT.BIN', 'EBOOT.elf'): open(U + n, 'wb').write(r)
