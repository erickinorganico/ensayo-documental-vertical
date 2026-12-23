---
name: subtitulos-inversos-palabra
description: Subtitula un video vertical con una palabra a la vez al centro del cuadro, fundida en modo diferencia con el video (la letra es una ventana que muestra el fondo invertido), con pantalla limpia en las pausas. Trae dos identidades. La propia (por defecto) es neón blanco transparente (por dentro de la letra se ve el plano, por fuera brilla), con frases-tesis en condensada alta y palabras de carga en neón rojo de serif itálica. La otra es la réplica medida del reel de referencia. Úsala siempre que haya que subtitular un reel, short, ensayo o edit narrado «palabra por palabra», «subtítulo que cambia de color con el fondo», «subtítulo invertido», «subtítulo al centro», «subtítulos cinematográficos», «subtítulo neón», «subtítulo transparente», «como MenteStory», o cuando un video con voz en off todavía no tiene subtítulos y el estilo es de edit de cine, anime o reflexión. Incluye el motor que los quema en el video y la receta del efecto base para ffmpeg, CSS (HyperFrames, Remotion) y CapCut.
---

# Subtítulos inversos, una palabra a la vez

Sale de la ingeniería inversa de un reel de reflexión sobre anime de @mentestory (108 s, 55 mil me gusta con 10.8 mil seguidores). De ahí se toma **el efecto** (la palabra fundida en diferencia). **El aspecto** es propio: ver «Identidad propia». Las medidas del original están en `references/analisis-referencia.md`; léelo si vas a cambiar tamaños, tiempos o tipografía.

## El efecto (vale para las dos identidades)

1. **Una sola palabra en pantalla.** Nunca dos. El ojo no lee: recibe. Eso deja ver la imagen y marca el ritmo de la voz.
2. **Al centro del cuadro** (línea a 50 % del alto), no en el tercio bajo. Ahí está el sujeto de cada plano, así que la vista nunca viaja.
3. **Toda la palabra es una sola capa clara fundida en modo diferencia.** Cada píxel del video se resta de la capa, canal por canal. Donde la capa es casi blanca (la letra) sale el inverso del fondo: sobre rojo oscuro sale menta, sobre azul sale crema, sobre blanco sale casi negro. Por eso el subtítulo «cambia de color solo», y por eso dentro de la letra se sigue viendo el dibujo del plano, invertido: la letra es una ventana, no un relleno.
4. **La sombra va dentro de la misma capa, como un gris bajo.** Es la letra arrastrada en diagonal hacia abajo a la derecha. Al fundirse en diferencia no sale negra: sale del color del fondo corrido unos puntos. Una sombra negra, un contorno o un resplandor añadidos como capas normales debajo de la letra rompen el efecto.
5. **La palabra aparece completa en un cuadro y desaparece en otro.** Sin rebote, sin escala, sin deslizarse.
6. **Dentro de una frase no hay huecos:** cada palabra se queda hasta que entra la siguiente. **En cada pausa de la voz la pantalla queda limpia** (desde 4 o 5 cuadros de silencio). Ese vacío es la coma.
7. **Sin comas ni puntos.** Solo se conservan ¿ ? ¡ !.
8. **El subtítulo empieza cuando termina el gancho.** Si el inicio lleva texto en pantalla (skill `gancho-texto-apilado`), ese texto ya es el subtítulo; no se duplican.

## Identidad propia (`--identidad cine`, por defecto)

La réplica exacta se reconoce como copia. La identidad propia conserva la ventana en diferencia y cambia lo demás para que la palabra sea un vidrio encendido: transparente por dentro, neón blanco por fuera. Usa las mismas tres voces que el gancho. Erick pidió expresamente el neón blanco y la transparencia; no los cambies por crema ni por letra maciza.

