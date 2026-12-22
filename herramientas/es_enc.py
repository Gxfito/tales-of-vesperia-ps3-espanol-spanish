"""Codificacion del espanol para PS3: ASCII + huecos griegos de Shift-JIS que ningun texto usa."""
import re
LETRAS = 'áéíóúüñÁÉÍÓÚÜÑ¿¡ºª'
# minusculas y mayusculas griegas sin uso (se comprueba en build_prueba.py); alfa y beta se respetan
HUECOS = [bytes((0x83, b)) for b in (0xC1,0xC2,0xC3,0xC4,0xC5,0xC6,0xC8,0xC9,0xCB,0xCC,0xCD,0xCF,0xD1,0xD2,0xD3,0xD4,0xD5,0xD6)]
MAPA = dict(zip(LETRAS, HUECOS))
OTROS = {'\xa0':' ','«':'“','»':'”','®':'(R)','à':'a','è':'e','ô':'o','ï':'i','î':'i','ö':'o','ß':'ss'}
def celda(b): return (b[0] - 0x81) * 0xC0 + b[1] - 0x40
def encode(s):
    out = bytearray()
    for c in s:
        if c in MAPA: out += MAPA[c]
        else: out += OTROS.get(c, c).encode('cp932')
    return bytes(out)
def base(c): return {'¿':'?','¡':'!','º':'o','ª':'a'}.get(c) or __import__('unicodedata').normalize('NFD', c)[0]
def celda_ascii(c): return celda({'?':'？','!':'！'}.get(c, chr(ord(c) + 0xFEE0)).encode('cp932'))
