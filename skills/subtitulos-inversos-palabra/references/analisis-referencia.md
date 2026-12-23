# Análisis de la referencia: subtítulos

Reel de @mentestory sobre Black Clover, publicado el 27 sep 2026. 720×1280, 30 cuadros por segundo, 108.1 s. Medido el 22 dic 2026 sobre el archivo, cuadro por cuadro. El subtitulado ocupa de 7.7 s al final; antes va el gancho de texto apilado.

## Cómo se midió

- Franja del subtítulo recortada en los 3 242 cuadros y leída con OCR para ubicar palabras y mayúsculas.
- Tiras cuadro a cuadro de tres tramos (14.3–17.5 s, 37.0–40.2 s, 55.0–58.2 s) leídas a ojo para los tiempos exactos.
- Transcripción con tiempos por palabra para comparar voz y pantalla.
- Prueba del color: se pintó la misma palabra con el motor de esta skill 130 px arriba de la original, en el mismo cuadro. Tono, tamaño y peso coinciden en los cinco cuadros comparados.

## Medidas

| Rasgo | Valor |
|---|---|
| Palabras en pantalla | 1 |
| Altura de la línea | centro de la x a 50 % del alto |
| Tipografía | sans geométrica gruesa; Poppins Bold con espaciado de −0.055 y trazo algo engordado coincide |
| Cuerpo | 0.103 del ancho del cuadro (74 px en 720; 111 px en 1080) |
| Mayúsculas | cerca de 3 % más grandes |
| Palabra más ancha vista | «OPORTUNIDAD», cerca de 90 % del ancho, sin partirse |
| Fusión | toda la capa en modo diferencia: resultado = valor absoluto de (fondo − capa), por canal |
| Sombra | dentro de la capa, gris de 20 %; la letra arrastrada 9 a 10 px en diagonal (en 720), apenas difusa |
| Letra | nivel de 97 % dentro de la capa; borde suave de 1 a 2 px |
| Entrada y salida | corte seco, un cuadro |

### Color: tres casos medidos

| Fondo | Letra |
|---|---|
| rojo muy oscuro (38, 4, 21) | menta clara, cerca de (217, 251, 234) |
| azul marino | crema |
| rosa casi blanco | verde casi negro |

Sobre un fondo con dos zonas, la palabra sale partida en dos colores («TODOS» dorada a la izquierda y oscura a la derecha). Es parte del estilo.

### Tiempos, tramo 14.3–17.5 s (número de cuadro)

| Palabra | Entra | Sale | Cuadros |
|---|---|---|---|
| pero | 432 | 439 | 7 |
| que | 439 | 444 | 5 |
| en | 444 | 448 | 4 |
| realidad | 448 | 459 | 11 |
| habla | 459 | 467 | 8 |
| de | 467 | 472 | 5 |
| lo | 472 | 476 | 4 |
| difícil | 476 | 485 | 9 |
| que | 485 | 490 | 5 |
| es | 490 | 495 | 5 |
| seguir | 495 | 506 | 11 |
| intentándolo | 506 | 525 | 19 |
| (limpio, pausa) | 525 | | |

Dentro de la frase no hay un solo cuadro vacío. Tras «intentándolo» la pantalla queda limpia hasta la siguiente frase.

### Pausas, tramo 37.0–40.2 s

| Palabra | Entra | Sale | Limpio después |
|---|---|---|---|
| UN | 1110 | 1113 | 0 |
| TRABAJO | 1113 | 1125 | 5 cuadros |
| UNA | 1130 | 1137 | 0 |
| RELACIÓN | 1137 | 1149 | 26 cuadros |
| UNA | 1175 | 1182 | 0 |
| OPORTUNIDAD | 1182 | 1200 | sigue limpio |

La pantalla se limpia en cada coma hablada, aunque el silencio dure 0.17 s.

### Voz contra pantalla

En tres arranques tras silencio donde la voz se distingue bien de la música, la palabra entra entre 0 y 4 cuadros alrededor del arranque de la voz. La regla práctica: con la voz o un cuadro después.

### Frases en mayúsculas (6, cerca de 78 de 265 palabras)

1. «porque empieza sin aquello que todos creen necesitar para llegar lejos»
2. «un trabajo, una relación, una oportunidad, un sueño»
3. «no todos empezamos desde el mismo lugar»
4. «quizá tú necesitas más tiempo… quizá te ha tocado esforzarte mucho más por cosas que a otros les llegaron fácilmente»
5. «no tienes que avanzar al mismo ritmo que los demás para saber que estás avanzando»
6. «porque tu historia no tiene que parecerse a la de nadie más»

Son la tesis, la lista de ejemplos y los consuelos. El planteamiento, las transiciones y el llamado a comentar van en minúsculas.

## La fusión, medida

Se tomaron las 40 palabras que aparecen justo después de un cuadro limpio y se comparó cada píxel con el del cuadro anterior, canal por canal.

| Valor del fondo (0 a 255) | Bajo la letra | Bajo la sombra |
|---|---|---|
| 8 | 239 | 44 |
| 40 | 210 | 26 |
| 72 | 179 | 25 |
| 104 | 146 | 52 |
| 136 | 110 | 83 |
| 200 | 45 | 148 |
| 232 | 21 | 180 |
| 248 | 8 | 194 |

Bajo la letra el resultado es 247 menos el fondo: diferencia con una capa a 97 % de blanco. Bajo la sombra baja hasta el valor 52 y vuelve a subir: diferencia con un gris de 52 sobre 255, el 20 %. No hay sombra negra ni resplandor aparte.

La primera versión de la skill leyó ese efecto como «color inverso con sombra negra y resplandor» y por eso no se parecía. Los valores actuales del motor salen de ajustarlo contra cuatro cuadros del original (palabras «Black», «pero», «TRABAJO» y «QUIZÁ») pintando sobre el cuadro limpio anterior.

El tono en el original no tiene bordes duros, en parte por la compresión del video; el motor lo imita fundiendo el color unos píxeles.

## Sonido (medido con rea-video, sin modelo de imagen)

- Música de fondo a 128 BPM, en fa mayor. La herramienta la detecta desde 7.0 s, donde termina el gancho; falta confirmar de oído si antes hay otra base.
- Voz en off sobre 46 % de la duración; la herramienta la clasifica como voz sintética (64 % de probabilidad).
- 7 efectos, pocos y motivados: un barrido en 6.0 s antes del último bloque del gancho; golpes cortos al entrar tres palabras clave (47.9, 89.0 y 89.9 s) y una campanilla en 86.8 s; un clic y un barrido en los cortes de 91.1 y 104.1 s.
- Los cortes no van al compás: 28 % caen en un tiempo de la música, contra 18 % por azar.
- La herramienta sin modelo de imagen clasificó los planos como «IA o 3D»; a la vista son clips de anime.

## Lo que no se midió

- Niveles de mezcla entre voz, música y efectos.

- Los límites exactos de cada frase en mayúsculas salen del OCR, que falló en parte de los cuadros; el inicio o el final de alguna puede variar una o dos palabras.
