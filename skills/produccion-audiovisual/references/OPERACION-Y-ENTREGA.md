# Operación y entrega

## Entradas y ownership

Leer continuidad y autorización. Identificar maestro, dueño, versión y último recibo. Revisar procesos propios, salidas y progreso real antes de ejecutar; un PID viejo no acredita actividad. Si otro operador trabaja la misma capa, conservar su ownership y coordinar el relevo autorizado.

Registrar en el contrato/manifiesto existente rutas, SHA y duración de guion aprobado, voz, alineación, música, fuentes, referencias y máster; resolución/fps y versión de herramienta. Un cambio actualiza primero la entrada vigente y sus dependencias. No generar voz antes de resolver el guion cuando el encargo exige revisión previa. No mantener una timeline con voz antigua como si fuera la versión actual.

Antes de exportar comprobar formato y duración de la raíz real. Si hay una exportación obsoleta activa, conciliar ID, dueño y estado; detener únicamente un trabajo propio/autorizado por el mecanismo permitido. No duplicar un export encima ni cancelar tareas ajenas.

## Piloto y tiempos

Para una técnica no probada o cambio de alto riesgo, usar un piloto breve que incluya el caso difícil: máscara, corte interno, silencio, efecto y su mezcla. Revisar entrada/medio/salida y cuadros consecutivos. El largo del piloto depende del caso; no imponer una ronda o duración fija.

Reutilizar pruebas con entradas y receta idénticas. Un ajuste sólo de audio no obliga a otro piloto visual. Si falta una decisión humana necesaria, mostrar el resultado concreto; una autorización válida ya recibida no se solicita de nuevo y el tiempo transcurrido nunca la sustituye.

Dar ETA sólo desde una medición reciente de ese equipo/receta. Separar composición, proceso y QA pendientes. Avisar al detectar un bloqueo significativo con última evidencia y próxima acción concreta, sin afirmar avance por un PID.

## Dependencias y trabajo incremental

| Cambio | Rehacer | Conservar si sigue válido |
|---|---|---|
| Música o SFX | Mezcla y remux de audio | Video por copia y QA visual |
| Voz o retiming | Alineación, captions, cortes anclados, silencios y mezcla; tramos visuales afectados | Fuentes/escenas sin dependencia del reloj cambiado |
| Formato | Composición/layout y render del nuevo formato | Guion, voz, música y selección de fuentes |
| Efecto localizado | Ventanas/GOP o segmentos afectados, desde una base sin el defecto | Resto y audio aprobado |
| Plano o color de una fuente | Tramos de esa fuente | Otras tomas y capas |

La huella de salida incluye entradas transitivas, receta y versión/opciones. Igual número de cuadros no demuestra una salida vigente. Si se combinan cambios, una capa invalidada no puede figurar simultáneamente como reutilizable. `scripts/plan_invalidacion.py` ayuda a calcularlo; el contrato y las dependencias reales mandan.

Verificar lo afectado **y las uniones**. Citar QA anterior de capas idénticas. Un reemplazo de fuente exige volver a examinar su encuadre/color; no heredar ciegamente el tratamiento del plano sustituido.

## Incertidumbre y bloqueos

Ante timeout, conciliar el mismo ID, log, salida parcial y recibo antes de repetir. No duplicar una generación o subida incierta. Un rechazo del proveedor no se evade. Si una herramienta no puede ejecutar una operación, conservar el resultado/script revisable y usar el operador autorizado, sin cambiar cuentas, permisos o backend para rodear el bloqueo.

Medir disco/CPU/GPU antes de un trabajo pesado. Limitar concurrencia sobre el mismo equipo según evidencia. No consumir la entrega explorando todos los repos o reescribiendo infraestructura cuando existe una ruta probada suficiente.

## Entrega

Guardar en el expediente archivo, hash, duración/frames, editable, dependencias, fuentes, cambios y comprobaciones. Distinguir **implementado**, **verificado** y **aprobado por la persona**, con cobertura real del muestreo/escucha. Publicar requiere su autorización y la identidad del destino; una skill instalada no las concede.
