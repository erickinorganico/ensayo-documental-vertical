# Estilos y producción audiovisual · Pensamientos Inorgánicos

El estilo decide la intención; la producción realiza y verifica el montaje. El conjunto separa ambas responsabilidades para Codex y Claude, conservando las referencias humanas y el café original.

| Petición | Skill de estilo | Ejecución común |
|---|---|---|
| Ensayo íntimo, reflexivo o melancólico | [pi-ensayo-reflexivo-melancolico](skills/pi-ensayo-reflexivo-melancolico/SKILL.md) | [produccion-audiovisual](skills/produccion-audiovisual/SKILL.md) |
| «Como Dune», ensayo serio cinematográfico | [pi-ensayo-cinematografico](skills/pi-ensayo-cinematografico/SKILL.md) | La misma producción común |
| Sólo mezcla, color, subtítulos, render o corrección | Conservar el estilo vigente del proyecto | produccion-audiovisual |
| Texto en pantalla al inicio de un reel o short | [gancho-texto-apilado](skills/gancho-texto-apilado/SKILL.md) | Trae su propio motor (Python y FFmpeg) |
| Subtítulo de una palabra al centro | [subtitulos-inversos-palabra](skills/subtitulos-inversos-palabra/SKILL.md) | Trae su propio motor (Python y FFmpeg) |
| «Como el café», Wikimedia Vertical | [ensayo-documental-vertical original](SKILL.md) | Conservar su flujo y herramientas |

## Qué aporta cada una

- **Reflexivo/melancólico:** continuidad del argumento, detalles humanos, presencia/ausencia/recuerdo, ritmo e intimidad; arco musical y silencios. No convierte mariachi, velas, duelo o Super8 en requisitos universales.
- **Producción:** montaje, máscaras, cámara, color, mezcla, SFX, dependencias, render incremental, recuperación y QA. No impone emoción, paleta, fuente o formato. Usa las skills HyperFrames/Tesseract/Earshot disponibles; no las instala ni conecta proveedores.
- **Gancho y subtítulo de texto:** neón blanco con letra transparente que deja ver el plano, un solo acento rojo y palabras sincronizadas con la voz. El gancho termina donde empieza el subtítulo. Cada una incluye fuentes OFL, y una segunda identidad (`referencia`) que reproduce las medidas del reel analizado. Requieren `pillow`, `numpy` y FFmpeg; transcribir la voz requiere además `faster-whisper`.
- **Dune:** preserva el tratamiento aprobado el31/oct/2026 y sus [referencias](skills/pi-ensayo-cinematografico/references/DUNE-V4-APROBADO.json), [recetas visuales](skills/pi-ensayo-cinematografico/references/RECETAS-VISUALES.md), [audio](skills/pi-ensayo-cinematografico/references/RECETAS-AUDIO.md) y [archivo](skills/pi-ensayo-cinematografico/references/ARCHIVO-Y-DEPENDENCIAS.md). El [código seleccionado](examples/dune-v4/README.md) y las recetas históricas son casos, no cuotas para otros géneros.

La dirección de Día de Muertos conserva el aprendizaje y sus límites en una referencia de pieza, sin distribuir la película, voz, música, capturas humanas o conversaciones privadas. Los cambios técnicos por capa se mantienen una sola vez en producción.

## Instalar o actualizar para Codex y Claude

Python3, desde el clon:

```powershell
# Instalación por proyecto: crea las carpetas hermanas.
python scripts/install_style.py

# Perfiles de usuario YA existentes. No crea ni autentica cuentas.
python scripts/install_style.py --skills-root "$env:USERPROFILE/.codex/skills" --skills-root "$env:USERPROFILE/.claude/skills" --skills-root "$env:USERPROFILE/.claude-cliente/skills" --update
```

La ruta Cliente sólo corresponde si ese perfil ya existe. En macOS/Linux usar los roots equivalentes existentes. `--update` conserva un respaldo por hash antes de reemplazar un archivo divergente; sin esa opción se detiene ante conflictos antes de copiar a ningún destino. Extras y otras skills no se borran. `--dry-run` comprueba los destinos sin escribir.

