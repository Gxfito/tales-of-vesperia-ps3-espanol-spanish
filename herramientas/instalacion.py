"""Textos que dibuja la propia PS3 (ventanas del sistema), no el juego: van a su fuente por SJISstoUTF8s (funcion 0x3f9098 del EBOOT).
Alli los huecos griegos de es_enc salen como letras griegas, asi que estos textos van sin tildes, sin enie y sin signos de apertura.
Palabras de la DE; solo se quitan esos signos y se cortan los renglones."""
import unicodedata, cortes
SISTEMA = {33892490, 33892504, 33892505, 33892509, 33892510, 33892512, 33912693, 33912711,
           33912725, 33912726, 33912727, 33912728, 33912729, 33912758, 33912759, 33912760, 33912762}
def llano(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if c not in '¿¡' and not unicodedata.combining(c)).replace('º', 'o').replace('ª', 'a')
def texto(s): return llano(cortes.cortar(s, 780, 9))
