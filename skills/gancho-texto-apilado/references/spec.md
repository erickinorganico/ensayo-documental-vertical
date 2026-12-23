# Formato del spec

Un archivo JSON. Las medidas son fracciones del cuadro: `tam`, `ancho`, `dx` y `zigzag` del ancho; `arriba`, `y` y `dy` del alto. Los tiempos van en segundos.

## Nivel superior

| Clave | Qué es | Por defecto |
|---|---|---|
| `identidad` | `"cine"` (la propia) o `"referencia"` (la réplica medida). Cambia roles, acabado, alineación y película | `"cine"` |
| `formato` | `[ancho, alto]` | `[1080, 1920]` |
| `fps` | cuadros por segundo | 30 |
| `duracion` | largo total del render | final del último bloque + 0.2 |
| `palabras` | ruta a la lista `{"w","s","e"}`; con ella «en», «desde» y «hasta» se calculan solos | ninguno |
| `retraso` | segundos que la palabra entra después de su voz | 0.03 |
| `audio` | voz o mezcla para el render | ninguno |
| `entrada_blanco` | segundos de entrada desde blanco (45 % lleno, luego se disuelve). En cine se entra desde negro con un destello `#000000` de forma `baja` | apagado; la referencia usa 0.37 |
| `pelicula` | acabado de película: `halacion` (resplandor rojizo en las luces de la imagen, no en la letra), `grano` (sobre texto e imagen juntos), `golpe` (fuerza del golpe de luz al entrar cada palabra), `halo_color` | cine: `{"halacion": 0.40, "grano": 0.03, "golpe": 1.0, "halo_color": "#FF4A1F"}`; referencia: todo en 0 |
| `grado` | look común de todos los fondos. Color: `saturacion`, `contraste`, `negros` (hunde sombras), `bloom` (las luces sangran), `vineta`, `grano`, `oscurecer`. Tono partido de cine: `tono` con `sombras`, `luces` (colores) y `fuerza`. Para unificar material dispar o en blanco y negro: `duotono` (dos colores) y `cantidad` | ninguno |
| `fondo_color` | color si no hay fondos | `#0E0E12` |
| `fondos` | lista de fondos | vacío |
| `destellos` | lista de destellos | vacío |
| `sello` | franja fija | ninguno |
| `bloques` | lista de bloques | obligatorio |

## Fondos

`{"clip": "ruta", "desde": 2.2, "inicio": 4.0, "oscurecer": 0.15, "desenfoque": 0.012}`

- `clip`: video o imagen. Se escala y recorta para cubrir el cuadro. Si el clip se acaba, se queda el último cuadro.
- `desde`: segundo en que entra, por corte seco. También acepta `"bloque 3"`: el corte cae en los cuadros limpios justo antes del bloque 3.
- `inicio`: segundo del clip desde el que se lee.
- `oscurecer`: de 0 a 1. `desenfoque`: sigma como fracción del ancho.
- `encuadre`: `[x, y]` de 0 a 1; qué parte del clip queda en cuadro al recortarlo a vertical (0.5 es el centro). `zoom`: acercamiento, 1.0 sin acercar.
- `grado`: igual que el de nivel superior, solo para este fondo.
- `velocidad`: 0.6 reproduce el clip a 60 % con mezcla de cuadros (cámara lenta). `empuje`: acercamiento lento durante el plano; 0.05 llega a 105 % al final.

## Destellos

`{"en": 6.93, "dur": 0.47, "color": "#FFE86A", "fuerza": 1.0, "forma": "pico", "encima": true}`

- `forma`: `pico` sube y baja (transición), `baja` arranca lleno y se disuelve (golpe), `sube` crece hasta el final.
- `encima`: si es verdadero tapa también el texto. Úsalo para la salida; los golpes de color van debajo del texto.

Valores de la referencia: golpe rojo `#FF2A2A`, 0.13 s, fuerza 0.55, en la entrada de la última palabra clave; salida amarilla `#FFE86A`, 0.47 s, encima.

## Sello

`{"texto": "TÍTULO", "y": 0.77, "tam": 0.10, "tracking": 0.02, "fuente": "Poppins-Black.ttf", "color": "#FFFFFF", "desde": 0.3, "hasta": 7.1, "entra": 0.5}`

O con imagen: `{"imagen": "logo.png", "ancho": 0.88, "y": 0.77}` (PNG con transparencia). `entra` es el fundido de entrada.

En la identidad cine el sello de texto sale como línea de crédito sin pedirlo: Montserrat Black a 0.030, espaciado 0.32, neón blanco. Basta `{"texto": "TÍTULO · AÑO", "y": 0.805}`.

## Bloques

`{"desde": 0.2, "hasta": 2.23, "arriba": 0.165, "zigzag": 0.09, "separacion": 0.006, "lineas": [...]}`

