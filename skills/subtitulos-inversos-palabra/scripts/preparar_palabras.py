#!/usr/bin/env python3
"""preparar_palabras.py - deja listo palabras.json para subs_inversos.py.

  # 1) transcribir una voz (necesita faster-whisper: pip install faster-whisper)
  python3 preparar_palabras.py --audio voz.mp3 -o palabras.json

  # 2) corregir ortografia con el guion real y marcar las frases-tesis en mayusculas
  python3 preparar_palabras.py --palabras palabras.json -o palabras.json \
      --guion guion.txt --mayus "no todos empezamos desde el mismo lugar" --mayus "otra frase completa" \
      --clave lugar --clave "nadie@2"          palabras de carga; @2 es la segunda vez que se dice

Si ya tienes tiempos por palabra de otra herramienta (ElevenLabs, WhisperX), salta el paso 1:
solo hace falta una lista de {"w": palabra, "s": inicio, "e": fin} en segundos.
"""
import argparse
import difflib
import json
import re
import sys
import unicodedata


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def transcribir(audio, modelo, idioma):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Falta faster-whisper (pip install faster-whisper), o trae los tiempos de otra herramienta con --palabras.")
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    onda = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(onda, language=idioma, word_timestamps=True, vad_filter=False)
    return [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio")
    ap.add_argument("--palabras")
    ap.add_argument("-o", "--salida", required=True)
    ap.add_argument("--modelo", default="medium", help="small es rapido pero sus tiempos se corren 2 a 8 cuadros")
    ap.add_argument("--idioma", default="es")
    ap.add_argument("--guion", help="texto real de la voz; corrige ortografia, acentos y nombres propios")
    ap.add_argument("--mayus", action="append", default=[], help="frase-tesis completa; se puede repetir")
    ap.add_argument("--clave", action="append", default=[],
                    help="palabra de carga (va en rojo y serif italica); «palabra» o «palabra@2» para la segunda vez que se dice")
    a = ap.parse_args()

    if a.audio:
        pal = transcribir(a.audio, a.modelo, a.idioma)
    elif a.palabras:
        pal = json.load(open(a.palabras, encoding="utf-8"))
        if isinstance(pal, dict):
            pal = pal.get("palabras") or pal.get("words")
        pal = [dict(w=(d.get("w") or d.get("word") or d.get("text") or d.get("palabra")).strip(),
                    s=float(d.get("s", d.get("start", d.get("inicio")))),
                    e=float(d.get("e", d.get("end", d.get("fin")))),
                    **({"estilo": d["estilo"]} if d.get("estilo") else {})) for d in pal]
    else:
        ap.error("pasa --audio o --palabras")

    if a.guion:
        guion = open(a.guion, encoding="utf-8").read().split()
        sm = difflib.SequenceMatcher(None, [norm(p["w"]) for p in pal], [norm(g) for g in guion], autojunk=False)
        cambios = 0
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    if pal[i]["w"] != guion[j]:
                        cambios += 1
                    pal[i]["w"] = guion[j]
            elif op != "equal":
                print(f"AVISO: voz y guion no coinciden cerca de {pal[min(i1, len(pal) - 1)]['s']:.1f}s: "
                      f"«{' '.join(p['w'] for p in pal[i1:i2])}» vs «{' '.join(guion[j1:j2])}»", file=sys.stderr)
        print(f"guion aplicado: {cambios} palabras corregidas", file=sys.stderr)

    claves = [norm(p["w"]) for p in pal]
    for frase in a.mayus:
        k = [norm(x) for x in frase.split() if norm(x)]
        hallado = False
        for i in range(len(claves) - len(k) + 1):
            if claves[i:i + len(k)] == k:
                for j in range(i, i + len(k)):
                    pal[j]["estilo"] = "mayus"
                hallado = True
        if not hallado:
            sys.exit(f"No encuentro la frase «{frase}» en las palabras. Escribela tal como se dice.")

    for c in a.clave:                                    # despues de las frases: la palabra de carga manda
        palabra, _, vez = c.partition("@")
        k = norm(palabra)
        donde = [i for i, x in enumerate(claves) if x == k]
        if not donde:
            sys.exit(f"No encuentro la palabra de carga «{palabra}».")
        vez = int(vez) if vez else 1
        if vez > len(donde):
            sys.exit(f"«{palabra}» solo se dice {len(donde)} veces.")
        pal[donde[vez - 1]]["estilo"] = "clave"

    json.dump(pal, open(a.salida, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    n_may = sum(1 for p in pal if p.get("estilo") == "mayus")
    n_cl = sum(1 for p in pal if p.get("estilo") == "clave")
    print(f"{a.salida}: {len(pal)} palabras, {n_may} en mayusculas ({100 * n_may / max(1, len(pal)):.0f} %), {n_cl} de carga")


if __name__ == "__main__":
    main()
