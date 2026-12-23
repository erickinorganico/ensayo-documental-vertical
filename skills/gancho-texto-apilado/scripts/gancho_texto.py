#!/usr/bin/env python3
"""gancho_texto.py - inicio de video con bloques de texto apilado que se arman palabra por palabra.

Uso:
  python3 gancho_texto.py spec.json salida.mp4              render final
  python3 gancho_texto.py spec.json salida.mp4 --previa     render a 360 px de ancho para aprobar
  python3 gancho_texto.py spec.json --cuadro 1.9 cuadro.png  un cuadro en el segundo 1.9
  python3 gancho_texto.py spec.json --hoja hoja.jpg --cada 0.2   hoja de contacto
  python3 gancho_texto.py spec.json capa.mov --capa         solo texto y sello, con transparencia

El spec elige la identidad: "cine" (por defecto, la propia) o "referencia" (la replica medida).
El formato del spec esta en references/spec.md. Dependencias: pillow, numpy, ffmpeg.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.normpath(os.path.join(AQUI, "..", "assets", "fuentes"))

# Identidad «referencia»: medidas tomadas del reel analizado (tam = cuerpo de la letra / ancho del cuadro).
ROLES = {
    "base": dict(fuente="Poppins-Black.ttf", tam=0.165, color="#FFFFFF", tracking=-0.035,
                 trazo=0.0, giro=0.0, brillo=0.42),
    "grande": dict(fuente="Poppins-Black.ttf", tam=0.216, color="#FFFFFF", tracking=-0.045,
                   trazo=0.0, giro=0.0, brillo=0.42),
    "chica": dict(fuente="Poppins-Black.ttf", tam=0.108, color="#FFFFFF", tracking=-0.01,
                  trazo=0.0, giro=0.0, brillo=0.40),
    "script": dict(fuente="StyleScript-Regular.ttf", tam=0.26, color="#F5D327", tracking=0.0,
                   trazo=0.0, giro=-5.0, brillo=0.62, inclinar=9.0),
    "contraste": dict(fuente="NotoSerifDisplay-Variable.ttf", ejes=[900, 62], tam=0.27, color="#EB3A44",
                      tracking=-0.035, trazo=0.0, giro=0.0, brillo=0.55),
}
# Identidad propia («cine»): neon blanco, un solo acento rojo, sin caligrafica ni arcoiris.
# Tres voces: sans negra (afirma), condensada alta (el concepto, a todo el ancho) y serif italica (la herida).
BLANCO, ROJO = "#FFFFFF", "#FF2A1F"
ROLES_CINE = {
    "base": dict(fuente="Montserrat-Black.ttf", tam=0.150, color=BLANCO, tracking=-0.035,
                 trazo=0.0, giro=0.0, brillo=1.0, justifica=True),
    "grande": dict(fuente="LeagueGothic-Variable.ttf", tam=0.30, color=BLANCO, tracking=0.0,
                   trazo=0.0, giro=0.0, brillo=1.0, justifica=True, ventana=True),
    "chica": dict(fuente="Montserrat-Black.ttf", tam=0.070, color=BLANCO, tracking=0.10,
                  trazo=0.0, giro=0.0, brillo=1.0, justifica=True),
    "cursiva": dict(fuente="Fraunces-Italic-Variable.ttf", ejes=[144, 600, 0, 1], tam=0.135, color=BLANCO,
                    tracking=-0.01, trazo=0.0, giro=0.0, brillo=1.0, justifica=False),
    "contraste": dict(fuente="Fraunces-Italic-Variable.ttf", ejes=[144, 900, 0, 1], tam=0.20, color=ROJO,
                      tracking=-0.02, trazo=0.0, giro=0.0, brillo=1.0, justifica=False),
}
ROLES_CINE["script"] = ROLES_CINE["cursiva"]           # los specs de la referencia siguen funcionando
IDENTIDAD = {"valor": "cine"}                          # la fija main() segun el spec


def roles():
    return ROLES_CINE if IDENTIDAD["valor"] == "cine" else ROLES


ANCHO_MAX = 0.86      # ninguna linea pasa de este ancho; si pasa, se encoge
SEPARACION = -0.002   # referencia: las lineas casi se tocan
SEPARACION_CINE = 0.007   # cartel: aire justo para que las astas altas no se monten


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ruta_fuente(nombre):
    if os.path.isabs(nombre) and os.path.exists(nombre):
        return nombre
    for base in (FUENTES, os.getcwd()):
        p = os.path.join(base, nombre)
        if os.path.exists(p):
            return p
    sys.exit(f"No encuentro la fuente: {nombre} (busque en {FUENTES})")


def _norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def completar_tiempos(spec, base):
    """Llena «en», «desde» y «hasta» a partir de un archivo de palabras con tiempos.

    Cada palabra escrita en las lineas se busca, en orden, en la lista de palabras dichas.
    Asi el spec solo necesita el texto y los roles; los tiempos salen de la voz.
    """
    ruta = spec.get("palabras")
    lista = []
    if ruta:
        datos = json.load(open(ruta if os.path.isabs(ruta) else os.path.join(base, ruta), encoding="utf-8"))
        if isinstance(datos, dict):
            datos = datos.get("palabras") or datos.get("words") or []
        for d in datos:
            w = d.get("w") or d.get("palabra") or d.get("word") or d.get("text") or ""
            s = d.get("s", d.get("start", d.get("inicio")))
            e = d.get("e", d.get("end", d.get("fin")))
            if _norm(w) and s is not None:
                lista.append((_norm(w), float(s), float(e if e is not None else s)))
    retraso = spec.get("retraso", 0.03)
    cur, fin_bloque = 0, []
    for b in spec["bloques"]:
        ultimo = None
        for l in b["lineas"]:
            if l.get("en", "auto") != "auto":
                continue
            if not lista:
                sys.exit(f"La linea «{l['texto']}» no trae «en» y el spec no tiene «palabras».")
            en = []
            for palabra in l["texto"].split():
                k = _norm(palabra)
                j = next((j for j in range(cur, min(cur + 12, len(lista))) if lista[j][0] == k), None)
                if j is None:
                    cerca = " ".join(x[0] for x in lista[cur:cur + 6])
                    sys.exit(f"No encuentro «{palabra}» en la voz despues de la posicion {cur} (siguen: {cerca}). "
                             f"El texto en pantalla tiene que ser el que se dice, en el mismo orden.")
                en.append(round(lista[j][1] + retraso, 3))
                ultimo = lista[j][2]
                cur = j + 1
            l["en"] = en
        todos = [t for l in b["lineas"] for t in (l["en"] if isinstance(l["en"], list) else [l["en"]])]
        b.setdefault("desde", round(min(todos) - 0.001, 3))
        fin_bloque.append(ultimo if ultimo is not None else max(todos) + 0.4)
    fps = spec.get("fps", 30)
    for i, b in enumerate(spec["bloques"]):
        if "hasta" not in b:
            if i + 1 < len(spec["bloques"]):
                b["hasta"] = round(spec["bloques"][i + 1]["desde"] - 2 / fps, 3)   # dos cuadros limpios entre bloques
            else:
                b["hasta"] = round(spec.get("duracion", fin_bloque[i] + 0.3), 3)
    if "duracion" not in spec:
        spec["duracion"] = round(spec["bloques"][-1]["hasta"] + 0.2, 3)
    for f in spec.get("fondos", []):               # "bloque 3": el corte cae en los cuadros limpios antes del bloque 3
        d = f.get("desde", 0.0)
        if isinstance(d, str):
            n = int(re.sub(r"\D", "", d))
            f["desde"] = 0.0 if n <= 1 else spec["bloques"][n - 2]["hasta"]
    print("bloques (segundos):", file=sys.stderr)
    for i, b in enumerate(spec["bloques"]):
        txt = " / ".join(l["texto"] for l in b["lineas"])
        print(f"  {i + 1}: {b['desde']:.2f} - {b['hasta']:.2f}  {txt}", file=sys.stderr)


class Linea:
    """Una linea del bloque: su texto, estilo y los cuadros en que entra cada palabra."""

    def __init__(self, d, W, H):
        rol = d.get("rol", "base")
        R = roles()
        if rol not in R:
            sys.exit(f"Rol desconocido: {rol}. Usa uno de {list(R)}")
        e = dict(R[rol])
        e["cine"] = IDENTIDAD["valor"] == "cine"
        e.update({k: d[k] for k in ("fuente", "tam", "color", "tracking", "trazo", "giro", "brillo", "inclinar",
                                    "acabado", "espacio", "ejes", "justifica", "ventana") if k in d})
        self.e, self.W, self.H = e, W, H
        self.palabras = d["texto"].split()
        self.en = d.get("en", [])
        if isinstance(self.en, (int, float)):
            self.en = [self.en]
        if len(self.en) != len(self.palabras):
            sys.exit(f"La linea «{d['texto']}» tiene {len(self.palabras)} palabras y {len(self.en)} tiempos en «en».")
        self.dx = d.get("dx", 0.0) * W
        self.dy = d.get("dy", 0.0) * H
        self.y_fija = d.get("y")
        self.color = hex_rgb(e["color"])
        cuerpo = e["tam"] * W
        self.font = self._abrir(cuerpo)
        self._medir()
        tope = d.get("ancho", ANCHO_MAX) * W
        if "ancho" in d or self.ancho > tope:      # «ancho» fija el ancho; si no, solo se encoge lo que se sale
            cuerpo *= tope / self.ancho
            self.font = self._abrir(cuerpo)
            self._medir()
        self.cuerpo = cuerpo
        self._cache = {}
        self._tinta = {}
        self._nube = {}
        self._vidrio = {}                           # mascara y filo de las letras transparentes

    def _abrir(self, cuerpo):
        f = ImageFont.truetype(ruta_fuente(self.e["fuente"]), max(8, int(round(cuerpo))))
        if self.e.get("ejes"):                      # fuente variable: valores de sus ejes, en el orden de la fuente
            f.set_variation_by_axes(list(self.e["ejes"]))
        return f

    def _medir(self):
        f, tr = self.font, self.e["tracking"] * self.font.size
        x, self.glifos = 0.0, []           # (indice de palabra, caracter, x)
        esp = f.getlength(" ") + self.e.get("espacio", 0.0) * f.size
        for i, p in enumerate(self.palabras):
            if tr == 0:
                self.glifos.append((i, p, x))
                x += f.getlength(p)
            else:
                for ch in p:
                    self.glifos.append((i, ch, x))
                    x += f.getlength(ch) + tr
                x -= tr
            x += esp + 3 * max(tr, 0.0)        # con letras abiertas el espacio tambien se abre
        self.ancho = x - esp
        cajas = [f.getbbox(g, anchor="ls") for _, g, _ in self.glifos]
        self.sube = -min(c[1] for c in cajas)      # tinta sobre la linea base
        self.baja = max(c[3] for c in cajas)       # tinta bajo la linea base
        self.alto = self.sube + self.baja

    def capa(self, k):
        """RGBA premultiplicado de la linea con las primeras k palabras visibles. Mismo tamano para todo k.

        El acabado copia el de la referencia, de atras hacia adelante: nube oscura amplia, sombra densa
        corrida abajo a la derecha, resplandor ancho del color de la letra, resplandor corto mas claro,
        la letra, y un suavizado minimo para que el borde no se vea recortado.
        """
        if k in self._cache:
            return self._cache[k]
        W, e = self.W, self.e
        pad = int((0.13 if e.get("cine") else 0.075) * W)    # sitio para que la luz y la nube se apaguen solas
        cw, ch = int(self.ancho) + 2 * pad, int(self.alto) + 2 * pad
        m = Image.new("L", (cw, ch), 0)
        d = ImageDraw.Draw(m)
        sw = int(round(e["trazo"] * W))
        for i, g, x in self.glifos:
            if i < k:
                d.text((pad + x, pad + self.sube), g, font=self.font, fill=255, anchor="ls",
                       stroke_width=sw, stroke_fill=255)
        if e.get("inclinar"):                       # cizalla: inclina sin estirar el ancho de los trazos
            t = np.tan(np.radians(e["inclinar"]))
            m = m.transform(m.size, Image.AFFINE, (1, t, -t * (pad + self.sube), 0, 1, 0), resample=Image.BICUBIC)
        a = np.asarray(m, np.float32) / 255.0

        def difumina(img, r, dx=0.0, dy=0.0, gan=1.0):
            g = img.filter(ImageFilter.GaussianBlur(r))
            if dx or dy:
                g = g.transform(g.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy))
            return np.clip(np.asarray(g, np.float32) / 255.0 * gan, 0, 1)

        f = e.get("acabado", 1.0)                   # 0 apaga sombra y brillo; 1 es el acabado completo
        col = np.array(self.color, np.float32) / 255.0
        negro = np.zeros(3, np.float32)
        rgb = np.zeros((ch, cw, 3), np.float32)
        alfa = np.zeros((ch, cw), np.float32)
        if e.get("cine"):
            # Neon: la imagen se apaga alrededor y la letra la vuelve a iluminar en tres alcances. El tamano
            # del resplandor sigue al cuerpo de la letra, para que las lineas chicas no se empasten.
            r = W * min(1.0, max(0.30, self.font.size / (0.15 * W)))
            nube = difumina(m, 0.045 * W, gan=1.7) * 0.60 * f
            b = e["brillo"] * f
            lejos = difumina(m, 0.040 * r, gan=1.3) * 0.34 * b
            medio = difumina(m, 0.014 * r, gan=1.3) * 0.46 * b
            cerca = difumina(m, 0.0045 * r, gan=1.3) * 0.70 * b
            # La nube va aparte: el bloque pinta primero todas las nubes y luego todas las luces, para que
            # la sombra de una linea no ensucie a la de arriba.
            self._nube[k] = self._girar(np.dstack([nube]))[..., 0]
            capas = [(lejos, col), (medio, col), (cerca, col)]
            if e.get("ventana"):
                # Letra transparente: aqui solo va la luz de afuera; el interior lo pinta Bloque con la imagen.
                filo = np.asarray(m.filter(ImageFilter.MinFilter(2 * max(1, int(round(0.0026 * W))) + 1)), np.float32) / 255.0
                self._vidrio[k] = self._girar(np.dstack([a, np.clip(a - filo, 0, 1)]))
            elif col.min() < 0.5:                   # letra de color: el tubo arde mas claro en el centro
                fino = np.asarray(m.filter(ImageFilter.MinFilter(2 * max(1, int(round(0.0045 * r))) + 1))
                                  .filter(ImageFilter.GaussianBlur(0.0040 * r)), np.float32) / 255.0
                capas += [(a, col), (fino * a * 0.20 * min(1.0, b), np.array([1.0, 0.80, 0.72], np.float32))]
            else:
                capas.append((a, col))
        else:
            gordo = m.filter(ImageFilter.MaxFilter(2 * max(1, int(round(0.0045 * W))) + 1))
            nube = difumina(m, 0.040 * W, gan=1.6) * 0.42 * f
            sombra = difumina(gordo, 0.0062 * W, 0.0115 * W, 0.0150 * W, gan=1.6) * 0.95 * f
            ancho_b = difumina(m, 0.018 * W, gan=1.5) * e["brillo"] * f
            corto_b = difumina(m, 0.0045 * W, gan=1.25) * e["brillo"] * 0.8 * f
            claro = col + (1 - col) * 0.15
            capas = ((nube, negro), (sombra, negro), (ancho_b, col), (corto_b, claro), (a, col))
        for capa_a, capa_c in capas:
            rgb = rgb * (1 - capa_a[..., None]) + capa_c * capa_a[..., None]
            alfa = alfa * (1 - capa_a) + capa_a
        im = Image.fromarray((np.clip(np.dstack([rgb, alfa]), 0, 1) * 255).astype(np.uint8), "RGBA")
        im = im.filter(ImageFilter.GaussianBlur(0.0008 * W))
        if e["giro"]:
            im = im.rotate(-e["giro"], resample=Image.BICUBIC, expand=True)
        arr = np.asarray(im, np.float32) / 255.0
        self._cache[k] = arr
        tinta = m.filter(ImageFilter.GaussianBlur(0.010 * W))
        if e["giro"]:
            tinta = tinta.rotate(-e["giro"], resample=Image.BICUBIC, expand=True)
        self._tinta[k] = np.asarray(tinta, np.float32) / 255.0
        return arr

    def _girar(self, arr):
        im = [Image.fromarray((arr[..., i] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.0008 * self.W))
              for i in range(arr.shape[2])]
        if self.e["giro"]:
            im = [x.rotate(-self.e["giro"], resample=Image.BICUBIC, expand=True) for x in im]
        return np.dstack([np.asarray(x, np.float32) / 255.0 for x in im])

    def nube(self, k):
        self.capa(k)
        n = self._nube.get(k)
        return None if n is None else np.dstack([np.zeros(n.shape + (3,), np.float32), n])

    def vidrio(self, k):
        self.capa(k)
        return self._vidrio.get(k)

    def golpe(self, k):
        """Luz de la palabra k-esima sola (lo que tiene la capa k y no la k-1), ya difuminada."""
        self.capa(k)
        ant = self._tinta.get(k - 1)
        if k - 1 >= 1 and ant is None:
            self.capa(k - 1)
            ant = self._tinta[k - 1]
        return self._tinta[k] if ant is None else np.clip(self._tinta[k] - ant, 0, 1)


def ventana_fondo(bg, m, tope=0.28):
    """Baja la exposicion de la imagen bajo las letras hasta que su luz media no pase de «tope»."""
    p = float(m.sum())
    lum = float((bg.mean(2, keepdims=True) * m).sum() / p) if p > 0 else 0.0
    return bg * min(1.0, tope / max(lum, 1e-3))


def pegar(lienzo, capa, cx, cy):
    """Pega una capa premultiplicada centrada en (cx, cy) sobre lienzo float (H, W, 3 o 4)."""
    h, w = capa.shape[:2]
    H, W = lienzo.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    c = capa[ya - y0:yb - y0, xa - x0:xb - x0]
    a = c[..., 3:4]
    z = lienzo[ya:yb, xa:xb]
    z[..., :3] = z[..., :3] * (1 - a) + c[..., :3]
    if lienzo.shape[2] == 4:
        z[..., 3:4] = z[..., 3:4] * (1 - a) + a


class Bloque:
    def __init__(self, d, W, H, limite_abajo):
        self.desde, self.hasta = d["desde"], d["hasta"]
        self.W = W
        sep = d.get("separacion", SEPARACION_CINE if IDENTIDAD["valor"] == "cine" else SEPARACION) * H
        zig = d.get("zigzag", 0.0) * W
        arriba = d.get("arriba", "auto")
        # Cartel: cada linea de titular llena el mismo ancho, asi la palabra corta sale enorme y la larga
        # baja de cuerpo. Las lineas en cursiva conservan su tamano y se alinean al borde del bloque.
        just = d.get("justificar", 0.80 if IDENTIDAD["valor"] == "cine" else 0)
        just = 0.80 if just is True else float(just or 0)
        alinea = d.get("alinea", "izq" if just else "centro")
        self.just = just
        while True:
            defs = []
            for dl in d["lineas"]:
                dl2 = dict(dl)
                rol = roles().get(dl.get("rol", "base"), {})
                if just and "ancho" not in dl and "tam" not in dl and dl.get("justifica", rol.get("justifica", False)):
                    dl2["ancho"] = just
                defs.append(dl2)
            self.lineas = [Linea(dl2, W, H) for dl2 in defs]
            total = sum(l.alto for l in self.lineas) + sep * (len(self.lineas) - 1)
            tope = 0.10 * H if arriba == "auto" else arriba * H
            if not just or tope + total <= limite_abajo or just <= 0.5:
                break
            just = round(just - 0.03, 3)                 # no cabe: el cartel entero baja de ancho
        self.just = just
        if arriba == "auto":                      # centrado en la zona segura, sobre el sello
            arriba = (0.14 * H + limite_abajo - total) / 2
            arriba = max(0.10 * H, arriba)
        else:
            arriba *= H
        self.abajo = arriba + total
        y = arriba
        self.pos = []
        n_zig = 0
        for l, dl in zip(self.lineas, d["lineas"]):
            dx = l.dx
            if zig and "dx" not in dl and l.e["giro"] == 0:
                dx = zig * (-1 if n_zig % 2 == 0 else 1)
                n_zig += 1
            al = dl.get("alinea", alinea)
            if just and al != "centro" and "dx" not in dl:
                borde = just * W / 2
                dx = (-borde + l.ancho / 2) if al == "izq" else (borde - l.ancho / 2)
            if l.y_fija is not None:                 # «y»: borde superior de la tinta, fijo
                y = l.y_fija * H
            self.pos.append((W / 2 + dx, y + l.alto / 2 + l.dy))
            y += l.alto + sep
        self.desborda = self.abajo > limite_abajo

    def luz(self, lienzo, t, fps):
        """Golpe de luz: la palabra entra sobreexpuesta y se asienta en 4 cuadros (lampara de proyector)."""
        if not (self.desde <= t < self.hasta):
            return
        curva = (1.0, 0.55, 0.28, 0.12)
        for l, (cx, cy) in zip(self.lineas, self.pos):
            for i, en in enumerate(l.en):
                n = int(round((t - en) * fps))
                if 0 <= n < len(curva) and en <= t + 1e-6:
                    g = l.golpe(i + 1) * curva[n] * l.e.get("golpe", 1.0)
                    h, w = g.shape
                    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
                    xa, ya, xb, yb = max(0, x0), max(0, y0), min(lienzo.shape[1], x0 + w), min(lienzo.shape[0], y0 + h)
                    if xa < xb and ya < yb:
                        gg = g[ya - y0:yb - y0, xa - x0:xb - x0][..., None] * np.array([1.0, 1.0, 1.0], np.float32)
                        z = lienzo[ya:yb, xa:xb]
                        z[..., :3] = 1 - (1 - z[..., :3]) * (1 - np.clip(gg, 0, 1))

    def dibujar(self, lienzo, t):
        if not (self.desde <= t < self.hasta):
            return
        limpio = lienzo.copy() if any(l.e.get("ventana") for l in self.lineas) else None
        for l, (cx, cy) in zip(self.lineas, self.pos):
            k = sum(1 for e in l.en if e <= t + 1e-6)
            if k and l.nube(k) is not None:
                pegar(lienzo, l.nube(k), cx, cy)
        for l, (cx, cy) in zip(self.lineas, self.pos):
            k = sum(1 for e in l.en if e <= t + 1e-6)
            if k:
                pegar(lienzo, l.capa(k), cx, cy)
        for l, (cx, cy) in zip(self.lineas, self.pos):     # las transparentes al final, sobre la luz de todas
            k = sum(1 for e in l.en if e <= t + 1e-6)
            if k and l.e.get("ventana"):
                self._ventana(lienzo, limpio, l, l.vidrio(k), cx, cy)

    @staticmethod
    def _ventana(lienzo, limpio, l, v, cx, cy):
        """Letra transparente: por dentro se ve el plano invertido (modo diferencia) y el filo es neon."""
        h, w = v.shape[:2]
        H, W = lienzo.shape[:2]
        x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if xa >= xb or ya >= yb:
            return
        v = v[ya - y0:yb - y0, xa - x0:xb - x0]
        m, filo = v[..., :1], v[..., 1:2]
        z, bg = lienzo[ya:yb, xa:xb], limpio[ya:yb, xa:xb]
        col = np.array(l.color, np.float32) / 255.0
        if lienzo.shape[2] == 4:                          # capa sin imagen: no hay que invertir, va translucida
            aa = np.clip(0.34 + filo * 0.60, 0, 1)
            z[..., :3] = z[..., :3] * (1 - m) + col * aa * m
            z[..., 3:4] = z[..., 3:4] * (1 - m) + aa * m
            return
        # Se baja la luz del plano antes de invertir: la letra sale siempre clara y no se pierde en grises.
        dentro = np.abs(ventana_fondo(bg[..., :3], m) - col * 0.98)
        dentro = 1 - (1 - dentro) * (1 - filo * 0.90)
        z[..., :3] = z[..., :3] * (1 - m) + dentro * m


class Sello:
    """Franja fija con el nombre de la obra o de la serie, mientras cambian los bloques."""

    def __init__(self, d, W, H):
        self.desde, self.hasta = d.get("desde", 0.3), d.get("hasta", 1e9)
        self.y = d.get("y", 0.77) * H
        self.entra = d.get("entra", 0.5)
        if "imagen" in d:
            im = Image.open(d["imagen"]).convert("RGBA")
            w = int(d.get("ancho", 0.88) * W)
            im = im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)
            arr = np.asarray(im, np.float32) / 255.0
            arr[..., :3] *= arr[..., 3:4]
            self.capa = arr
        else:
            cine = IDENTIDAD["valor"] == "cine"            # en cine el sello es un credito: chico y muy abierto
            dl = dict(rol="grande" if not cine else "chica", texto=d["texto"], en=[0] * len(d["texto"].split()),
                      fuente=d.get("fuente", "Montserrat-Black.ttf" if cine else "Poppins-Black.ttf"),
                      tam=d.get("tam", 0.030 if cine else 0.10),
                      tracking=d.get("tracking", 0.32 if cine else 0.02),
                      color=d.get("color", BLANCO if cine else "#FFFFFF"), justifica=False)
            if "ancho" in d:
                dl["ancho"] = d["ancho"]
            l = Linea(dl, W, H)
            self.capa = l.capa(len(l.palabras))
            n = l.nube(len(l.palabras))
            if n is not None:                              # el credito lleva su nube debajo de la luz
                n = n * 0.7
                self.capa = np.dstack([self.capa[..., :3], self.capa[..., 3:4] + n[..., 3:4] * (1 - self.capa[..., 3:4])])
        margen = 0 if "imagen" in d else (0.105 if IDENTIDAD["valor"] == "cine" else 0.05) * W          # las capas de texto traen relleno para el brillo
        self.arriba = self.y - self.capa.shape[0] / 2 + margen

    def dibujar(self, lienzo, t):
        if t < self.desde or t >= self.hasta:
            return
        f = min(1.0, (t - self.desde) / self.entra) if self.entra > 0 else 1.0
        f = min(f, max(0.0, (self.hasta - t) / 0.15))
        pegar(lienzo, self.capa * f, lienzo.shape[1] / 2, self.y)


class Fondos:
    """Lee los clips de fondo cuadro por cuadro con ffmpeg. Corte seco entre uno y otro."""

    def __init__(self, lista, W, H, fps, dur, color, grado=None):
        self.W, self.H, self.fps, self.dur = W, H, fps, dur
        self.grado = grado or {}
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
        self._vin = np.clip((r - 0.35) / 0.65, 0, 1)[..., None] ** 1.6
        self._rng = np.random.default_rng(7)
        self.lista = sorted(lista, key=lambda f: f.get("desde", 0.0))
        self.color = np.array(hex_rgb(color), np.float32) / 255.0
        self.i, self.proc, self.ultimo, self.fijo = -1, None, None, None

    def _abrir(self, i):
        if self.proc:
            self.proc.kill()
            self.proc = None
        f = self.lista[i]
        self.fijo = None
        z = f.get("zoom", 1.0)
        cx, cy = f.get("encuadre", [0.5, 0.5])
        zw, zh = int(round(self.W * z / 2) * 2), int(round(self.H * z / 2) * 2)
        vf = (f"scale={zw}:{zh}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop={self.W}:{self.H}:(iw-{self.W})*{cx}:(ih-{self.H})*{cy}")
        if f.get("desenfoque"):
            vf += f",gblur=sigma={f['desenfoque'] * self.W:.2f}"
        ext = os.path.splitext(f["clip"])[1].lower()
        if ext in (".png", ".jpg", ".jpeg", ".webp"):
            cmd = ["ffmpeg", "-v", "error", "-i", f["clip"], "-vf", vf, "-frames:v", "1",
                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            raw = subprocess.run(cmd, capture_output=True).stdout
            self.fijo = np.frombuffer(raw, np.uint8).reshape(self.H, self.W, 3).astype(np.float32) / 255.0
        else:
            v = f.get("velocidad", 1.0)
            lento = f"setpts=PTS/{v},minterpolate=fps={self.fps}:mi_mode=blend," if v < 1.0 else (
                f"setpts=PTS/{v}," if v > 1.0 else "")
            cmd = ["ffmpeg", "-v", "error", "-ss", str(f.get("inicio", 0.0)), "-i", f["clip"],
                   "-vf", lento + vf + f",fps={self.fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        self.i = i

    def cuadro(self, t):
        if not self.lista:
            return np.broadcast_to(self.color, (self.H, self.W, 3)).copy()
        i = max([k for k, f in enumerate(self.lista) if f.get("desde", 0.0) <= t + 1e-6] or [0])
        if i != self.i:
            self._abrir(i)
        if self.fijo is not None:
            fr = self.fijo
        else:
            raw = self.proc.stdout.read(self.W * self.H * 3)
            if len(raw) == self.W * self.H * 3:
                self.ultimo = np.frombuffer(raw, np.uint8).reshape(self.H, self.W, 3).astype(np.float32) / 255.0
            fr = self.ultimo if self.ultimo is not None else np.zeros((self.H, self.W, 3), np.float32)
        emp = self.lista[i].get("empuje", 0.0)
        if emp:
            sig = self.lista[i + 1].get("desde", self.dur) if i + 1 < len(self.lista) else self.dur
            ini = self.lista[i].get("desde", 0.0)
            u = min(1.0, max(0.0, (t - ini) / max(0.1, sig - ini)))
            z = 1.0 + emp * u
            w, h = self.W / z, self.H / z
            im = Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8))
            im = im.resize((self.W, self.H), Image.BICUBIC,
                           box=((self.W - w) / 2, (self.H - h) / 2, (self.W + w) / 2, (self.H + h) / 2))
            fr = np.asarray(im, np.float32) / 255.0
        return self._graduar(fr, self.lista[i])

    def _graduar(self, fr, f):
        """Unifica el look de clips distintos: contraste, duotono, oscurecido, vineta y grano."""
        g = dict(self.grado)
        g.update(f.get("grado", {}))
        out = fr
        if g.get("saturacion", 1.0) != 1.0:
            gris = out[..., 0:1] * 0.299 + out[..., 1:2] * 0.587 + out[..., 2:3] * 0.114
            out = np.clip(gris + (out - gris) * g["saturacion"], 0, 1)
        if g.get("contraste", 1.0) != 1.0:
            out = np.clip((out - 0.5) * g["contraste"] + 0.5, 0, 1)
        if g.get("negros"):                       # hunde las sombras, como en un edit con correccion de color
            out = np.clip((out - g["negros"]) / (1 - g["negros"]), 0, 1)
        if g.get("tono"):                         # sombras hacia un color, luces hacia otro (look de cine)
            tn = g["tono"]
            lum = out[..., 0:1] * 0.299 + out[..., 1:2] * 0.587 + out[..., 2:3] * 0.114
            cs = np.array(hex_rgb(tn.get("sombras", "#0E2B36")), np.float32) / 255.0
            cl = np.array(hex_rgb(tn.get("luces", "#FFE2B8")), np.float32) / 255.0
            cs, cl = cs - cs.mean(), cl - cl.mean()
            k = tn.get("fuerza", 0.5)
            out = np.clip(out + k * ((1 - lum) ** 1.5 * cs + lum ** 1.5 * cl), 0, 1)
        if g.get("bloom"):                        # las luces sangran sobre lo que las rodea
            ch = (np.clip(out, 0, 1) * 255).astype(np.uint8)
            peq = Image.fromarray(ch).resize((self.W // 4, self.H // 4), Image.BILINEAR)
            luz = np.asarray(peq, np.float32) / 255.0
            luz = np.clip((luz - 0.55) / 0.45, 0, 1) ** 1.5
            peq = Image.fromarray((luz * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(self.W / 4 * 0.035))
            luz = np.asarray(peq.resize((self.W, self.H), Image.BILINEAR), np.float32) / 255.0
            out = 1 - (1 - out) * (1 - luz * g["bloom"])
        if g.get("duotono"):
            a = np.array(hex_rgb(g["duotono"][0]), np.float32) / 255.0
            b = np.array(hex_rgb(g["duotono"][1]), np.float32) / 255.0
            lum = (out[..., 0:1] * 0.299 + out[..., 1:2] * 0.587 + out[..., 2:3] * 0.114)
            duo = a + (b - a) * lum
            c = g.get("cantidad", 1.0)
            out = out * (1 - c) + duo * c
        osc = f.get("oscurecer", g.get("oscurecer", 0.0))
        if osc:
            out = out * (1 - osc)
        if g.get("vineta"):
            out = out * (1 - g["vineta"] * self._vin)
        if g.get("grano"):
            ruido = self._rng.standard_normal((self.H, self.W, 1), dtype=np.float32) * g["grano"]
            out = np.clip(out + ruido, 0, 1)
        return out if out is not fr else fr.copy()

    def cerrar(self):
        if self.proc:
            self.proc.kill()


def envolvente(forma, u):
    """u va de 0 a 1 dentro del destello."""
    if forma == "baja":                    # lleno y luego se disuelve (entrada desde blanco)
        return 1.0 if u < 0.45 else max(0.0, 1 - (u - 0.45) / 0.55)
    if forma == "sube":
        return u
    return u / 0.45 if u < 0.45 else max(0.0, 1 - (u - 0.45) / 0.55)   # pico


class Escena:
    def __init__(self, spec, previa=False):
        self.spec = spec
        W, H = spec.get("formato", [1080, 1920])
        if previa:
            H = int(round(H * 360 / W / 2) * 2)
            W = 360
        self.W, self.H, self.fps = W, H, spec.get("fps", 30)
        self.dur = spec["duracion"]
        cine = IDENTIDAD["valor"] == "cine"
        self.pelicula = dict(halacion=0.40, grano=0.030, golpe=1.0) if cine else dict(halacion=0, grano=0, golpe=0)
        self.pelicula.update(spec.get("pelicula", {}))
        self._rng = np.random.default_rng(11)
        self.sello = Sello(spec["sello"], W, H) if spec.get("sello") else None
        limite = (self.sello.arriba - 0.004 * H) if self.sello else 0.80 * H
        self.bloques = [Bloque(b, W, H, limite) for b in spec["bloques"]]
        self.destellos = list(spec.get("destellos", []))
        if spec.get("entrada_blanco"):
            self.destellos.append(dict(en=0.0, dur=spec["entrada_blanco"], color="#FFFFFF",
                                       fuerza=1.0, forma="baja", encima=False))
        self.fondos = Fondos(spec.get("fondos", []), W, H, self.fps, self.dur, spec.get("fondo_color", "#0E0E12"),
                             spec.get("grado"))
        for i, b in enumerate(self.bloques):
            if b.desborda:
                print(f"AVISO: el bloque {i + 1} baja hasta {b.abajo / H:.2f} del alto y pisa el sello o la zona "
                      f"baja. Quita una linea, baja «tam» o sube «arriba».", file=sys.stderr)

    def _destellos(self, img, t, encima):
        for d in self.destellos:
            if bool(d.get("encima", False)) != encima:
                continue
            u = (t - d["en"]) / d["dur"]
            if 0 <= u < 1:
                f = envolvente(d.get("forma", "pico"), u) * d.get("fuerza", 1.0)
                c = np.array(hex_rgb(d.get("color", "#FFFFFF")), np.float32) / 255.0
                img[..., :3] = img[..., :3] * (1 - f) + c * f

    def cuadro(self, t, solo_capa=False):
        if solo_capa:
            img = np.zeros((self.H, self.W, 4), np.float32)
        else:
            img = self.fondos.cuadro(t)
            self._destellos(img, t, encima=False)
            self._halacion(img)                    # la halacion calida es de la imagen; la letra es neon blanco
        if self.sello:
            self.sello.dibujar(img, t)
        for b in self.bloques:
            b.dibujar(img, t)
        if not solo_capa:
            if self.pelicula.get("golpe", 0) > 0:
                for b in self.bloques:
                    b.luz(img, t, self.fps)
            self._grano(img)
            self._destellos(img, t, encima=True)
        return (np.clip(img, 0, 1) * 255).astype(np.uint8)

    def _halacion(self, img):
        """Las luces de la imagen sangran en rojo, como en pelicula."""
        p = self.pelicula
        if p.get("halacion", 0) > 0:
            ch = (np.clip(img[..., :3], 0, 1) * 255).astype(np.uint8)
            peq = np.asarray(Image.fromarray(ch).resize((self.W // 4, self.H // 4), Image.BILINEAR), np.float32) / 255.0
            lum = peq.max(2)
            luz = np.clip((lum - 0.62) / 0.38, 0, 1) ** 1.3
            g = Image.fromarray((luz * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(self.W / 4 * 0.022))
            halo = np.asarray(g.resize((self.W, self.H), Image.BILINEAR), np.float32) / 255.0
            halo = np.clip(halo - 0.55 * np.clip((img[..., :3].max(2) - 0.62) / 0.38, 0, 1), 0, 1)   # fuera de la luz misma
            tinte = np.array(hex_rgb(p.get("halo_color", "#FF4A1F")), np.float32) / 255.0
            img[..., :3] = 1 - (1 - img[..., :3]) * (1 - halo[..., None] * tinte * p["halacion"])

    def _grano(self, img):
        """Grano fino sobre texto e imagen juntos, para que la letra quede dentro de la pelicula."""
        p = self.pelicula
        if p.get("grano", 0) > 0:
            r = self._rng.standard_normal((self.H // 2 + 1, self.W // 2 + 1), dtype=np.float32)
            r = np.repeat(np.repeat(r, 2, 0), 2, 1)[:self.H, :self.W]
            fino = self._rng.standard_normal((self.H, self.W), dtype=np.float32)
            lum = img[..., :3].mean(2)
            fuerza = p["grano"] * (0.35 + 0.65 * (1 - np.abs(lum * 2 - 1)))     # mas grano en medios tonos
            img[..., :3] = np.clip(img[..., :3] + ((r * 0.6 + fino * 0.6) * fuerza)[..., None], 0, 1)


def main():
    ap = argparse.ArgumentParser(description="Gancho de texto apilado palabra por palabra")
    ap.add_argument("spec")
    ap.add_argument("salida", nargs="?")
    ap.add_argument("--previa", action="store_true", help="render a 360 px de ancho")
    ap.add_argument("--cuadro", nargs=2, metavar=("SEG", "PNG"))
    ap.add_argument("--hoja", metavar="JPG")
    ap.add_argument("--cada", type=float, default=0.2)
    ap.add_argument("--capa", action="store_true", help="exporta solo texto y sello con transparencia (ProRes 4444)")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.spec))
    for f in spec.get("fondos", []):
        if not os.path.isabs(f["clip"]):
            f["clip"] = os.path.join(base, f["clip"])
    if spec.get("sello", {}).get("imagen") and not os.path.isabs(spec["sello"]["imagen"]):
        spec["sello"]["imagen"] = os.path.join(base, spec["sello"]["imagen"])

    IDENTIDAD["valor"] = spec.get("identidad", "cine")
    if IDENTIDAD["valor"] not in ("cine", "referencia"):
        sys.exit("«identidad» debe ser «cine» (la propia) o «referencia» (la replica medida).")
    completar_tiempos(spec, base)

    if a.cuadro:
        e = Escena(spec, a.previa)
        t = float(a.cuadro[0])
        if e.fondos.lista:                 # avanza el fondo hasta t para que el cuadro sea el real
            i = max([k for k, f in enumerate(e.fondos.lista) if f.get("desde", 0.0) <= t] or [0])
            f = e.fondos.lista[i]
            f["inicio"] = f.get("inicio", 0.0) + max(0.0, t - f.get("desde", 0.0))
        Image.fromarray(e.cuadro(t)).save(a.cuadro[1])
        e.fondos.cerrar()
        return
    if a.hoja:
        e = Escena(spec, True)
        n = int(e.dur * e.fps)
        paso = max(1, int(round(a.cada * e.fps)))
        tiles = []
        for i in range(n):
            fr = e.cuadro(i / e.fps)
            if i % paso == 0:
                im = Image.fromarray(fr).resize((180, int(180 * e.H / e.W)))
                ImageDraw.Draw(im).text((4, 2), f"{i / e.fps:.2f}", fill=(0, 255, 255))
                tiles.append(im)
        cols = 10
        filas = (len(tiles) + cols - 1) // cols
        hoja = Image.new("RGB", (cols * 180, filas * tiles[0].height))
        for k, im in enumerate(tiles):
            hoja.paste(im, ((k % cols) * 180, (k // cols) * im.height))
        hoja.save(a.hoja, quality=88)
        e.fondos.cerrar()
        return
    if not a.salida:
        ap.error("falta el archivo de salida")
    e = Escena(spec, a.previa)
    n = int(round(e.dur * e.fps))
    if a.capa:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{e.W}x{e.H}",
               "-r", str(e.fps), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
               "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", a.salida]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{e.W}x{e.H}",
               "-r", str(e.fps), "-i", "-"]
        audio = spec.get("audio")
        if audio:
            cmd += ["-i", audio if os.path.isabs(audio) else os.path.join(base, audio), "-map", "0:v", "-map", "1:a",
                    "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-t", f"{e.dur:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", a.salida]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        fr = e.cuadro(i / e.fps, solo_capa=a.capa)
        if a.capa:                          # de premultiplicado a alfa recto
            f = fr.astype(np.float32)
            al = np.maximum(f[..., 3:4], 1)
            f[..., :3] = np.clip(f[..., :3] * 255.0 / al, 0, 255)
            fr = f.astype(np.uint8)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    e.fondos.cerrar()
    print(f"listo: {a.salida} ({e.W}x{e.H}, {n} cuadros)")


if __name__ == "__main__":
    main()