Los `--target .../pi-ensayo-cinematografico` históricos siguen funcionando e instalan las dependencias hermanas. Copiar sólo un SKILL.md rompe referencias y no es una instalación completa. Tras actualizar, la siguiente tarea debe leer la nueva entrada; una sesión vieja no demuestra por sí sola que adoptó el cambio.

```text
Usa pi-ensayo-reflexivo-melancolico para la dirección de este ensayo.
Usa produccion-audiovisual para ejecutarlo y verificarlo con HyperFrames/Tesseract.
Expediente: [ruta]. Guion y voz aprobados: [rutas y hashes].
Conserva el brief, las herramientas y las autorizaciones existentes.
```

Para Dune, cambiar sólo la skill de estilo del ejemplo. Para otro género, usar su dirección y la misma producción; ninguna de estas invocaciones publica, genera medios pagados, crea agentes o modifica cuentas/modelos.

## Verificar

```powershell
python scripts/verify_style.py
python skills/produccion-audiovisual/scripts/plan_invalidacion.py --selftest
python scripts/test_skill_bundle.py
# Cotejar una instalación de usuario con los archivos del repo:
python scripts/verify_style.py --skills-root "$env:USERPROFILE/.claude-cliente/skills"
```

La verificación comprueba enlaces, escenarios declarados, instalación y copias; no certifica calidad cinematográfica ni reacción emocional. Los escenarios de modelo están documentados, no ejecutados por estos tests. Para comprobar el máster Dune local: `python scripts/verify_style.py --dossier RUTA`.

`scripts/render_jobs.py` conserva huellas y control de salida/frames/decode de trabajos locales explícitos. Declarar dependencias transitivas, comandos y versiones. Una salida incierta se concilia; no se relanza por rutina. Cambiar sólo audio conserva video, cambiar un efecto procesa sus ventanas y uniones, y una nueva voz invalida lo anclado a su reloj.

Montserrat Black y OFL acompañan las dos skills de estilo PI; producción no fija tipografía universal. No se incluyeron bancos privados, películas, soundtrack ajeno, credenciales o historiales. Las fuentes mantienen sus licencias; repetir un prompt no reproduce los audios aceptados.

## Estilo café original

Skill de edición de video-ensayo9:16 para HyperFrames: montaje de archivo, tipografía a la voz, collage, documentos resaltados, subtítulos y grade documental. Las instrucciones siguientes describen **sólo el café**.

## Contenido

- `SKILL.md`: guía original, conservada sin cambios.
- `plantillas/grade-documental.json`: preset de color.
- `plantillas/kit.css.html`: estilos compartidos.

## Instalar en otra computadora

La instalación local sirve para **Claude Code y Codex con acceso a archivos**. No instala automáticamente HyperFrames, media-use ni conexiones a proveedores.

### 1. Descargar

Con Git instalado:

```sh
git clone https://github.com/erickinorganico/ensayo-documental-vertical.git
cd ensayo-documental-vertical
```

También puedes usar **Code → Download ZIP** y descomprimir. El repo es público y no necesita credenciales para descargarlo. Instala y autentica el agente que usarás mediante su distribución oficial.

### 2. Instalar la skill completa

Desde la raíz del clon, ejecuta el bloque de tu terminal. Copia `SKILL.md` y `plantillas/` juntos, conservando el nombre de carpeta. No copies sólo el Markdown ni incluyas `.git`.

**Windows · PowerShell:**

```powershell
foreach ($base in @('.claude/skills', '.agents/skills')) {
    $target = Join-Path $base 'ensayo-documental-vertical'
    if (Test-Path -LiteralPath $target) {
        Write-Host "Ya existe; se conserva: $target"
    } else {
        New-Item -ItemType Directory -Path $target -Force | Out-Null
        Copy-Item -LiteralPath 'SKILL.md' -Destination $target
        Copy-Item -LiteralPath 'plantillas' -Destination $target -Recurse
    }
}
```

**macOS/Linux · bash o zsh:**

```sh
for base in .claude/skills .agents/skills; do
  target="$base/ensayo-documental-vertical"
  if [ -e "$target" ]; then
    printf 'Ya existe; se conserva: %s\n' "$target"
  else
    mkdir -p "$target"
    cp SKILL.md "$target/"
    cp -R plantillas "$target/plantillas"
  fi
done
```

