---
name: produccion-audiovisual
description: Monta, anima, mezcla, corrige color, renderiza y verifica videos con las herramientas existentes, especialmente HyperFrames y Tesseract. Úsala para producción audiovisual o correcciones de música, voz, formato, plano, subtítulos o efectos. No elige un género, paleta, tipografía, banda sonora ni tono emocional; recibe esas decisiones del brief o de una skill de estilo.
---

# Producción audiovisual

Convertir una dirección aprobada en un video editable, reproducible y revisable. Esta skill reúne operación y oficio técnico; funciona con distintos géneros y marcas. La voz, identidad, formato y atmósfera provienen del encargo. Conservar el expediente, renderer, versiones y autorizaciones vigentes; `content-motion-studio`, si está disponible y el proyecto lo requiere, mantiene el contrato existente. No crear otra cola.

## Elegir la tarea

- **Retomar, corregir o exportar:** [operación y entrega](references/OPERACION-Y-ENTREGA.md). Un dueño por maestro, entradas verificadas y procesamiento sólo de capas afectadas.
- **Montaje, animación, máscaras, color o efectos:** [composición y color](references/COMPOSICION-Y-COLOR.md) y [herramientas por tarea](references/HERRAMIENTAS.md). Leer el contrato de la herramienta antes de editar sus fuentes.
- **Voz, música, SFX y mezcla:** [audio](references/AUDIO.md). Conservar el literal y los archivos aprobados; escuchar/analizar y medir el resultado.
- **Render, rendimiento o recuperación:** [render y recuperación](references/RENDER-Y-RECUPERACION.md). Conciliar procesos y salidas antes de reintentar.
- **Revisión y cierre:** [QA y aceptación](references/QA-Y-ACEPTACION.md). Separar implementación, comprobación y aprobación humana.

Antes de un render largo con una receta nueva, comprobar una muestra representativa en movimiento y mezcla. Reutilizar una prueba válida; no añadir aprobaciones si la acción ya está autorizada. Medir el trabajo reciente para estimar tiempos. Un PID o un filtro configurado no acreditan progreso ni calidad.

## Cambios acotados

`python scripts/plan_invalidacion.py --json musica` muestra dependencias sin editar archivos. Sólo música/SFX conserva el video; una nueva voz afecta alineación, subtítulos, cortes y mezcla; formato afecta el layout; un efecto o plano localizado afecta sus ventanas y uniones. Combinaciones de cambios se resuelven juntas. El script planifica, no renderiza ni autoriza regeneraciones.

No cambiar duración, guion, voz, cuentas, modelo o herramienta por una instalación. Los servicios pagados y la publicación usan su autorización específica. La corrección y el QA son proporcionales al cambio; conservar fuentes, versiones anteriores y evidencia válida de lo intacto.

## Estilo y capacidades

Elegir composición, encuadres, cámara, transiciones, textura y sonido por su función. No aplicar una LUT, grano, glitch, vibración, fuente o whoosh a todos los encargos. Si se solicita un efecto concreto, abrir la referencia y verificarlo en movimiento. Cumplir la preferencia de la pieza, incluido un plano limpio cuando aporte más.

Las skills especializadas se cargan sólo para la tarea necesaria; no reemplazar HyperFrames/Tesseract ni copiar sus plugins en este paquete. Su disponibilidad y capacidades deben verificarse en el perfil activo. Un PNG, un script o un proyecto vacío no acreditan animación exportada.

## Entrega y mantenimiento

MP4 real, editable y dependencias, versión/hash, fuentes/créditos y cobertura de revisión. Comprobar textos, rostros, cortes, negros, sincronía y mezcla final, además de metadatos/decode. No prometer calidad emocional o plazos fijos por pasar controles técnicos.

`python scripts/validar_skill.py <carpeta> --comparar <fuente>` valida enlaces y archivos esperados de una instalación. Al actualizar, comprobar Codex y los perfiles Claude realmente usados; copiar archivos conciliados con respaldo y conservar extras ajenos. No sincronizar cuentas/configuración ni otras skills por efecto de esta guía.
