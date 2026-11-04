#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plan de invalidación por capa para una pieza audiovisual ya montada (determinista, sin tocar archivos).

Uso:
  python plan_invalidacion.py musica voz            → qué rehacer / qué reutilizar para esos cambios
  python plan_invalidacion.py --json fx_ventanas    → salida JSON
  python plan_invalidacion.py --selftest            → comprueba las reglas con los casos de dependencias

Cambios admitidos: musica, voz, guion, formato, fx_ventanas, plano, color_fuente, subtitulos, sfx.
Regla general: rehacer sólo lo que depende del cambio, QA de lo afectado + uniones, reutilizar QA válida con huella idéntica.
La tabla resume references/OPERACION-Y-ENTREGA.md; si difieren, manda la referencia."""
import json, sys

# capa -> capas que dependen de ella
DEP = {
    "guion": ["voz"],
    "voz": ["palabras", "subtitulos", "cortes_anclados", "ventanas_silencio", "mezcla", "render_tramos_afectados"],
    "palabras": ["subtitulos", "cortes_anclados", "ventanas_silencio"],
    "formato": ["raiz", "render_completo", "subtitulos_layout"],
    "musica": ["mezcla"],
    "sfx": ["mezcla"],
    "mezcla": ["remux_audio"],
    "fx_ventanas": ["gop_ventanas_afectadas"],
    "plano": ["render_segmento_del_plano"],
    "color_fuente": ["render_planos_de_esa_fuente"],
    "subtitulos": ["render_tramos_con_cues_cambiados"],
}
REUTILIZAR_CANDIDATO = {
    "musica": ["video por stream copy (hash de paquetes igual)", "QA visual válida", "subtítulos", "voz"],
    "sfx": ["video por stream copy", "QA visual válida", "voz", "cama musical"],
    "fx_ventanas": ["resto del video por copia de paquetes desde keyframe", "audio aprobado por copia", "QA de partes idénticas"],
    "plano": ["resto de segmentos con huella idéntica", "audio"],
    "color_fuente": ["planos de otras fuentes", "audio"],
    "voz": ["material visual sin anclaje a palabras", "selección de fuentes", "música aprobada"],
    "formato": ["guion", "voz", "música aprobada", "selección de fuentes"],
    "guion": ["selección de fuentes no afectada", "música aprobada"],
    "subtitulos": ["audio", "planos sin cues cambiados"],
}
NUNCA = {
    "musica": ["re-render visual", "bucle de una muestra corta como banda larga", "sumar la cama anterior"],
    "fx_ventanas": ["re-exportar todo en HyperFrames", "aplicar sobre un máster con el defecto horneado"],
    "voz": ["mantener dos voces vigentes", "reusar subtítulos de la voz anterior"],
    "formato": ["cancelar o duplicar un export anterior sin conciliar su ID y ownership"],
}

def cierre(cambios):
    rehacer, pila = [], list(cambios)
    while pila:
        c = pila.pop(0)
        for d in DEP.get(c, []):
            if d not in rehacer: rehacer.append(d); pila.append(d)
    return rehacer

def plan(cambios):
    for c in cambios:
        if c not in DEP: raise SystemExit(f"cambio desconocido: {c} (admitidos: {', '.join(sorted(DEP))})")
    rehacer = cierre(cambios)
    reutilizar = sorted({r for c in cambios for r in REUTILIZAR_CANDIDATO.get(c, [])})
    nunca = sorted({n for c in cambios for n in NUNCA.get(c, [])})
    voz_cambia = "voz" in cambios or "voz" in rehacer
    audio_cambia = "mezcla" in rehacer
    visual_cambia = any("render" in r or "gop_" in r for r in rehacer)
    if voz_cambia:
        reutilizar = [r for r in reutilizar if r not in {"voz", "subtítulos", "audio", "QA visual válida", "planos sin cues cambiados"}]
    if audio_cambia:
        reutilizar = [r for r in reutilizar if r not in {"audio", "audio aprobado por copia", "cama musical"}]
    if visual_cambia:
        reutilizar = [r for r in reutilizar if not r.startswith("video por stream copy") and r != "QA visual válida"]
        nunca = [r for r in nunca if r != "re-render visual"]
    if "render_completo" in rehacer:
        nunca = [r for r in nunca if r != "re-exportar todo en HyperFrames"]
        reutilizar = [r for r in reutilizar if r != "subtítulos"]
        reutilizar = [r for r in reutilizar if not any(x in r for x in ["stream copy", "resto del video", "resto de segmentos", "planos sin cues"])]
    return {"cambios": cambios, "rehacer": rehacer, "reutilizar": reutilizar,
            "nunca": nunca,
            "limite": "Plan de dependencias, no autorización para regenerar voz/medios ni garantía de huellas válidas. guion significa texto hablado cambiado; metadatos/ortografía sin cambio audible se evalúan por capa.",
            "qa": "sólo lo rehecho + uniones (duración, cuadros, decode, reloj de audio, sufijo idéntico); citar QA previa de lo reutilizado"}

def selftest():
    casos = [
        (["musica"], lambda p: p["rehacer"] == ["mezcla", "remux_audio"] and not any("render" in r for r in p["rehacer"])),
        (["voz"], lambda p: {"subtitulos", "cortes_anclados", "ventanas_silencio", "mezcla"} <= set(p["rehacer"])),
        (["fx_ventanas"], lambda p: p["rehacer"] == ["gop_ventanas_afectadas"] and "re-exportar todo en HyperFrames" in p["nunca"]),
        (["formato"], lambda p: "render_completo" in p["rehacer"] and not any("stream copy" in r for r in p["reutilizar"])),
        (["guion"], lambda p: "voz" in p["rehacer"] and "subtitulos" in p["rehacer"]),
        (["plano"], lambda p: p["rehacer"] == ["render_segmento_del_plano"]),
    ]
    casos += [
        (["musica", "voz"], lambda p: "voz" not in p["reutilizar"] and "subtítulos" not in p["reutilizar"] and "re-render visual" not in p["nunca"]),
        (["musica", "formato"], lambda p: "render_completo" in p["rehacer"] and "re-render visual" not in p["nunca"] and "QA visual válida" not in p["reutilizar"]),
        (["sfx", "fx_ventanas"], lambda p: "audio aprobado por copia" not in p["reutilizar"] and not any(r.startswith("video por stream copy") for r in p["reutilizar"])),
    ]
    casos.append((["formato", "fx_ventanas"], lambda p: "render_completo" in p["rehacer"] and "re-exportar todo en HyperFrames" not in p["nunca"] and "subtítulos" not in p["reutilizar"]))
    fallos = [c for c, ok in casos if not ok(plan(c))]
    print(json.dumps({"casos": len(casos), "fallos": fallos}, ensure_ascii=False))
    return 1 if fallos else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a in (["-h"], ["--help"]): print(__doc__); sys.exit(2)
    if "--selftest" in a: sys.exit(selftest())
    js = "--json" in a; cambios = [x for x in a if x != "--json"]
    p = plan(cambios)
    print(json.dumps(p, ensure_ascii=False, indent=1) if js else "\n".join(f"{k}: {v}" for k, v in p.items()))
