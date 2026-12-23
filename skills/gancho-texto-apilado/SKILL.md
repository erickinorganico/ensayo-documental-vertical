---
name: gancho-texto-apilado
description: Abre un video vertical con bloques de texto en pantalla que se arman palabra por palabra con la voz, apilados hacia abajo como un cartel de cine, con un sello fijo de la obra. Trae dos identidades. La propia (por defecto) es neón blanco con un solo rojo, la palabra grande transparente (se ve el plano invertido por dentro), sans negra, condensada alta y serif itálica en bloque justificado, con golpe de luz y grano de película. La otra es la réplica medida del reel de referencia (sans blanca, caligráfica de color, destellos). Úsala siempre que haya que hacer el inicio, gancho o intro de un reel, short o ensayo narrado y se pida «texto en pantalla al inicio», «gancho con texto», «texto apilado», «las palabras van apareciendo», «inicio como MenteStory», «título cinematográfico al inicio», «texto neón», «texto transparente», o cuando un video narrado arranca sin nada que retenga en los primeros segundos. Incluye el motor que lo renderiza sobre los clips o como capa transparente para otro montaje.
---

# Gancho de texto apilado

Sale de la ingeniería inversa de un reel de reflexión sobre anime de @mentestory (108 s, 55 mil me gusta con 10.8 mil seguidores). Sus primeros 7.4 s no llevan subtítulo: llevan cuatro bloques de texto que ocupan media pantalla y se arman con la voz. De ahí se toma **la gramática** (lo que retiene). **El aspecto** es propio: ver «Identidad propia». Las medidas cuadro por cuadro del original están en `references/analisis-referencia.md`.

## La gramática (vale para las dos identidades)

La voz dice **una sola oración larga** que nombra un dolor del espectador antes de nombrar el tema. La voz no dice el título de la obra hasta después del gancho; hasta entonces solo aparece en el sello. En pantalla, esa oración se parte en **bloques**: unidades de sentido de 2 a 9 palabras, en 2 a 7 líneas.

1. **Cada palabra aparece con su voz o hasta 3 cuadros después, completa.** Sin escala, sin rebote, sin deslizarse. El ritmo lo pone la voz.
2. **El bloque crece hacia abajo desde un tope fijo.** Lo que ya entró no se mueve. Una línea con dos palabras reserva su ancho completo y las palabras entran en su sitio.
3. **Tres voces tipográficas, cada una con su trabajo:** una para lo que se afirma, otra para el concepto grande, otra (distinta en forma, no solo en tamaño) para la carga emocional, que cae siempre en las últimas líneas del bloque.
4. **El acento de color aparece una o dos veces en todo el gancho**, en la palabra que nombra la herida o al otro.
5. **Entre bloques la pantalla queda limpia de 1 a 4 cuadros.** El fondo cambia por corte seco en esos cuadros.
6. **Un sello fijo** con el nombre de la obra cerca de 78 a 80 % del alto, durante todo el gancho. Todo cambia menos eso.
7. **Los fondos casi no se mueven**, con el sujeto detrás o al lado del texto. El último puede ir desenfocado. El texto es el movimiento.
8. **Dos bloques seguidos no tienen la misma forma**, y la escala del texto sube con la frase.
9. **Después del gancho el texto baja de escala:** una palabra a la vez al centro. Esa parte es la skill `subtitulos-inversos-palabra`.

## Identidad propia (`"identidad": "cine"`, por defecto)

La réplica exacta se reconoce como copia de un formato ajeno. La identidad propia conserva la gramática y cambia el aspecto hacia un título de cine encendido: letra de neón blanco sobre una imagen que se apaga a su alrededor, y la palabra grande como vidrio que deja ver el plano. Erick pidió expresamente las dos cosas (neón blanco y transparencia); no las cambies por crema ni por letra maciza. Estas son las decisiones y por qué; el motor las aplica solas.

