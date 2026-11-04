# Composición, movimiento y color

## Montaje y fuentes

Elegir tramos tras abrir cuadros reales, incluyendo cortes internos. Buscar texto quemado, logos/reseñas, negros, barras, planos ajenos al relato y repeticiones de la misma imagen entre archivos distintos. Una ficha/nombre no demuestra lo que muestra el clip. Usar la acción pertinente por secuencia; no exigir todos sus elementos en cada macro.

Registrar procedencia y obligaciones. No eliminar marcas para fingir una fuente limpia: escoger otra toma o resolver su uso autorizado. Créditos visibles según licencia/brief, sin imponer rótulos decorativos de procedencia en cada plano ni borrar atribuciones obligatorias.

## Encuadre y tipografía

Componer para el formato real y sus zonas seguras. Verificar rostros/objetos/textos a lo largo de la toma, también después de cortes internos o movimientos. Un object-position inicial correcto puede fallar al final. No estirar un vertical para llenar un horizontal.

Usar la fuente, peso, licencia, cantidad de palabras y jerarquía aprobados para esa pieza. Citas completas, subtítulos y títulos son funciones distintas; no duplicar la misma frase entre capas. Para oclusión: fondo → texto → máscara móvil real, con reloj/encuadre idénticos y bordes revisados al inicio/medio/final.

## Motion y texturas

Todo efecto debe responder a una intención concreta. Abrir la referencia visual y distinguir tratamiento de elementos ajenos de la captura. Un plano puede quedar limpio. No convertir un componente disponible en una obligación por corte.

Composición determinista: tiempo de timeline, semillas fijas, sin relojes ocultos ni dependencias de playback. En una receta nueva comparar seek directo con reproducción secuencial al mismo instante. Guardar proyecto nativo y export en escenas 3D; cámara/paralaje por capas deben verse en movimiento.

Fugas `screen`/`add` en RGB/gbrp o RGBA con alfa correcto: el croma neutro YUV no es cero y puede producir magenta. Medir luma de placas de grano y abrir el resultado: un overlay configurado puede ser invisible. La cantidad de desgaste, vibración o cadencia la decide el brief; no se simula película por temblor automático.

## Color

Inspeccionar transferencia/gamut/rango de cada fuente; distinguir LUT técnica de look creativo. Normalizar una vez cuando proceda y hacer matching con comparativas del original al mismo tiempo. No aplicar una LUT de Log a SDR ni fingir detalle HDR desde SDR. Conservar iluminación intencional y proteger pieles, negros y altas luces.

Usar el tratamiento nativo previsto por el renderer. En HyperFrames, seguir `media-treatment` y su contrato; no hornear filtros CSS incompatibles. En Tesseract, seguir su referencia de color y esquema instalado. Si el brief excluye películas/pinturas/animaciones ya acabadas, respetarlo. No existe una paleta o LUT universal de esta skill.