Ambos bloques crean una instalación **por proyecto** en el clon. Para otro proyecto, copia esa carpeta `ensayo-documental-vertical` a su `.claude/skills/` o `.agents/skills/`. Para usarla en todos tus proyectos, usa `~/.claude/skills/ensayo-documental-vertical/` en Claude Code o `~/.agents/skills/ensayo-documental-vertical/` en Codex. En Windows, `~` es tu carpeta de usuario. No sobreescribas otra instalación personalizada sin respaldarla.

### 3. Usar en Claude Code

Inicia `claude` desde la carpeta del proyecto con la skill instalada o abre ese proyecto local. Escribe:

```text
/ensayo-documental-vertical
```

Después adjunta o indica la ruta de la locución y sus tiempos por palabra. Si la skill no aparece en el menú `/`, abre una nueva sesión y comprueba `.../ensayo-documental-vertical/SKILL.md`.

### 4. Usar en Codex

Abre el proyecto en la app, extensión o CLI. En CLI/extensión consulta `/skills` o menciona:

```text
$ensayo-documental-vertical
```

También puedes pedirla por su nombre. Si no se detecta, reinicia Codex y revisa la ubicación `.agents/skills/ensayo-documental-vertical/SKILL.md`.

Prompt inicial para ambos:

```text
Usa ensayo-documental-vertical. Lee su SKILL.md y ambas plantillas.
Tengo esta locución ya aprobada: [RUTA AL AUDIO], y estos tiempos:
[RUTA AL TRANSCRIPT/SRT]. No alteres ni regeneres la voz.
Revisa si HyperFrames y media-use están disponibles. Si falta una herramienta
o el proyecto de referencia, dilo. Primero propón secciones, cortes y assets
con créditos. No generes medios pagados ni publiques.
```

### 5. Dependencias y recursos que debes proporcionar

- **HyperFrames y media-use:** son dependencias externas citadas por la skill. Instálalas/configúralas por sus fuentes oficiales; no vienen en este repo. Pide al agente comprobar su disponibilidad antes de ejecutar sus comandos.
- **Referencia Wikimedia Vertical:** la ruta de Windows de `SKILL.md` pertenece al equipo original. Proporciona tu propia copia autorizada o indica explícitamente que trabajarás desde las plantillas sin ese ejemplo. No se descarga con Git.
- **Audio y transcript:** proporciona la locución aprobada, alineación por palabra o SRT. Transcribir no equivale a generar voz; un servicio pagado requiere autorización propia.
- **Assets, fuentes y sonido:** faltan medios de referencia, bancos de efectos y tipografías. Obtén recursos autorizados, conserva sus licencias/OFL y registra créditos. Los nombres de proveedores y llamadas de la guía son referencias, no conexiones instaladas.
- **Codex:** adapta las llamadas específicas de Claude a herramientas realmente disponibles; no des por hecho que un conector existe por leer su nombre.
- **Cowork o nube de Claude:** la instalación local no sincroniza la skill ni sus medios. Habilita la skill para tu cuenta cuando esa modalidad lo requiera y aporta sólo los archivos pertinentes del proyecto.

Este repo contiene instrucciones y plantillas, **no un renderer autónomo ni el proyecto completo del video de referencia**. La comprobación inicial es que el agente pueda identificar la skill y leer ambos archivos de `plantillas/`; un video terminado requiere el entorno y los recursos anteriores.

### Actualizar

Conserva tus cambios y usa `git pull --ff-only` en el clon. Las copias en carpetas de skills no se actualizan automáticamente: compáralas, respáldalas y reemplázalas conscientemente. Los comandos anteriores omiten destinos existentes.

Instalar esta skill no autoriza servicios pagados ni publicación. Mantén la voz aprobada, verifica licencias y revisa el exportado con sonido. No se ha asignado una licencia de software nueva.

Documentación de referencia: [skills en Claude Code](https://code.claude.com/docs/en/skills) y [skills en Codex](https://developers.openai.com/codex/skills/).

Origen: carpeta local de la skill aportada por Erick, snapshot 30/oct/2026. Los tres archivos originales se conservan byte por byte; `SNAPSHOT.json` contiene sus hashes.
