# Tales of Vesperia PS3 Español Latino Port

Parche que lleva la traducción oficial al español latino de *Tales of Vesperia: Definitive Edition* a la versión japonesa de PS3 (**BLJS10053**).

![Ventana del parcheador](docs/img/ventana.png)

## Qué traduce

- Historia, skits y diálogos dentro de los combates
- Menús, objetos, artes, habilidades, misiones y sinopsis
- Imágenes: título, fin de partida, tutoriales, minijuegos y rótulos de zonas
- Nombres de las partidas guardadas, con sus tildes

Las voces no se tocan: siguen en japonés, o en inglés si tienes instalado el doblaje.

### Qué queda en inglés

Lo que la Definitive Edition no tiene en español: unas 45 líneas de historia (casi todas gritos), los créditos, una imagen del tutorial de cocina y las opciones EXIT e INSTALL del título.

## Requisitos

- El juego japonés original BLJS10053, en carpeta (no en ISO). **Este proyecto no incluye el juego.**
- Unos 3,5 GB libres en el disco donde está el juego
- Ningún otro parche de texto instalado
- RPCS3, o una PS3 con CFW/HEN

## Instalación

Descarga el zip desde **Releases** y extráelo completo.

**Windows:** abre `Parchear (Windows).exe`, elige la carpeta que contiene `PS3_GAME` y pulsa **Instalar español**.

**Linux** (Python 3.6 o posterior):

```sh
python3 parchear.py "/ruta/del/juego"
```

### Quitar el parche

En Windows, **Quitar el parche**. En Linux:

```sh
python3 parchear.py --restaurar "/ruta/del/juego"
```

Los archivos anteriores se guardan en `_RESPALDO_ESPANOL`, junto a `PS3_GAME`. Si borras esa carpeta no podrás deshacerlo.

## Compatibilidad con el doblaje al inglés

El único archivo en común es `chat.svo` (los skits). El parche cambia solo los subtítulos y conserva la voz y los tiempos.

Instala primero el doblaje y después este parche. Si lo haces al revés, vuelve a pasar el parche.

## Problemas conocidos

- Unas 60 descripciones de dos renglones y algunas barras de botones son más anchas que en el original.
- Algunos diálogos tienen palabras pegadas. Es un error de la traducción oficial.
- Las partidas guardadas antes del parche conservan su nombre hasta que guardes encima.
- No uses la opción de instalar datos del juego.

## Para desarrolladores

- [`parcheador/`](parcheador): el programa de Windows (C#) y el de Linux (Python). Para compilar el primero, ejecuta `parcheador/fuente/compilar.bat`; usa el .NET Framework que trae Windows.
- [`herramientas/`](herramientas): los scripts con los que se hizo el port. Se publican como referencia: tienen rutas fijas y necesitan archivos de ambos juegos.
- [`docs/FORMATOS.md`](docs/FORMATOS.md): formatos de archivo y decisiones técnicas.

## Créditos

- Traducción al español: Bandai Namco, de *Tales of Vesperia: Definitive Edition*.
- [HyoutaTools](https://github.com/AdmiralCurtiss/HyoutaTools), de Admiral H. Curtiss: documentación de los formatos.
- Parche inglés de PS3, de Admiral H. Curtiss y colaboradores: textos y algunas imágenes donde no hay español.

## Aviso

Proyecto de fans sin ánimo de lucro, sin relación con Bandai Namco. *Tales of Vesperia*, su logotipo y sus imágenes pertenecen a sus dueños. Necesitas tu propia copia del juego.