- `desde`, `hasta`: opcionales si hay `palabras`. `desde` es la primera palabra; `hasta` deja dos cuadros limpios antes del bloque siguiente.
- `arriba`: borde superior del bloque. `"auto"` lo centra en la zona segura, encima del sello.
- `zigzag`: desplaza las líneas rectas alternadamente a izquierda y derecha. Las líneas con `giro` y las que traen `dx` propio no se tocan. Es de la réplica; en cine no se usa.
- `justificar`: ancho del bloque como fracción del cuadro. Las líneas de los roles sans (`base`, `grande`, `chica`) se dimensionan para llenar ese ancho, salvo las que traigan `ancho` o `tam`. Si el bloque no cabe encima del sello, baja de 0.03 en 0.03 hasta que quepa. Por defecto 0.80 en cine y apagado en la réplica.
- `alinea`: `izq`, `der` o `centro`. Por defecto `izq` cuando el bloque va justificado. También se acepta en una línea suelta.
- `separacion`: aire entre líneas, fracción del alto. Por defecto 0.007 en cine y −0.002 en la réplica.

## Líneas

`{"rol": "script", "texto": "Tú llevas", "en": [5.3, 5.53], "color": "#FFD91F", "tam": 0.2, "giro": -3, "dx": 0.04, "dy": 0}`

- `texto`: una o varias palabras. Cada palabra entra en su tiempo y la línea reserva su ancho completo desde la primera.
- `en`: un tiempo por palabra. Se omite si hay `palabras`.
- `ancho`: ancho total de la línea como fracción del cuadro. Es la forma recomendada de dimensionar. `tam`: en su lugar, cuerpo de letra. Si una línea pasa de 0.86 se encoge sola.
- `y`: fija el borde superior de esa línea (fracción del alto) para replicar un diseño exacto. `espacio`: aire extra entre palabras, en cuerpos.
- `inclinar`: grados de inclinación de las letras. `acabado`: 0 a 1, fuerza de sombra y brillo. `ejes`: valores de los ejes de una fuente variable.
- `giro`: grados; negativo sube hacia la derecha.
- `fuente`: nombre de un archivo en `assets/fuentes/` o ruta completa a un .ttf u .otf.
- `tracking`, `trazo`, `brillo`: espaciado entre letras (en cuerpos), engrosado del trazo y fuerza del resplandor.
- `ventana`: letra transparente. Por dentro se ve el plano invertido en modo diferencia, con filo encendido. Activa en `grande` en la identidad cine.
- `alinea`: alineación de esa línea dentro del bloque. `golpe`: fuerza del golpe de luz de esa línea (0 lo apaga).

## Roles de la identidad cine

| Rol | Fuente | `tam` si no se justifica | Color | Llena el ancho | Uso |
|---|---|---|---|---|---|
| `chica` | Montserrat Black, espaciado 0.10 | 0.070 | blanco `#FFFFFF` | sí | antetítulo en versalitas |
| `grande` | League Gothic | 0.30 | blanco | sí | concepto en MAYÚSCULAS, letra transparente |
| `base` | Montserrat Black, espaciado −0.035 | 0.150 | blanco | sí | afirmación corta |
| `cursiva` (alias `script`) | Fraunces itálica, ejes `[144, 600, 0, 1]` | 0.135 | blanco | no | carga emocional, al final |
| `contraste` | Fraunces itálica, ejes `[144, 900, 0, 1]` | 0.20 | rojo `#FF2A1F` | no | palabra de carga |

Los ejes de Fraunces son tamaño óptico, peso, suavidad y «wonk». Acabado de todo texto en cine: una nube oscura que apaga la imagen (todas las nubes del bloque van debajo de todas las luces), tres alcances de neón del color de la letra y la letra. `brillo` regula el neón (1 por defecto) y su tamaño sigue al cuerpo de la letra. Las letras de color llevan el centro más claro, como un tubo. En las transparentes, antes de invertir el plano se le baja la luz a 0.28 de media para que la letra salga siempre clara.

Golpe de luz: cada palabra entra con un resplandor blanco que cae en 4 cuadros (1.0, 0.55, 0.28, 0.12). La palabra está completa y en su sitio desde el primer cuadro.

## Roles de la réplica (`"identidad": "referencia"`)

| Rol | Fuente | `tam` | Color | Uso |
|---|---|---|---|---|
| `base` | Poppins Black | 0.165 | blanco | afirmación en minúsculas |
| `grande` | Poppins Black | 0.216 | blanco | concepto en MAYÚSCULAS, letras apretadas |
| `chica` | Poppins Black | 0.108 | blanco | enlaces y segundas líneas |
| `script` | Style Script, inclinada 9° | 0.26 | `#F5D327` | carga emocional, con `giro` −5 |
| `contraste` | Noto Serif Display condensada, peso 900 | 0.27 | `#EB3A44` | una palabra en todo el gancho |