| | Referencia | Propia |
|---|---|---|
| Letra normal | Poppins Bold a 10.3 % del ancho | **Montserrat Black a 9.4 %**, apretada (−0.045) |
| Interior | inverso puro: sobre blanco sale negro | **inverso siempre claro**: se baja la luz del plano antes de invertirlo y se le quita algo de color, así la letra tira a blanco sin dejar de ser transparente |
| Borde | limpio | **filo encendido** por dentro del contorno |
| Sombra | larga y marcada (gris 20 %, 1.3 %) | **velo**: la imagen se apaga alrededor, más cuanto más claro es el plano |
| Luz | ninguna | **neón blanco** en tres alcances |
| Textura | ninguna | **grano sobre la palabra**, para que no flote encima de la película |
| Frases-tesis | mismas letras en MAYÚSCULAS, 3 % más grandes | **League Gothic en MAYÚSCULAS, 75 % más alta**, con golpe de luz al entrar |
| Palabra de carga | no existe | **`clave`: Fraunces itálica negra en neón rojo, opaca**, con el centro más claro |

**La palabra de carga** es la única que no se funde: es la palabra que el video quiere dejar clavada (una por idea, no por frase). Va en el rojo de acento con golpe de luz: entra sobreexpuesta y se asienta en 4 cuadros. Sobre un plano ya rojo pasa sola a blanco. Úsala poco, del orden de una cada 10 o 15 s; si todo es clave, nada lo es.

**Las frases-tesis** siguen siendo frases enteras, nunca palabras sueltas: la idea central, la que alguien subrayaría. De 6 a 25 palabras cada una, entre 15 y 30 % del total.

## Flujo

Los scripts están en `scripts/` y las fuentes en `assets/fuentes/` (Montserrat, League Gothic, Fraunces y Poppins, licencia OFL).

**1. Tiempos por palabra.** Necesitas una lista `{"w", "s", "e"}` en segundos.

```bash
python3 scripts/preparar_palabras.py --audio voz.mp3 -o palabras.json
```

Si la voz salió de ElevenLabs u otra herramienta que ya da tiempos por palabra, úsalos: son más exactos que la transcripción. El modelo `small` de Whisper corrió los tiempos entre 2 y 8 cuadros al medir la referencia; por eso el valor por defecto es `medium`.

**2. Ortografía, frases-tesis y palabras de carga.** Elígelas tú leyendo el guion.

```bash
python3 scripts/preparar_palabras.py --palabras palabras.json -o palabras.json \
  --guion guion.txt \
  --mayus "no todas las máquinas están hechas de metal" \
  --clave pensar --clave "metal@2"
```

`--guion` corrige acentos y nombres propios con el texto real de la voz. `--clave palabra` marca la primera vez que se dice; `palabra@2` marca la segunda. La palabra de carga manda sobre la frase en mayúsculas si cae dentro de una. El comando imprime cuántas quedaron de cada tipo y se detiene si no encuentra una frase o una palabra.

**3. Previa a 360 px y hoja de contacto.** Se aprueba el montaje antes del render final.

```bash
python3 scripts/subs_inversos.py video.mp4 palabras.json previa.mp4 --previa --desde 7.4
python3 scripts/subs_inversos.py video.mp4 palabras.json --hoja hoja.jpg --cada 0.5 --desde 7.4
```

`--desde` es el segundo en que acaba el gancho. Mira la hoja con estas preguntas: ¿hay palabras que no se leen sobre algún plano? ¿alguna palabra larga toca el borde? ¿las mayúsculas caen en frases enteras? ¿las palabras de carga son las que de verdad cargan?

**4. Render final.** Conserva resolución, cuadros por segundo y audio del video, y sale sin metadatos.

```bash
python3 scripts/subs_inversos.py video.mp4 palabras.json final.mp4 --desde 7.4
```

Para la réplica del original: añade `--identidad referencia`.

## Ajustes que sí conviene tocar

Los valores entre paréntesis son cine / referencia. Cualquier opción escrita a mano manda sobre la identidad.

