# Herramientas por tarea

Leer sólo las skills necesarias del perfil activo. Estas referencias son nombres de capacidades existentes, no dependencias que se instalen o autentiquen automáticamente.

| Trabajo | Entrada pertinente |
|---|---|
| Contrato/estructura/timeline HF | `hyperframes`, `hyperframes-core` |
| Timeline legible en Studio | `hyperframes-studio` |
| Dirección/composición general | `hyperframes-creative`; el brief tiene prioridad sobre house-style |
| Animación, máscaras y cámara | `hyperframes-animation`, `hyperframes-keyframes` |
| Buscar un componente/overlay existente | `hyperframes-registry` antes de programarlo desde cero |
| Audio ya colocado, automatización y ducking | `hyperframes-audio` |
| Validar, preview, render y diagnóstico | `hyperframes-cli` |
| Escena nativa Tesseract con capas/cámara/tipografía | `tesseract-motion` |
| Montaje, color, sonido y proyecto Tesseract | `tesseract-video` y su referencia de color |
| Construir una interfaz de editor `.tsrct` | `tesseract-editor`: no es la ruta para animar fotos directamente |
| Diseño sonoro/banco de efectos | `sound-effects`, sólo las categorías pertinentes |
| Medición/análisis sonoro | Earshot disponible por MCP o CLI local documentado |
| Cortar material existente | `video-use`, si está instalada y corresponde al proyecto |

HyperFrames conserva el proyecto HTML/GSAP editable; Tesseract puede exportar escenas para integrarlas en ese montaje sin sustituirlo. FFmpeg sirve para acabado, mezcla, recortes y parches verificados; no atribuir una animación a Tesseract si no existe su proyecto/export real.

Un default de kit sonoro, paleta, grano, resolución o tipografía del proveedor no reemplaza decisiones humanas. No cargar todas las skills ni activar modelos/servicios por su mera existencia. Si una capacidad no está en Cliente pero sí en Codex, conservar ese reparto o informar el faltante; no asumir conexiones compartidas.
