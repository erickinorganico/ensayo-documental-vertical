---
name: vhs-filtros-analogicos
description: Pone looks analógicos (VHS gastado, puntos de tele, glitch en los cortes, rayones, fugas de luz) a videos ya montados de Pensamientos Inorgánicos, por código y con el motor original de VHS Productions.
---

# Filtros analógicos para Pensamientos Inorgánicos

Motor: github.com/dmitrykurash/vhs-productions (MIT, de Dmitry Kurash), el mismo de https://www.vhs.productions. 69 filtros. Esta skill lo corre en un Chrome sin ventana, sin abrir el editor, y agrega lo que al editor le falta para PI:

| Editor del sitio | `scripts/vhs_pi.mjs` |
|---|---|
| Recorta cerca de 19 % de cada video subido (corta textos) | Cuadro completo |
| El glitch va en un ciclo contra videos de muestra | El glitch cae en los cortes reales del video, entre las dos tomas |
| Una fuga de luz cada segundo | Solo en los instantes que se piden |
| Un look para todo el video | Un look por tramo, con transición entre looks |
| 30 fps, máximo 120 s | Los fps del original, sin límite de duración, audio intacto |

## Uso

```bash
node scripts/vhs_pi.mjs --lista                                   # looks guardados
node scripts/vhs_pi.mjs v.mp4 hoja.jpg --look pi-gancho,pi-cuerpo --hoja 1.2,8.2   # una fila por look, para elegir
node scripts/vhs_pi.mjs v.mp4 previa.mp4 --plan plan.json --previa                 # 360p
node scripts/vhs_pi.mjs v.mp4 final.mp4 --plan plan.json                           # tamaño original
node scripts/vhs_pi.mjs v.mp4 final.mp4 --look "#A13+C08?A13.track=0.2"            # dirección suelta del sitio
node scripts/vhs_pi.mjs ref.mp4 --sitio "#A08+...?footage=m-eye" --cuadros 90      # réplica de un enlace con su muestra
```

La primera vez clona el repo, instala y prepara texturas (un par de minutos). Busca el repo en `--repo`, `VHS_REPO`, `E:/PensamientosInorganicos/Herramientas/vhs-productions` y `~/vhs-productions`. Requiere Node 22, ffmpeg y Chrome o Edge.

Opciones: `--cortes 1.8,3.2 | auto | auto:0.4 | no` · `--fugas 3.2,8.7 | no | segundo` (sin la opción, una por segundo, como el sitio) · `--luz 1.25` · `--mira x,y` (0 a 1, a dónde apunta la cámara al acercarse) · `--desde`, `--hasta` · `--ancho` · `--crf` · `--hilos` · `--margen 1` (el recorte del sitio).

`plan.json` (lo que ningún tramo cubre queda limpio):

```json
{ "tramos": [
    { "de": 0,   "a": 1.8, "look": "pi-gancho" },
    { "de": 1.8, "a": 7.5, "look": "pi-cuerpo" },
    { "de": 7.5, "a": 8.7, "look": "pi-fosforo", "mira": [0.54, 0.55] } ],
  "cortes": [1.8, 3.2, 7.5], "fugas": [3.2] }
```

`look` acepta un nombre de `scripts/looks.json` o una dirección `#...` copiada del sitio. Conviene dar los cortes a mano desde el montaje: el detector confunde destellos y texto que entra.

## Looks de PI

| Look | Para qué |
|---|---|
| `pi-gancho` | Primeros segundos y frases-tesis. La receta del enlace, alejada del vidrio |
| `pi-cuerpo` | Tramos largos con subtítulos. Textura baja, sin banda de cinta rota |
| `pi-celuloide` | Recuerdo y melancolía: grano, rayones, sin cinta ni tele |
| `pi-fosforo` | Acercamiento a los puntos de la tele: una cara, un ojo, una palabra. De 1 a 2 s, siempre con `mira` |
| `pi-quiebre` | Golpe de 0.5 a 2 s en el dato duro o el giro |
| `monitor-ambar` | Tecnología, IA, datos. Corte con estática. `green` en vez de `amber` para verde |
| `blanco-y-negro` | Manifiesto, cita fuerte. El rojo casi desaparece: texto en blanco |
| `senal-debil` | Soledad, distancia. El corte rueda como tele sin sincronía |
| `apagar-encender` | Cambio de capítulo: la tele se apaga y enciende en la toma nueva |
| `enlace` | La receta original. No se reconoce la imagen: solo textura |

## Los 69 filtros

`scripts/catalogo.json` trae los 69 con 114 versiones: nombre en español, qué hace, dirección, luz y punto de mira. Leerlo antes de proponer looks y ofrecer opciones de todos los grupos, no solo VHS. Para verlos sobre un video:

```bash
node scripts/vhs_pi.mjs v.mp4 carpeta --catalogo scripts/catalogo.json --desde 5 --hasta 7 --cortes 6
```

Escribe un mp4 y un jpg por versión, y si se corta sigue donde se quedó.

## La receta de referencia, desarmada

`#A08+A13+E03+D04+C08+C09+C10?footage=m-eye`, todo en sus valores de fábrica. Orden físico: señal → cinta → tubo → corte → película → luz.