| Opción | Valor | Cuándo cambiarla |
|---|---|---|
| `--y` | 0.50 | Si el rostro del personaje queda justo al centro en todo el video, sube a 0.42 o baja a 0.58. Una sola altura para todo el video. |
| `--tam` | 0.094 / 0.103 | Cuerpo de letra entre ancho del cuadro, medido en vertical. En 16:9 empieza en 0.05 y ajusta con `--cuadro`. |
| `--tracking` | −0.045 / −0.055 | Espacio entre letras, en cuerpos. Con otra fuente, apriétalo hasta que las letras casi se toquen. |
| `--pausa` | 0.12 | Silencio a partir del cual se limpia la pantalla. Súbela a 0.2 si parpadea con una voz muy pausada. |
| `--retraso` | 0.03 | La palabra entra con la voz o un cuadro después. Nunca antes: se siente adelantada. |
| `--escala-mayus` | 1.75 / 1.03 | Tamaño de las frases-tesis respecto a la letra normal. League Gothic es angosta; por debajo de 1.5 pierde fuerza. |
| `--neon` | 1.0 / 0 | Fuerza del resplandor. Entre 0.6 y 1.0; con 0 vuelve la diferencia sin luz. |
| `--velo` | 0.80 / 0 | Cuánto se apaga la imagen alrededor. Es lo que hace brillar el neón sobre planos claros. |
| `--tope` | 0.24 / 1 | Luz del plano dentro de la letra. Súbelo a 0.36 para que se vea más el plano; bájalo a 0.15 para una letra más blanca. |
| `--grano` | 0.03 / 0 | Igualalo al grano del video; con metraje limpio y digital, 0.015. |
| `--golpe` | 1.0 / 0 | Golpe de luz de mayúsculas y palabras de carga. Con 0 entran por corte seco. |
| `--color-clave` | `#FF2A1F` | Color de acento de la serie. |
| `--tinte` | `#FFFFFF` | Color de la letra y de su luz. |
| `--seguro` | 1.0 | Solo en la réplica. El inverso de un gris medio es otro gris medio y la palabra desaparece. Solo en ese caso (fondo de brillo medio y sin color) la palabra pasa a clara o a casi negra. Con 0 se apaga. |
| `--fuente`, `--fuente-mayus` | según identidad | Aceptan la ruta de cualquier .ttf. |

Los demás valores (`--sombra`, `--sombra-largo`, `--sombra-suave`, `--grosor`, `--blanco`, `--borde`, `--suavizar`) vienen de la identidad; en la réplica salen de ajustar el motor contra cuadros del original. No los muevas sin comparar con `--cuadro`.

## El efecto base en otras herramientas

Estas recetas dan la ventana en diferencia (el efecto de la referencia). El neón se pone aparte: una copia de la palabra en blanco, difuminada, debajo de la capa en diferencia no sirve (se invertiría); va encima, recortada para que no entre en la letra, sobre un plano oscurecido en esa zona. Lo más simple es quemar el subtítulo con el motor. La receta de CapCut está deducida de las medidas, no probada dentro de CapCut.

- **CSS (HyperFrames, Remotion):** un elemento con `mix-blend-mode: difference`, `color: #f7f7f7`, y la sombra dentro del mismo elemento como `text-shadow` apilado en gris: `1px 1px #333, 2px 2px #333, …` hasta el largo de la sombra. No uses `drop-shadow` negro: en diferencia el negro no se ve.
- **ffmpeg:** renderiza la capa (letras claras y sombra gris sobre negro) como video y combínala con `blend=all_mode=difference`.
- **CapCut, Premiere, After Effects:** texto claro con sombra blanca a baja opacidad (20 %), ángulo de 45° hacia abajo a la derecha, distancia corta; luego modo de fusión «Diferencia» sobre la capa completa (en CapCut, conviértela antes en clip compuesto). Sin animación de entrada. Una palabra por clip.

## Antes de entregar

- Una palabra por cuadro en todo el video; ninguna antes de su voz.
- Pantalla limpia en las pausas y durante el gancho.
- Mayúsculas solo en frases completas y por debajo de un tercio del total.
- Palabras de carga contadas: pocas, y cada una es la palabra que resume su idea.
- Todas las palabras se leen en movimiento, no solo en la hoja: revisa los planos de tono medio, los muy cargados y los cortes rápidos. Las letras chicas sobre planos claros y con mucho detalle son las que más sufren; ahí baja `--tope` o sube `--velo`.
- Ninguna palabra pasa de 92 % del ancho (el motor encoge las que se pasan).
- Dentro de las letras normales se ve el plano invertido. Si la letra sale de un color plano, la fusión no es diferencia.
- El rojo solo aparece en las palabras de carga.
