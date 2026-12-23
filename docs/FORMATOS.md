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
| `PARAM.SFO` | Datos para el menú de la PS3 | Solo `TITLE` |

## Letras españolas

El juego usa Shift-JIS, que no tiene vocales con tilde. Se usan 18 huecos de letras griegas que ningún texto necesita (`herramientas/es_enc.py`), se dibujan ahí las letras (`fuente_es.py`) y se ajustan sus anchos en la tabla `0x720860` del ELF. `α` y `β` sí se usan y no se tocan.

Las ventanas del sistema usan la fuente de la PS3, así que ahí esos huecos salían como letras griegas. `eboot_sis.py` desvía la función `0x3F9098`, que convierte a UTF-8, y cambia cada letra griega por la española. Ambas ocupan 2 bytes.

### Letra de combate

Los resultados y el contador de golpes (ids 180047 a 180057) usan otra letra, `U_MENUBTLFONT00`. El juego lee esos textos byte a byte y busca cada uno en una tabla de 74 caracteres ASCII (`0x73B6F8` del ELF: carácter, ancho, x, y). Lo que no está en la tabla no se dibuja.

Para no tocar el ejecutable, `Ó`, `Á` y `ñ` se dibujan en los huecos de `Q`, `&` y `z`, que esos textos no usan y miden lo mismo (`HUECO_COMBATE` en `build_es.py`, `letra_combate` en `build_img.py`). Las letras son las de la Definitive Edition, a la mitad de tamaño.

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

Los textos pegados de la traducción oficial se corrigen con la lista de `pegadas.py`.