| | Referencia | Propia |
|---|---|---|
| Color | blanco y rampa amarillo, naranja, rojo | **neón blanco `#FFFFFF` y un solo neón rojo `#FF2A1F`** |
| Voces | sans gruesa, caligráfica, serif roja | **Montserrat Black, League Gothic, Fraunces itálica** |
| Forma del bloque | centrado o en zigzag, líneas giradas | **cartel justificado: todas las líneas sans llenan el mismo ancho, al mismo margen** |
| Jerarquía | por tamaño de letra | **por contraste de voz**: versalitas chicas muy abiertas, condensada alta, itálica a su tamaño |
| Letra grande | maciza | **transparente**: por dentro el plano invertido (diferencia), con filo encendido |
| Acabado | sombra dura y resplandor corto | **neón en tres alcances** (cerca, medio, lejos) sobre una nube que apaga la imagen alrededor; el rojo arde más claro en el centro |
| Entrada de palabra | corte seco | **golpe de luz**: entra sobreexpuesta y se asienta en 4 cuadros |
| Integración | texto encima del video | **halación cálida solo en la imagen y grano sobre texto e imagen juntos**; la letra se queda blanca |
| Imagen | saturada, luces que sangran | **menos saturación, sombras frías y luces cálidas** (`tono`), viñeta |
| Sello | gótica grande | **línea de crédito**: versalitas chicas muy abiertas, «TÍTULO · AÑO» |
| Entrada y salida | desde blanco, destello amarillo | **desde negro, y a negro 3 cuadros antes del corte** |

Reglas al armar un bloque en esta identidad:

- **`chica`** (Montserrat Black, versalitas abiertas) es el antetítulo: lo que prepara. Va arriba o entre dos líneas grandes.
- **`grande`** (League Gothic) es el concepto: una o dos palabras en MAYÚSCULAS que llenan el ancho del bloque y por eso salen altísimas. Es la **transparente**: ponla donde haya dibujo detrás (bordes, formas, contraste), porque sobre un plano liso se ve como letra maciza. Con `"ventana": false` se vuelve maciza; con `"ventana": true` cualquier otra línea se hace transparente, pero una sola por bloque.
- **`base`** (Montserrat Black) es la afirmación corta. Escríbela en mayúsculas si va junto a una `grande`.
- **`cursiva`** (Fraunces itálica, blanca) es la línea que se dice más bajo: la carga emocional, al final. No se estira al ancho; se alinea al margen del bloque, o a la derecha con `"alinea": "der"` para romper la forma.
- **`contraste`** (Fraunces itálica negra, roja) es la palabra de carga. Una por bloque como mucho y dos en todo el gancho; el remate del último bloque puede subirse con `"tam"`.
- Sin `giro`, sin `zigzag`, sin colores por línea. El rojo es el único acento.
- Varía la forma con el número de líneas, con `justificar` (ancho del bloque, 0.74 a 0.82) y con `alinea`, no con adornos.

## Lo que lo hace verse profesional (las dos identidades)

1. **El texto se monta sobre imagen con sujeto, nunca sobre un fondo liso o abstracto.** Consigue el metraje antes de armar el spec (clips de la obra con derecho de uso, o cine y animación en dominio público).
2. **Todos los fondos comparten grado.** En cine: `"grado": {"contraste": 1.16, "negros": 0.05, "saturacion": 0.82, "tono": {"sombras": "#0A2E3D", "luces": "#FFD6A0", "fuerza": 0.65}, "vineta": 0.6}`. Para material en blanco y negro o dispar usa `duotono`.
3. **Cámara lenta y empuje:** en cada fondo `"velocidad": 0.6` y `"empuje": 0.04`. Encuadra con `"encuadre"` para que el sujeto quede al lado del bloque y no bajo el sello, y oscurece los fondos del gancho (`"oscurecer"` 0.25 a 0.35) para que el neón tenga noche donde brillar.
4. **El bloque es una sola pieza:** líneas casi sin aire entre sí y un solo margen. No subas `separacion`.
5. **Solo letra, sombra y luz.** Sin cajas, sin líneas decorativas, sin numeraciones.

