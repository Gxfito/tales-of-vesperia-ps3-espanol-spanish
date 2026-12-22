# Formatos y decisiones técnicas

Todo es *big-endian* salvo que se indique.

## Qué contiene cada archivo

| Archivo | Contenido | Qué cambia |
|---|---|---|
| `string.svo` | `STRING_DIC.SO` (TSS): menús, objetos, artes, NPC | Textos |
| `scenario.dat` | Un script TSS comprimido por escena | Diálogos y tabla de rótulos del script 0 |
| `chat.svo` | 529 skits `VC####J.DAT` | Subtítulos |
| `btl.svo` | `BTL_PACK.DAT` | Diálogos de combate y 5 texturas |
| `UI.svo`, `effect.svo`, `chara.svo` | Texturas TXM/TXV | Fuentes e imágenes |
| `EBOOT.BIN` | Ejecutable | Anchos de letra y conversión a UTF-8 |

## Letras españolas

El juego usa Shift-JIS, que no tiene vocales con tilde. Se usan 18 huecos de letras griegas que ningún texto necesita (`herramientas/es_enc.py`), se dibujan ahí las letras (`fuente_es.py`) y se ajustan sus anchos en la tabla `0x720860` del ELF. `α` y `β` sí se usan y no se tocan.

Las ventanas del sistema usan la fuente de la PS3, así que ahí esos huecos salían como letras griegas. `eboot_sis.py` desvía la función `0x3F9098`, que convierte a UTF-8, y cambia cada letra griega por la española. Ambas ocupan 2 bytes.

## Skits

Cada `VC####J.DAT` es un FPS4 con 5 partes, comprimido con TLZC tipo 4 (bloques LZMA independientes de 64 KB; tamaño 0 = sin comprimir):

| Parte | Contenido | La cambia |
|---|---|---|
| 0 | `SWG`: animación y tiempos | Doblaje |
| 1 y 2 | Texturas | – |
| 3 | `TO8CHTX`: subtítulos | Este parche |
| 4 | SE3: voz | Doblaje |

Por eso el parcheador no reemplaza `chat.svo`: abre cada skit, cambia la parte 3 y guarda sin comprimir solo los bloques afectados. Otro parche que quiera convivir debe hacer lo mismo con sus partes.

## parche_es.dat

Es un zip con:

- `lista.txt`: por línea, tipo, nombre, tamaños y MD5 antes y después
- `<archivo>.ops`: número de operaciones (u32) y pares `(origen, largo)` en u64, *little-endian*; origen `2^64-1` = datos nuevos
- `<archivo>.dat`: los datos nuevos, seguidos
- `skits.bin`: los subtítulos de cada skit
- `EBOOT.BIN`: el ejecutable firmado

Se crea con `hacer_delta.py` y `hacer_parche.py`.

## Renglones

El límite de cada tipo de texto es el renglón más ancho del original japonés o del parche inglés (`cortes.py`). Solo se mueven saltos de línea; no se cambian palabras.