| Capa | Qué hace el código | Valor | Ajuste que más cambia |
|---|---|---|---|
| A08 Snow | Ruido nuevo en cada cuadro, sumado a la señal antes del tubo | 0.3 | `snow`: arriba de 0.15 ensucia caras |
| A13 VHS tape | Mueve cada línea en horizontal, color más tosco y corrido, negros fríos levantados, banda rota que sube. El patrón cambia cada 2 cuadros | cinta 0.9, seguimiento 0.35 | `track`: es la banda que rompe el texto; 0 en tramos con subtítulos |
| E03 Portable set | Dibuja la imagen con celdas rojas, verdes y azules; `closer` acerca la cámara al vidrio | closer 0.6, depth 1 | `closer`: 0 se lee todo, 0.18 cara reconocible, 0.6 solo puntos |
| D04 Glitch | 10 cuadros, 4 antes del corte y 6 después. Bandas y bloques que pasan a la otra toma; 2 cuadros antes asoma la nueva y al segundo cuadro regresa la vieja | amount 1 | `slow` lo alarga |
| C08 Grain, dust | Grano fotografiado cada 2 cuadros, polvo, hoja de rayones que se mueve cada 0.4 s, viñeta, parpadeo | grano 1, viñeta 0.55 | `vignette`: oscurece mucho en vertical |
| C09 Rough wear | Rayones claros y oscuros, líneas verticales | 0.9 | arriba de 0.6 compite con el texto |
| C10 Light leak | Mancha blanca → amarilla → naranja → roja desde un borde, dura 6 cuadros | 0.8 | Máximo 2 o 3 por video, sobre un corte |

Por qué se siente real: las fallas pasan **antes** del tubo (los puntos brillan sobre la imagen ya dañada) y la suciedad de película va **después**. Si se invierte, parece plantilla. Los filtros que imitan la misma pieza no se suman: gana el último (dos tubos, dos cámaras).

## Reglas para PI

1. El filtro va sobre el máster, después del montaje y **antes** de los subtítulos inversos (`subtitulos-inversos-palabra`), que necesitan leer la imagen final. El texto grande sí puede ir quemado: recibe el neón del tubo.
2. No poner el mismo look de principio a fin. Fuerte en gancho y giros, `pi-cuerpo` en lo demás.
3. No todos los cortes llevan glitch: con cortes cada segundo, dejar 1 de cada 3 o 4 en la lista `cortes`. En `pi-cuerpo` ya va a 0.6.
4. El look oscurece. Los looks traen su `luz`; si el metraje ya es oscuro, subirla de 0.2 en 0.2.
5. Nunca una fuga encima de la palabra clave: entra en el corte y se va en 6 cuadros.
6. Hoja a 720 de ancho para juzgar: a 360 los puntos del tubo se ven distintos que en el final.
7. Cada glitch o fuga pide su sonido (ver `montaje-sonoro`): esta skill no toca el audio.
8. Previa a 360 primero; 1080 con visto bueno.

## Avisos

- Velocidad medida en la nube (2 núcleos, sin tarjeta gráfica): 0.46 s por cuadro a 360×640 y 1.1 s a 720×1280 y 1080×1920; un minuto a 30 fps en 1080 son unos 33 min. Con tarjeta gráfica debería bajar; sin medir. En Windows no se ha probado.
- El grano pesa: con `--crf 17` (defecto) salen unos 60 Mb/s a 720. Para redes, `--crf 22` a 24.
- El motor dibuja dentro de un tubo de baja resolución: la imagen siempre sale más suave que el original.
- El reloj de los filtros es de 30 por segundo; con videos de 24 o 60 fps se ajusta solo.
- Glitch entre un tramo con look y uno limpio: no hay (corte seco).
- Los 69 filtros funcionan. Particularidades:
  - F01, F04, F05 y F06 leen el video directo: van solos (o primero, y solo con otros de película después). F06 trae su propia imagen, no usa el video.
  - B12 y B14 son tomas armadas por el motor: `luz` y `mira` no les hacen efecto, y B12 es el más lento (varios segundos por cuadro sin tarjeta gráfica).
  - E07 mete el video en la foto de un lugar (`place=wall|shop|arcade|scope|dash`); cada pantalla es 4:3 y muestra el centro del video. `luz` 1.4 a 1.7; con `mira` se mueve la cámara a los lados.
  - Los de película solos (B01 a B06, C01, C02, C06 a C10, F03) van directo sobre el video, sin tubo debajo, y conservan mejor la nitidez.
- Una dirección es `#<id>+<id>?<id>.<ajuste>=<valor>`; solo se escriben los ajustes distintos al defecto. Primero los filtros de señal (A, D, E), luego los de película (B03, C08, C09, C10); si van al revés, el motor los reacomoda y avisa.
- Editor visual para probar a mano: `npm start` en el repo abre http://127.0.0.1:5174; la dirección que quede en la barra se pega en `--look`.
- Catálogo completo: `docs/filters.json` del repo. Otras transiciones: D05 rodada, D07 apagar y encender, D09 estática, D10 corte de cinta; basta cambiar el id en la dirección.