## Flujo

Scripts en `scripts/`, fuentes en `assets/fuentes/` (todas con licencia OFL). El formato completo del spec, con las dos identidades, está en `references/spec.md`.

**1. La oración.** Una sola, de 16 a 26 palabras, que dure de 5 a 8 s dicha. Si existe la skill `video-hook`, úsala para escribirla. Tiene que poder partirse en 3 o 4 golpes.

**2. Tiempos por palabra.** Un `palabras.json` con `{"w", "s", "e"}` por palabra (de ElevenLabs, WhisperX o `preparar_palabras.py` de la skill de subtítulos). Con eso el spec no lleva ni un tiempo escrito a mano.

**3. Partir y asignar roles.** Corta donde la voz respira o la idea gira. Una línea por palabra o por pareja inseparable. Decide qué palabra es la herida de cada bloque y dale la voz itálica.

Ejemplo, sobre un corto animado de 1941 («Qué fácil es volverte una máquina cuando llevas tantos años obedeciendo, viendo cómo otros deciden lo que tú querías elegir. Sin preguntar nada.»):

```json
{
  "identidad": "cine",
  "formato": [1080, 1920], "fps": 30, "palabras": "palabras.json", "duracion": 25.5,
  "grado": {"contraste": 1.16, "negros": 0.05, "saturacion": 0.82,
            "tono": {"sombras": "#0A2E3D", "luces": "#FFD6A0", "fuerza": 0.65}, "vineta": 0.6},
  "sello": {"texto": "THE MECHANICAL MONSTERS · 1941", "y": 0.805},
  "fondos": [
    {"clip": "toma1.mp4", "desde": 0, "inicio": 0.3, "velocidad": 0.6, "empuje": 0.04, "encuadre": [0.6, 0.5], "oscurecer": 0.34},
    {"clip": "toma2.mp4", "desde": "bloque 2", "velocidad": 0.6, "empuje": 0.04, "encuadre": [0.36, 0.5], "oscurecer": 0.34},
    {"clip": "toma3.mp4", "desde": "bloque 3", "velocidad": 0.6, "empuje": 0.04, "oscurecer": 0.34},
    {"clip": "toma4.mp4", "desde": "bloque 4", "oscurecer": 0.25, "desenfoque": 0.01},
    {"clip": "cuerpo.mp4", "desde": 8.97, "oscurecer": 0.08}
  ],
  "destellos": [
    {"en": 0, "dur": 0.4, "color": "#000000", "forma": "baja"},
    {"en": 8.87, "dur": 0.1, "color": "#000000", "forma": "sube", "encima": true}
  ],
  "bloques": [
    {"arriba": 0.17, "justificar": 0.74, "lineas": [
      {"rol": "chica", "texto": "QUÉ FÁCIL ES"},
      {"rol": "grande", "texto": "VOLVERTE"},
      {"rol": "cursiva", "texto": "una"},
      {"rol": "contraste", "texto": "máquina"}]},
    {"arriba": 0.22, "justificar": 0.74, "lineas": [
      {"rol": "base", "texto": "Cuando llevas"},
      {"rol": "grande", "texto": "TANTOS AÑOS"},
      {"rol": "cursiva", "texto": "obedeciendo", "alinea": "der"}]},
    {"arriba": 0.15, "justificar": 0.74, "lineas": [
      {"rol": "chica", "texto": "VIENDO CÓMO"},
      {"rol": "grande", "texto": "OTROS"},
      {"rol": "base", "texto": "DECIDEN"},
      {"rol": "chica", "texto": "LO QUE TÚ"},
      {"rol": "cursiva", "texto": "querías elegir"}]},
    {"arriba": 0.30, "justificar": 0.74, "lineas": [
      {"rol": "chica", "texto": "SIN PREGUNTAR"},
      {"rol": "contraste", "texto": "nada", "tam": 0.36}]}
  ]
}
```

