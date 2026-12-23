#!/usr/bin/env python3
"""subs_inversos.py - subtitulo de una palabra a la vez, al centro, fundido en modo diferencia con el video.

Uso:
  python3 subs_inversos.py video.mp4 palabras.json salida.mp4
  python3 subs_inversos.py video.mp4 palabras.json salida.mp4 --previa        360 px de ancho, para aprobar
  python3 subs_inversos.py video.mp4 palabras.json --cuadro 12.4 cuadro.png   un cuadro
  python3 subs_inversos.py video.mp4 palabras.json --hoja hoja.jpg --cada 1   hoja de contacto

palabras.json: lista de {"w": "palabra", "s": inicio, "e": fin} en segundos, con "estilo" opcional
("mayus" para las frases-tesis, "clave" para las palabras de carga). Se prepara con preparar_palabras.py.
--identidad cine (por defecto, la propia) o referencia (la replica medida). Dependencias: pillow, numpy, ffmpeg.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.normpath(os.path.join(AQUI, "..", "assets", "fuentes"))


def cargar_palabras(ruta):
    datos = json.load(open(ruta, encoding="utf-8"))
    if isinstance(datos, dict):
        datos = datos.get("palabras") or datos.get("words") or []
    out = []
    for d in datos:
        w = d.get("w") or d.get("palabra") or d.get("word") or d.get("text") or ""
        s = d.get("s", d.get("start", d.get("inicio")))
        e = d.get("e", d.get("end", d.get("fin")))
        w = w.strip().strip(",.;:…\"“”'()[]—-").strip()       # la referencia solo conserva ¿? ¡!
        if w.strip() and s is not None:
            out.append(dict(w=w.strip(), s=float(s), e=float(e if e is not None else s + 0.3),
                            estilo=d.get("estilo", "normal")))
    return sorted(out, key=lambda x: x["s"])


def ventanas(palabras, pausa, cola, retraso, minimo, fps):
    """Cada palabra dura hasta que entra la siguiente; en una pausa larga la pantalla queda limpia."""
    v = []
    for i, p in enumerate(palabras):
        on = p["s"] + retraso
        if i + 1 < len(palabras):
            sig = palabras[i + 1]["s"] + retraso
            off = sig if sig - p["e"] <= pausa else p["e"] + cola
        else:
            off = p["e"] + cola
        off = max(off, on + minimo)
        if i + 1 < len(palabras):
            off = min(off, palabras[i + 1]["s"] + retraso)
        v.append((round(on * fps), max(round(on * fps) + 1, round(off * fps)), p))
    return v


# Valores por identidad. «referencia» es la replica medida del reel analizado. «cine» es la identidad
# propia: conserva la fusion en diferencia (la letra como ventana) y cambia todo lo demas.
IDENTIDADES = {
    "referencia": dict(fuente="Poppins-Bold.ttf", tam=0.103, tracking=-0.055, grosor=0.001, blanco=0.97,
                       tinte="#FFFFFF", sombra=0.20, sombra_largo=0.013, sombra_suave=0.005, borde=0.002,
                       franja=0.0, halacion=0.0, grano=0.0, escala_mayus=1.03, fuente_mayus=None,
                       tracking_mayus=None, golpe=0.0, neon=0.0, velo=0.0, tope=1.0),
    "cine": dict(fuente="Montserrat-Black.ttf", tam=0.094, tracking=-0.045, grosor=0.0, blanco=0.96,
                 tinte="#FFFFFF", sombra=0.0, sombra_largo=0.006, sombra_suave=0.008, borde=0.0012,
                 franja=0.0, halacion=0.0, grano=0.030, escala_mayus=1.75, neon=1.0, velo=0.80, tope=0.24,
                 fuente_mayus="LeagueGothic-Variable.ttf", tracking_mayus=0.012, golpe=1.0),
}
CLAVE = dict(fuente="Fraunces-Italic-Variable.ttf", ejes=[36, 900, 0, 0], escala=1.50, tracking=-0.015)


def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


class Dibujante:
    def __init__(self, W, H, a):
        self.W, self.H, self.a = W, H, a
        self.cache = {}
        self.tinte = _hex(a.tinte)
        self.rojo = _hex(a.color_clave)
        self.halo_color = _hex(a.halo_color)
        self.rng = np.random.default_rng(5)

    def _fuente(self, nombre, px, ejes=None):
        p = nombre if os.path.isabs(nombre) else os.path.join(FUENTES, nombre)
        if not os.path.exists(p):
            sys.exit(f"No encuentro la fuente {p}")
        f = ImageFont.truetype(p, max(8, int(round(px))))
        if ejes:
            f.set_variation_by_axes(list(ejes))
        return f

    def capas(self, p):
        """Prepara la palabra una sola vez: mascara de letras, bloque de sombra y posicion."""
        clave = (p["w"], p["estilo"])
        if clave in self.cache:
            return self.cache[clave]
        W, H, a = self.W, self.H, self.a
        texto, tam, fuente, tr, ejes = p["w"], a.tam, a.fuente, a.tracking, None
        if p["estilo"] == "mayus":
            texto = texto.upper()
            tam *= a.escala_mayus
            if a.fuente_mayus:
                fuente, tr = a.fuente_mayus, a.tracking_mayus
        elif p["estilo"] == "clave":
            fuente, ejes, tr = CLAVE["fuente"], CLAVE["ejes"], CLAVE["tracking"]
            tam *= CLAVE["escala"]

        def ancho(f):
            return sum(f.getlength(c) for c in texto) + tr * f.size * max(0, len(texto) - 1)

        f = self._fuente(fuente, tam * W, ejes)
        w0 = ancho(f)
        if w0 > a.ancho_max * W:                         # una palabra larga se encoge, nunca se parte
            f = self._fuente(fuente, tam * W * a.ancho_max * W / w0, ejes)
            w0 = ancho(f)
        caja = f.getbbox(texto, anchor="ls")
        n = max(1, int(round(a.sombra_largo * W)))       # largo de la sombra, en pixeles
        pad = n + int((0.15 if a.neon > 0 else 0.075) * W)   # sitio para la luz y el velo
        cw, ch = int(w0) + 2 * pad, int(caja[3] - caja[1]) + 2 * pad
        m = Image.new("L", (cw, ch), 0)
        dib = ImageDraw.Draw(m)
        x = float(pad)
        for letra in texto:                              # letra por letra, para poder apretarlas
            dib.text((x, pad - caja[1]), letra, font=f, fill=255, anchor="ls")
            x += f.getlength(letra) + tr * f.size
        if a.grosor > 0:                                 # engorda el trazo sin cambiar de fuente
            m = m.filter(ImageFilter.GaussianBlur(a.grosor * W)).point(lambda v: 0 if v < 96 else min(255, (v - 96) * 8))
        bloque = Image.new("L", (cw, ch), 0)
        for k in range(1, n + 1):                        # la letra arrastrada paso a paso en diagonal
            bloque = ImageChops.lighter(bloque, ImageChops.offset(m, k, k))
        bloque = np.asarray(bloque.filter(ImageFilter.GaussianBlur(max(0.3, a.sombra_suave * W))), np.float32) / 255.0
        letras = m.filter(ImageFilter.GaussianBlur(a.borde * W))
        letras = np.clip(np.asarray(letras, np.float32) / 255.0 * 1.08, 0, 1)
        halo = np.asarray(m.filter(ImageFilter.GaussianBlur(0.013 * W)), np.float32) / 255.0
        nube = np.asarray(m.filter(ImageFilter.GaussianBlur(0.032 * W)), np.float32) / 255.0
        # la linea base cae en a.y; asi las palabras no brincan de altura entre una y otra
        base_y = a.y * H + 0.35 * f.size
        x0 = int(round(W / 2 - cw / 2))
        y0 = int(round(base_y - (pad - caja[1])))
        velo = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(0.048 * W)), np.float32) / 255.0 * 2.1, 0, 1)
        velo = velo * velo * (3 - 2 * velo)              # se apaga sin borde visible
        # neon: tres alcances de luz y un filo encendido por dentro del borde
        def luz(r, g):
            return np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(r * W)), np.float32) / 255.0 * 1.3, 0, 1) * g
        neon = 1 - (1 - luz(0.032, 0.40)) * (1 - luz(0.011, 0.55)) * (1 - luz(0.0035, 0.78))
        dentro = m.filter(ImageFilter.MinFilter(2 * max(1, int(round(0.0016 * W))) + 1))
        nucleo = m.filter(ImageFilter.MinFilter(2 * max(1, int(round(0.0040 * W))) + 1))
        nucleo = np.asarray(nucleo.filter(ImageFilter.GaussianBlur(0.0035 * W)), np.float32) / 255.0 * letras
        filo = np.clip(letras - np.asarray(dentro, np.float32) / 255.0, 0, 1)
        self.cache[clave] = dict(letras=letras, bloque=bloque, halo=halo, nube=nube, neon=neon, filo=filo, velo=velo, nucleo=nucleo, x0=x0, y0=y0)
        return self.cache[clave]

    def pintar(self, fr, p, n=99):
        """fr: cuadro uint8 (H, W, 3). n: cuadros que lleva la palabra en pantalla (para el golpe de luz)."""
        a, c = self.a, self.capas(p)
        h, w = c["letras"].shape
        x0, y0 = c["x0"], c["y0"]
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(self.W, x0 + w), min(self.H, y0 + h)
        if xa >= xb or ya >= yb:
            return
        sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
        m, blo, halo, nube = (c[k][sl][..., None] for k in ("letras", "bloque", "halo", "nube"))
        neon, filo = (c[k][sl][..., None] for k in ("neon", "filo"))
        bg = fr[ya:yb, xa:xb].astype(np.float32) / 255.0

        if p["estilo"] == "clave":
            # La palabra de carga no se funde: va en el color de acento, opaca. La imagen se apaga a su
            # alrededor para que el rojo tenga donde brillar. Sobre un fondo ya rojo pasa a crema.
            color = self.rojo
            peso = m[..., 0]
            if peso.sum() > 0:
                medio = (bg * m).sum((0, 1)) / peso.sum()
                if medio[0] - max(medio[1], medio[2]) > 0.22 and medio[0] > 0.40:
                    color = self.tinte * 0.97
            out = bg * (1 - np.clip(nube * 2.2, 0, 1) * 0.78)
            if a.neon > 0:
                g = neon * a.neon
                out = out * (1 - g) + color * g
            out = out * (1 - m) + color * m
            if a.neon > 0:                           # el tubo arde mas claro en el centro
                nu = c["nucleo"][sl][..., None] * 0.20
                out = out * (1 - nu) + np.array([1.0, 0.80, 0.72], np.float32) * nu
            brillo_letra = 0.35                      # el rojo ya brilla solo: poca halacion, borde nitido
            k_texto = np.zeros_like(m)
        elif a.neon > 0:
            # Letra transparente con luz de neon: por dentro el plano invertido (diferencia), por fuera el
            # plano apagado y vuelto a iluminar por la letra. Se baja la exposicion del plano antes de
            # invertir, asi la letra sale siempre clara, tambien sobre fondos blancos o grises.
            peso = float(m.sum())
            lum = float((bg.mean(2, keepdims=True) * m).sum() / peso) if peso > 0 else 0.0
            dentro = np.abs(bg * min(1.0, a.tope / max(lum, 1e-3)) - a.blanco * self.tinte)
            gris = dentro.mean(2, keepdims=True)
            dentro = np.clip(gris + (dentro - gris) * 0.70, 0, 1) ** 0.75      # vidrio encendido, no pintura
            dentro = 1 - (1 - dentro) * (1 - filo * 0.90)
            # cuanto mas claro el plano, mas se apaga alrededor: el neon necesita noche para brillar
            fuera = bg * (1 - c["velo"][sl][..., None] * a.velo * min(1.0, 0.45 + lum))
            g = np.clip(neon * a.neon, 0, 1)
            fuera = fuera * (1 - g) + self.tinte * g
            out = fuera * (1 - m) + dentro * m
            brillo_letra = 0.0
            k_texto = np.zeros_like(m)
        else:
            # Toda la palabra es una capa en gris (letra casi blanca y sombra gris) fundida en diferencia.
            L = np.maximum(m * a.blanco * self.tinte, blo * a.sombra)
            if a.franja > 0:                         # franja de lente: rojo y azul se separan en el borde
                d = max(1, int(round(a.franja * self.W)))
                L = L.copy()
                L[:, d:, 0] = L[:, :-d, 0]
                L[:, :-d, 2] = L[:, d:, 2]
            out = np.abs(bg - L)
            peso = m[..., 0]
            brillo_letra = 1.0
            if peso.sum() > 0:
                medio = (bg * m).sum((0, 1)) / peso.sum()
                lum = float(medio.mean())
                viveza = float(medio.max() - medio.min())
                brillo_letra = min(1.0, max(0.0, (0.75 - lum) / 0.45))      # letra clara solo sobre fondo oscuro
                # Seguro: el inverso de un gris medio es otro gris medio. Solo ahi pasa a claro u oscuro.
                f = a.seguro * min(1.0, max(0.0, (0.20 - abs(lum - 0.47)) / 0.08))
                f *= 1.0 - min(1.0, max(0.0, (viveza - 0.12) / 0.20))
                if f > 0:
                    destino = self.tinte if lum < 0.55 else np.array((0.05, 0.05, 0.06), np.float32)
                    solo_sombra = np.clip((np.maximum(m * a.blanco, blo * a.sombra) - m * a.blanco) / max(a.sombra, 1e-3), 0, 1)
                    alt = bg * (1 - 0.65 * solo_sombra)
                    alt = alt * (1 - m) + destino * m
                    out = out * (1 - f) + alt * f
            k_texto = np.clip(np.maximum(m * a.blanco, blo * a.sombra) * 6.0, 0, 1)   # solo donde hay texto o sombra

        if a.halacion > 0 and brillo_letra > 0:      # halacion: la luz de la letra sangra en rojo, como en pelicula
            borde = np.clip(halo * 1.6 - m, 0, 1)
            out = 1 - (1 - out) * (1 - borde * self.halo_color * a.halacion * brillo_letra)
        if a.golpe > 0 and n < 4 and p["estilo"] in ("clave", "mayus"):
            g = np.clip(halo * 2.0, 0, 1) * (1.0, 0.55, 0.28, 0.12)[n] * a.golpe
            out = 1 - (1 - out) * (1 - g * np.array([1.0, 1.0, 1.0], np.float32))
        res = np.clip(out, 0, 1)
        if a.grano > 0:                              # el mismo grano que la imagen, para que no flote encima
            ruido = self.rng.standard_normal(res.shape[:2], dtype=np.float32)[..., None] * a.grano
            res = np.clip(res + ruido * np.clip(nube * 3, 0, 1), 0, 1)
        res = (res * 255).astype(np.uint8)
        if a.suavizar > 0:
            # El tono del texto no lleva bordes duros: se difumina el color mas que la luz.
            ycc = Image.fromarray(res).convert("YCbCr")
            y_, cb, cr = ycc.split()
            rc = 0.0050 * self.W * a.suavizar
            ry = 0.0010 * self.W * a.suavizar
            ycc = Image.merge("YCbCr", (y_.filter(ImageFilter.GaussianBlur(ry)),
                                        cb.filter(ImageFilter.GaussianBlur(rc)),
                                        cr.filter(ImageFilter.GaussianBlur(rc))))
            suave = np.asarray(ycc.convert("RGB"), np.float32)
            res = (res.astype(np.float32) * (1 - k_texto) + suave * k_texto).astype(np.uint8)
        fr[ya:yb, xa:xb] = res


def sondear(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate:format=duration", "-of", "json", video],
                       capture_output=True, text=True)
    j = json.loads(r.stdout)
    st = j["streams"][0]
    n, d = st["r_frame_rate"].split("/")
    return st["width"], st["height"], float(n) / float(d), float(j["format"]["duration"])


def main():
    ap = argparse.ArgumentParser(description="Subtitulo de una palabra con color invertido")
    ap.add_argument("video")
    ap.add_argument("palabras")
    ap.add_argument("salida", nargs="?")
    ap.add_argument("--desde", type=float, default=0.0, help="no subtitula antes de este segundo (por ejemplo, el gancho)")
    ap.add_argument("--hasta", type=float, default=1e9)
    ap.add_argument("--y", type=float, default=0.50, help="altura de la linea, 0 arriba y 1 abajo")
    ap.add_argument("--tam", type=float, default=None, help="cuerpo de letra / ancho del cuadro")
    ap.add_argument("--escala-mayus", type=float, default=None, help="las frases en mayusculas van un poco mas grandes")
    ap.add_argument("--identidad", default="cine", choices=["cine", "referencia"], help="cine: identidad propia; referencia: replica medida del reel analizado")
    ap.add_argument("--fuente", default=None)
    ap.add_argument("--fuente-mayus", default=None)
    ap.add_argument("--tracking-mayus", type=float, default=None)
    ap.add_argument("--tinte", default=None, help="color de la capa de letras antes de fundir (blanco en la referencia, crema en cine)")
    ap.add_argument("--franja", type=float, default=None, help="separacion de rojo y azul en el borde / ancho del cuadro")
    ap.add_argument("--halacion", type=float, default=None, help="resplandor rojo de pelicula alrededor de letras claras")
    ap.add_argument("--grano", type=float, default=None)
    ap.add_argument("--golpe", type=float, default=None, help="golpe de luz al entrar las palabras en mayusculas y de carga")
    ap.add_argument("--neon", type=float, default=None, help="fuerza del resplandor de neon; 0 vuelve a la diferencia sin luz")
    ap.add_argument("--velo", type=float, default=None, help="cuanto se apaga la imagen alrededor de la palabra")
    ap.add_argument("--tope", type=float, default=None, help="luz maxima del plano dentro de la letra; mas alto, mas transparente")
    ap.add_argument("--color-clave", default="#FF2A1F", help="color de las palabras de carga")
    ap.add_argument("--halo-color", default="#FF4A1F")
    ap.add_argument("--ancho-max", type=float, default=0.92)
    ap.add_argument("--pausa", type=float, default=0.12, help="silencio a partir del cual la pantalla queda limpia")
    ap.add_argument("--cola", type=float, default=0.0, help="lo que dura la palabra despues de dicha, antes de una pausa")
    ap.add_argument("--retraso", type=float, default=0.03, help="la palabra entra con la voz o un cuadro despues, nunca antes")
    ap.add_argument("--minimo", type=float, default=0.10)
    ap.add_argument("--sombra", type=float, default=None, help="gris del bloque de sombra dentro de la capa (0 la quita)")
    ap.add_argument("--sombra-largo", type=float, default=None, help="largo de la sombra en diagonal / ancho del cuadro")
    ap.add_argument("--sombra-suave", type=float, default=None, help="difuminado de la sombra / ancho del cuadro")
    ap.add_argument("--tracking", type=float, default=None, help="espacio entre letras, en cuerpos (negativo aprieta)")
    ap.add_argument("--grosor", type=float, default=None, help="engorda el trazo / ancho del cuadro")
    ap.add_argument("--suavizar", type=float, default=1.0, help="funde el color del texto con su entorno; 0 lo deja duro")
    ap.add_argument("--blanco", type=float, default=None, help="nivel de las letras dentro de la capa")
    ap.add_argument("--borde", type=float, default=None, help="suavizado del borde de la letra / ancho del cuadro")
    ap.add_argument("--seguro", type=float, default=1.0, help="de 0 a 1; 0 deja la diferencia pura incluso sobre gris medio")
    ap.add_argument("--previa", action="store_true")
    ap.add_argument("--cuadro", nargs=2, metavar=("SEG", "PNG"))
    ap.add_argument("--hoja", metavar="JPG")
    ap.add_argument("--cada", type=float, default=1.0)
    a = ap.parse_args()

    for k, v in IDENTIDADES[a.identidad].items():      # lo que no se paso a mano sale de la identidad
        if getattr(a, k, None) is None:
            setattr(a, k, v)
    W0, H0, fps, dur = sondear(a.video)
    W, H = (360, int(round(H0 * 360 / W0 / 2) * 2)) if (a.previa or a.hoja) else (W0 - W0 % 2, H0 - H0 % 2)
    palabras = [p for p in cargar_palabras(a.palabras) if a.desde <= p["s"] < a.hasta]
    if not palabras:
        sys.exit("No hay palabras en ese rango de tiempo.")
    vs = ventanas(palabras, a.pausa, a.cola, a.retraso, a.minimo, fps)
    dib = Dibujante(W, H, a)

    def activa(i):
        for on, off, p in vs:
            if on <= i < off:
                return p
        return None

    if a.cuadro:
        t = float(a.cuadro[0])
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1",
                              "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        if len(raw) < W * H * 3:
            sys.exit(f"No hay imagen en el segundo {t:g}: el video es mas corto.")
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        p = activa(round(t * fps))
        if p:
            dib.pintar(fr, p)
        Image.fromarray(fr).save(a.cuadro[1])
        return

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"scale={W}:{H}", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = None
    if not a.hoja:
        if not a.salida:
            ap.error("falta el archivo de salida")
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", f"{fps}", "-i", "-", "-i", a.video, "-map", "0:v", "-map", "1:a?",
                                "-c:a", "copy", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                                "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", a.salida],
                               stdin=subprocess.PIPE)
    tiles, paso, i, k = [], max(1, round(a.cada * fps)), 0, 0
    orden = sorted(vs, key=lambda v: v[0])
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        while k < len(orden) and orden[k][1] <= i:
            k += 1
        if k < len(orden) and orden[k][0] <= i < orden[k][1]:
            dib.pintar(fr, orden[k][2], i - orden[k][0])
        if enc:
            enc.stdin.write(fr.tobytes())
        elif i % paso == 0:
            im = Image.fromarray(fr).resize((180, int(180 * H / W)))
            ImageDraw.Draw(im).text((4, 2), f"{i / fps:.1f}", fill=(0, 255, 255))
            tiles.append(im)
        i += 1
    if enc:
        enc.stdin.close()
        enc.wait()
        print(f"listo: {a.salida} ({W}x{H}, {i} cuadros, {len(vs)} palabras)")
    else:
        cols = 12
        filas = (len(tiles) + cols - 1) // cols
        hoja = Image.new("RGB", (cols * 180, filas * tiles[0].height))
        for n, im in enumerate(tiles):
            hoja.paste(im, ((n % cols) * 180, (n // cols) * im.height))
        hoja.save(a.hoja, quality=88)
        print(f"hoja: {a.hoja}")


if __name__ == "__main__":
    main()
