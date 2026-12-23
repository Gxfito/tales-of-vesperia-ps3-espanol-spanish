# Tales of Vesperia PS3 Español Latino Port

Parche que lleva la traducción oficial al español latino de *Tales of Vesperia: Definitive Edition* a la versión japonesa de PS3 (**BLJS10053**).

![Ventana del parcheador](docs/img/ventana.png)

## Capturas

| | |
|:---:|:---:|
| ![Pantalla de título](docs/img/titulo.webp) | ![Configuraciones](docs/img/configuraciones.webp) |
| ![Subtítulos de la introducción](docs/img/intro.webp) | ![Diálogos](docs/img/dialogo.webp) |
| ![Rótulos de zonas](docs/img/zona.webp) | ![Menú principal](docs/img/menu.webp) |
| ![Skits](docs/img/skit.webp) | ![Objetos](docs/img/objetos.webp) |
| ![Partidas guardadas](docs/img/guardar.webp) | ![Resultados de combate](docs/img/combate.webp) |

## Qué traduce

- Historia, skits y diálogos dentro de los combates
- Menús, objetos, artes, habilidades, misiones y sinopsis
- Imágenes: título, fin de partida, tutoriales, minijuegos y rótulos de zonas
- Nombres de las partidas guardadas, con sus tildes

Las voces no se tocan: siguen en japonés, o en inglés si instalas el doblaje.

### Qué queda en inglés

Lo que la Definitive Edition no tiene en español: unas 45 líneas de historia (casi todas gritos), los créditos, una imagen del tutorial de cocina y la opción INSTALL del título.

## Requisitos

- El juego japonés original (BLJS10053) en formato carpeta
- Unos 3,5 GB libres en el disco donde está el juego
- Ningún otro parche de texto instalado
- PS3 con CFW/HEN

## Instalación

Descarga el zip desde **Releases** y extráelo completo.

**Windows:** abre `Parchear (Windows).exe`, elige la carpeta que contiene `PS3_GAME` y pulsa **Instalar español**.

**Linux (64 bits):** lo mismo con `Parchear (Linux)`. Si no abre, ejecuta antes `chmod +x "Parchear (Linux)"`.

`parche_es.dat` tiene que quedar junto al programa.

**Sin ventana:** el último dato es un archivo donde se escriben los mensajes.

```sh
"./Parchear (Linux)" /instalar "/ruta/del/juego" registro.txt
"./Parchear (Linux)" /restaurar "/ruta/del/juego" registro.txt
```

### Quitar el parche

Pulsa **Quitar el parche**.

Los archivos anteriores se guardan en `_RESPALDO_ESPANOL`, junto a `PS3_GAME`. Si borras esa carpeta no podrás deshacerlo.

## Compatibilidad con el doblaje al inglés

Es compatible con mi [parche de doblaje al inglés](https://github.com/Gxfito/tales-of-vesperia-ps3-english-dub). Puedes instalarlos en cualquier orden: cada uno cambia solo lo suyo. Para quitarlos, empieza por el último que instalaste.

## Problemas conocidos

- En los combates, "Daño", "BONIFICACIÓN" y "COMBO MÁX." salen sin tilde ni ñ: la letra que usa esa parte del juego no las tiene.
- Algunos diálogos tienen palabras pegadas. Es un error de la traducción oficial.
- No uses la opción de instalar datos del juego.

## Para devs

- [`parcheador/`](parcheador): el programa de Windows y Linux, hecho con C# y [Avalonia](https://avaloniaui.net/). Con el [SDK de .NET 10](https://dotnet.microsoft.com/download):

  ```sh
  cd parcheador
  dotnet publish -c Release -r win-x64 -o bin/win-x64
  dotnet publish -c Release -r linux-x64 -o bin/linux-x64
  ```
- [`herramientas/`](herramientas): los scripts con los que se hizo el port. Se publican como referencia: tienen rutas fijas y necesitan archivos de ambos juegos.
- [`docs/FORMATOS.md`](docs/FORMATOS.md): formatos de archivo y decisiones técnicas.

## Nota Importante

Esto es un proyecto que fue completamente Vibecodeado.

## Créditos

- Traducción al español: Bandai Namco, de *Tales of Vesperia: Definitive Edition*.
- [HyoutaTools](https://github.com/AdmiralCurtiss/HyoutaTools), de Admiral H. Curtiss: documentación de los formatos.
- Parche inglés de PS3, de Admiral H. Curtiss y colaboradores: textos y algunas imágenes donde no hay español.

## Aviso

Esto es un proyecto hecho por fans sin ánimo de lucro, sin relación con Bandai Namco. *Tales of Vesperia*, su logotipo y sus imágenes pertenecen a sus dueños. Necesitas tu propia copia del juego.
