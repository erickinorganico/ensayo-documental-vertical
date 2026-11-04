# Render y recuperación

## Antes de lanzar

Conciliar procesos y recibos de la pieza. Validar sintaxis y entradas, formato de raíz, duración disponible de cada medio, fuente/peso de tipografía, presupuesto de disco y versión/opciones reales del renderer. No duplicar un lote vivo ni modificar sus fuentes o raíz mientras lee.

Usar el renderer instalado y probado; consultar su skill/esquema local. Si cambia la versión, revalidar el caso afectado antes de repetir flags históricos. No parchear el renderer ni sustituir backend para evitar un bloqueo de permisos.

## Carga y caché

Raíces ligeras/segmentos reducen carga cuando la evidencia muestra demasiados reproductores o medios. Evitar empaquetar renders, temporales y cachés como assets. Si se usan hard links, un cambio del contenido desde el staging también modifica la fuente: no editar el asset enlazado allí.

Fijar todos los inputs transitivos, receta, versión y opciones en la huella. Una caché se reutiliza con huella coincidente, cuadros esperados y decode válido. Misma duración no acredita vigencia. Una salida incierta u obsoleta se preserva para conciliación; no se sobreescribe por un reintento ciego.

## Cambios localizados

Audio aparte: reemplazar/muxear sólo audio si imagen y timing siguen iguales. Para un efecto/plano, renderizar el tramo o GOP necesario y copiar el resto cuando los parámetros y keyframes lo permiten. Trabajar desde una base sin el defecto horneado. Reescalar un formato o cambiar un reloj global requiere recomponer lo afectado, no aplicar un parche incompatible.

Verificar sumas de cuadros, PTS, duración y audio en cada unión. Un prefijo/sufijo concat puede adelantar audio aunque la duración total parezca correcta. Inspeccionar cuadros antes/durante/después de la unión y comparar partes copiadas por hash/decodificación según el cambio. No unir codecs/resoluciones/FPS incompatibles por stream copy.

## Progreso y reintentos

Observar frames/log recientes, no sólo PID. Limitar workers, CPU y procesos de extracción según la medición local; medir mientras otro trabajo pesado cambia el rendimiento no permite una ETA estable. Si se necesita un proceso persistente autorizado en Windows, lanzarlo oculto y registrar ID/log/ownership; no crear una recurrencia por ello.

Ante error, identificar extracción, carga, captura, codificación, mezcla o permisos antes de cambiar parámetros. Tras un timeout incierto conciliar el mismo trabajo. Evitar rondas sucesivas de flags sin evidencia nueva. Los incidentes [versionados](INCIDENTES-VERSIONADOS.md) son casos documentados, no presets universales.
