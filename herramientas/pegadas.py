"""Palabras pegadas (y dos restos de edicion) de la traduccion oficial de la DE: (como viene, corregido).
Buscadas con trabajo/peg*.py en todos los textos que usa PS3. OJO: "<mini>ISI" no es texto pegado, es el codigo del retrato."""
CAMBIOS = [
 ('y asus camaradas', 'y a sus camaradas'), ('YuriyFlynn', 'Yuri y Flynn'), ('deFlynn', 'de Flynn'), ('caballeroFlynny', 'caballero Flynn y'),
 ('gremionavegante', 'gremio navegante'), ('lluviafrenan', 'lluvia frenan'), ('resistemucho', 'resiste mucho'), ('navegarcuando', 'navegar cuando'),
 ('cabellonegro', 'cabello negro'), ('gremiosy', 'gremios y'), ('seráel', 'será el'), ('másque', 'más que'), ('Vuelvanmás', 'Vuelvan más'),
 ('armaspor', 'armas por'), ('alcorazón', 'al corazón'), ('a lavez', 'a la vez'), ('Yes porque', 'Y es porque'),
 ('aúnsobrada', 'aún'), ('mcomo', 'como'),
 ('enemigo.Usa', 'enemigo. Usa'), ('aquí!La', 'aquí! La'), ('más?¿Dos', 'más? ¿Dos'), ('Tres?Mmm', 'Tres? Mmm'), ('anuncios?Hay', 'anuncios? Hay'),
 ('Whitehorse!»¿Quién', 'Whitehorse! ¿Quién'), ('fuera...¿malvado', 'fuera... ¿malvado'), ('irse...creo', 'irse... creo'), ('ABRIGOS...MIENTRAS', 'ABRIGOS... MIENTRAS'),
 ('Amigo...¡dame', 'Amigo... ¡dame'), ('Es...¿Es', 'Es... ¿Es'), ('Mmm...Yuri', 'Mmm... Yuri'), ('No...No me', 'No... No me'), ('Bueno..."Gracias', 'Bueno... "Gracias'),
 ('la"estatua', 'la "estatua'), ('como"Zagi"en', 'como "Zagi" en'), ('una"muchachita', 'una "muchachita'), ('cima"de', 'cima "de'), ('votos..."Demonios', 'votos..." Demonios')]
def separar(s):
    for a, b in CAMBIOS: s = s.replace(a, b)
    return s