Rampa de color de la referencia: `#F5D327` amarillo, `#FFB01F` ámbar, `#FF8A1E` naranja, `#EB3A44` rojo.

Acabado en cinco capas, de atrás hacia adelante: nube oscura amplia, sombra negra densa corrida abajo a la derecha, resplandor ancho del color de la letra, resplandor corto, letra. Cada línea se dimensiona con `"ancho"` para dibujar la silueta del bloque (la referencia va de 81 % en la palabra grande a 32 % en la última), las líneas casi se tocan y una sola sans, la más pesada. Grado de la referencia: `{"saturacion": 1.35, "contraste": 1.12, "negros": 0.05, "bloom": 0.35, "vineta": 0.35}`.

`Cookie-Regular.ttf` viene como caligráfica alterna, más redonda. `UnifrakturCook-Bold.ttf` es la gótica para el sello.

### Spec de ejemplo de la réplica

Sobre *La pasión de Juana de Arco* de 1928 («Qué solo te quedas cuando decides no mentir, mientras todos en la sala esperan que digas lo que ellos quieren oír. Y tú callas.»):

```json
{
  "identidad": "referencia",
  "formato": [1080, 1920], "fps": 30, "palabras": "palabras.json",
  "entrada_blanco": 0.37,
  "grado": {"duotono": ["#07090F", "#F4E8D2"], "cantidad": 0.9, "contraste": 1.14, "vineta": 0.5, "grano": 0.022},
  "sello": {"texto": "Juana de Arco", "fuente": "UnifrakturCook-Bold.ttf", "y": 0.775, "tam": 0.135},
  "fondos": [
    {"clip": "toma1.mp4", "desde": 0, "inicio": 5.2, "encuadre": [0.5, 0.5], "oscurecer": 0.3},
    {"clip": "toma2.mp4", "desde": "bloque 2", "inicio": 3.85, "oscurecer": 0.24},
    {"clip": "toma3.mp4", "desde": "bloque 3", "inicio": 1.35, "encuadre": [0.68, 0.5], "oscurecer": 0.24},
    {"clip": "toma4.mp4", "desde": "bloque 4", "oscurecer": 0.2, "desenfoque": 0.011},
    {"clip": "cuerpo.mp4", "desde": 8.09}
  ],
  "destellos": [
    {"en": 6.93, "dur": 0.13, "color": "#FF2A2A", "fuerza": 0.5, "forma": "baja"},
    {"en": 7.79, "dur": 0.47, "color": "#FFE86A", "forma": "pico", "encima": true}
  ],
  "bloques": [
    {"arriba": 0.165, "zigzag": 0.08, "lineas": [
      {"rol": "base", "texto": "Qué solo", "ancho": 0.60},
      {"rol": "base", "texto": "te quedas", "ancho": 0.50},
      {"rol": "script", "texto": "cuando", "color": "#F5D327", "giro": -7, "ancho": 0.40, "dx": -0.06},
      {"rol": "script", "texto": "decides", "color": "#FFB01F", "giro": -7, "ancho": 0.44, "dx": 0.07},
      {"rol": "script", "texto": "no mentir", "color": "#FF8A1E", "giro": -5, "ancho": 0.62}]},
    {"arriba": 0.35, "lineas": [
      {"rol": "base", "texto": "Mientras", "ancho": 0.72},
      {"rol": "base", "texto": "todos", "ancho": 0.36},
      {"rol": "script", "texto": "en la sala", "color": "#FF8A1E", "giro": -4, "ancho": 0.56},
      {"rol": "script", "texto": "esperan", "color": "#FF8A1E", "giro": -4, "ancho": 0.44}]},
    {"arriba": 0.15, "lineas": [
      {"rol": "grande", "texto": "QUE", "ancho": 0.44},
      {"rol": "grande", "texto": "DIGAS", "ancho": 0.74},
      {"rol": "chica", "texto": "LO QUE", "ancho": 0.50, "espacio": 0.22},
      {"rol": "contraste", "texto": "ellos", "ancho": 0.42},
      {"rol": "chica", "texto": "QUIEREN", "ancho": 0.58},
      {"rol": "script", "texto": "oír", "color": "#F5D327", "giro": -3, "ancho": 0.26}]},
    {"arriba": 0.385, "lineas": [
      {"rol": "grande", "texto": "Y TÚ", "color": "#F5D327", "ancho": 0.46},
      {"rol": "script", "texto": "callas", "color": "#EB3A44", "giro": -3, "ancho": 0.50}]}
  ]
}
```
