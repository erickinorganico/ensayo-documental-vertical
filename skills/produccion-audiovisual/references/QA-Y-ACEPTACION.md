# QA y aceptación

## Del archivo real

- Metadatos: dimensiones, FPS, cuadros, duración, pistas/canales y relación con el contrato vigente.
- Decode: sin errores en el material nuevo; conservar evidencia válida de lo idéntico y verificar siempre las uniones del acabado nuevo.
- Imagen: abrir inicio/cierre, beats y riesgos en MP4 final. Buscar rostros recortados, texto ilegible o duplicado, fuentes incorrectas, halos de máscara, planos repetidos, logos/reseñas ajenos y negros. Detecciones automáticas producen candidatos: una pausa negra intencional no es un fallo.
- Movimiento: revisar cuadros consecutivos o reproducción de entrada/medio/salida de máscaras, cámaras, overlays y transiciones. Una contact sheet aislada no detecta temblor o estelas.
- Color: comparar originales/finales al mismo tiempo por fuente y en cortes. Proteger intención, piel, negros/altas luces y excepciones del brief; no dar un color por correcto por el hex o nombre de LUT.
- Audio: comprobar dicción pertinente, integridad del texto, sincronía y transiciones; escuchar/analizar ventanas representativas y medir LUFS, pico y clipping después de codificar. Declarar límites de escucha.

## Mediciones fiables

Decode completo/reloj común para correlación de audio; clipping estéreo nativo; luma real de placas; RGB/RGBA para fugas; detección de scene combinada con cuadros para cortes. En uniones: cuadros/PTS, reloj de audio y frames copiados del sufijo. No promover un candidato de detector a fallo sin revisar el contexto.

Si cambió sólo una capa, repetir su QA y el de sus uniones; citar hash y recibo de capas intactas. Una prueba no se reutiliza tras cambiar su receta o inputs. Un test sintético comprueba el código, no la emoción de un video.

## Tres estados

1. **Implementado:** existen fuentes y export del cambio.
2. **Verificado:** se inspeccionó/analizó una cobertura descrita del archivo exacto; detallar muestreo frente a reproducción completa.
3. **Aprobado:** decisión humana vinculada a esa versión y alcance.

Un PASS técnico no crea el tercero. No declarar entrega por PID, lint, metadata o script sin ejecutar. Mantener originales, editable, licencias/créditos y hashes. La autorización de publicar es distinta de la aprobación del montaje.

## Scripts y mantenimiento

Revisar sintaxis de scripts nuevos antes de una operación larga. `py_compile` para Python; `System.Management.Automation.Language.Parser.ParseFile` para PowerShell. Usar `${variable}:` si siguen dos puntos. Una corrección de sintaxis no obliga a renderizar otra vez el video.

Validar enlaces y archivos esperados de cada copia de skill. Los escenarios de `evals/evals.json` describen comportamiento esperado: una validación estructural o un selftest determinista no son evaluación con modelo ni producción audiovisual.
