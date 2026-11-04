# Incidentes versionados: orientación para diagnosticar

Lecciones documentadas durante Dune y Día de Muertos en 2026. No son garantías sobre otras versiones, máquinas ni proyectos; verificar el renderer efectivo y sus logs.

- **HyperFrames 0.8.223, Dune:** una página con cientos de reproductores agotó recursos. Segmentos de escenas y fuentes recortadas redujeron carga; el límite útil observado de 35–36 videos/página no es una constante del producto. El empaquetado local también incluyó salidas y excedió el límite; una raíz ligera evitó copiar todo.
- **Rutas de rango/GPU:** en 0.8.223 (derivados Dune) y 0.9.6 (Día de Muertos), se documentó SwiftShader en rutas de rango `--start/--end` pese a la intención GPU. Se recuperó mediante raíces completas y ligeras sin rango CLI, comprobando D3D11/GPU en captura real. En el caso 0.9.6 se desactivó la captura experimental donde lo exigía la prueba. No trasladar flags entre versiones sin medición ni modificar paquetes para forzar resultados.
- **Temporal:** un trabajo concreto requirió aproximadamente 14 GB y falló con 5 GB libres. Medir espacio del caso actual; no convertir 14 GB en requisito universal.
- **Medición:** fast-seek AAC y fases de remuestreo produjeron falsos desfases; clipping medido sobre mono remuestreado produjo falsos positivos. Usar decode completo/reloj común y canales nativos.
- **Fuga magenta:** `screen` sobre YUV cambió una fuga ámbar. Mezclar RGB/gbrp y revisar la salida corrigió ese caso.
- **Empalme:** una unión TS adelantó 67 ms. Duraciones explícitas y verificación de cuadros/audio resolvieron la unión; no usar duración total como única prueba.
- **Corrección incremental:** cinco ventanas de efectos requirieron recodificar 25.833 s de GOP en 170.16 s, copiando resto y audio. Es evidencia de una estrategia eficaz, no una ETA prometida.
- **Skills divergentes:** cambiar una copia canónica no actualizó automáticamente el perfil productor. Comparar contenido y enlaces en cada destino efectivo, conservando backups y las personalizaciones conciliadas.

La prueba de rendimiento de un proyecto nuevo debe guardarse en su expediente; no contiene ni necesita películas, voz o historiales privados en este repositorio.