El texto de cada línea tiene que ser el que se dice y en el mismo orden; el motor busca cada palabra en la voz y avisa si no la encuentra. Las mayúsculas se escriben tal cual. Ninguna línea lleva tamaño: lo pone el ancho del bloque.

**4. Revisar en hoja.** Imprime los tiempos de cada bloque (úsalos para colocar los cortes de fondo y la salida a negro) y avisa si un bloque pisa el sello.

```bash
python3 scripts/gancho_texto.py spec.json --hoja hoja.jpg --cada 0.2
python3 scripts/gancho_texto.py spec.json --cuadro 6.1 cuadro.png
```

**5. Previa a 360 px, y con visto bueno el final.**

```bash
python3 scripts/gancho_texto.py spec.json previa.mp4 --previa
python3 scripts/gancho_texto.py spec.json gancho.mp4
python3 scripts/gancho_texto.py spec.json capa.mov --capa     # solo texto y sello, con transparencia
```

El render normal acepta todos los fondos del video (gancho y cuerpo) y un `"audio"`; pon en `"duracion"` el largo total, porque sin ella el render termina con el último bloque. Así el resultado pasa directo a la skill de subtítulos con `--desde` igual al final del gancho. Sale sin metadatos. `--capa` sirve para montar el gancho encima de un video hecho en otra herramienta; la capa lleva letra, nube y neón. La palabra transparente sale translúcida, sin invertir el plano, y el golpe de luz y el grano no van en la capa: esas tres cosas dependen de la imagen de abajo.

## La réplica de la referencia (`"identidad": "referencia"`)

Sirve para estudiar el original o cuando se pide ese aspecto tal cual. Cambia los roles a Poppins Black blanca, `script` (Style Script inclinada, de color) y `contraste` (serif roja), con acabado de sombra dura y resplandor, líneas dimensionadas una por una con `"ancho"`, `zigzag`, `giro`, entrada desde blanco y destello amarillo de salida. Los valores medidos, la tabla de roles y un spec completo de ejemplo están en `references/spec.md`. Un spec escrito para la réplica necesita `"identidad": "referencia"`; sin esa clave se renderiza con la identidad propia.

## Otra serie, otra identidad

Los roles son puestos, no fuentes. Cada línea acepta `fuente`, `color`, `tam`, `tracking` y `ejes`, y el acabado de película se regula con `"pelicula": {"halacion": 0.40, "grano": 0.03, "golpe": 1.0, "halo_color": "#FF4A1F"}`. Para otra serie, deja la gramática y el cartel justificado y cambia las tres fuentes y el color de acento. Lo que no se cambia es lo que retiene: palabra por palabra con la voz, bloque que crece hacia abajo, y la carga emocional al final en otra voz tipográfica.

## El sello y los derechos

El sello puede ser texto (`"texto"`) o una imagen con transparencia (`"imagen"`). No redibujes el logotipo de una película, serie o juego: usa el archivo oficial si el canal tiene derecho a usarlo, o escribe el título en la línea de crédito. Confirma el derecho de uso del metraje antes de publicar.

## Antes de entregar

- Ninguna palabra entra antes de su voz. Ningún bloque se queda más de 2 cuadros sobre el plano siguiente.
- Ningún bloque toca el sello ni pasa de 86 % del ancho.
- Hay sujeto detrás o al lado del texto en cada bloque y todos los fondos comparten grado.
- Neón blanco y un solo rojo. El rojo, dos veces como máximo en todo el gancho.
- La palabra transparente se lee en todos los cuadros y deja ver el plano. Si se pierde, cambia el encuadre o sube `oscurecer`.
- Cada bloque mezcla al menos dos voces y termina en la itálica o en la palabra de carga.
- Dos bloques seguidos no tienen la misma forma.
- El texto se lee sobre cada fondo: si el plano es claro o muy cargado, sube `oscurecer` o `desenfoque` en ese fondo.
- Sin numeraciones, cajas ni líneas decorativas.
- Revisado en movimiento, no solo en la hoja: el golpe de luz debe sentirse como exposición, no como parpadeo.
