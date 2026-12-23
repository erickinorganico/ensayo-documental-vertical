// Página que corre dentro de Chrome sin ventana: usa el motor original de VHS Productions
// (repo dmitrykurash/vhs-productions, MIT) y le entrega los cuadros de un video ya montado.
// La diferencia con el editor del sitio: las transiciones (grupo D) caen en los cortes reales
// del video, no en un ciclo contra las muestras del sitio.
import * as motor from "@vhs/app/src/engine";
import * as navegador from "@vhs/app/src/reel";
import { FOOTAGE } from "@vhs/app/src/footage";
import * as S from "@vhs/app/src/stack";
import { merge, specOf, paramsOf, ENGINE_EFFECTS, buildStack, type EngineEffect, type Built } from "@vhs/app/src/engine/effects";
import { planOf, planAt, NOISE_LOOP } from "@vhs/app/src/engine/plan";
import { inputs, type Pictures } from "@vhs/app/src/engine/frame";
import { getStage, givePhoto } from "@vhs/app/src/engine/stage";
import { loadPhoto } from "@vhs/app/src/engine/sources";
import { scaleOf, footageKey } from "@vhs/app/src/engine/shape";
import { frameAt, sequence, type Enter } from "@vhs/engine/machina/film";
import { breathe, flat } from "@vhs/engine/machina/presets";
import type { FootageDef, Layer } from "@vhs/app/src/types";

const SPAN = 0.92; // encuadre base del editor (effects.ts)
const MOTOR = new Map(ENGINE_EFFECTS.map((e) => [e.id, e])); // con sus recetas (la lista pública solo trae las fichas)
const LLENO = 0.945 / (1.14); // el editor recorta cerca de 19 % de cada video subido; con esto se ve el cuadro completo
const RELOJ = 30; // el reloj de los filtros siempre es de 30 por segundo
type Tramo = { a: number; b: number; look: string; luz: number; mira: [number, number] }; // a, b en cuadros del video
type Args = { tramos: Tramo[]; ancho: number; alto: number; w0: number; h0: number; fps: number; total: number; cortes: number[]; margen: number; fugas: number[] | null };
type Look = { base: Layer[]; trans: { e: EngineEffect; p: any } | null; enter: Enter | null; reel: any; reelFuga: any; entero: Built | null; motor: boolean; propio: boolean; whys: string[] };

const catalogo = S.makeCatalog([...motor.EFFECTS, ...navegador.EFFECTS] as any, FOOTAGE);
const capas = (screen: any, lado: "engine" | "reel"): Layer[] =>
  S.sideIds(catalogo, screen.ids, lado).map((id: string) => {
    const effect = (MOTOR.get(id) ?? catalogo.byId.get(id)) as any;
    return { effect, params: S.settingsOf(effect, screen.params[id]) } as Layer;
  });

const def = (id: string, a: Args): FootageDef =>
  ({ id, label: id, kind: "upload", clip: "", fps: a.fps, aspect: a.w0 / a.h0,
     upload: { file: null as any, url: id, width: a.w0, height: a.h0, duration: a.total / a.fps, audio: false } }) as any;

let A: Args, FA: FootageDef, FB: FootageDef, tomas: { len: number; g: FootageDef; enter?: Enter }[] = [];
const LK = new Map<string, Look>();
const cache = new Map<number, Promise<ImageBitmap>>();
const traer = (i: number) => {
  let p = cache.get(i);
  if (!p) {
    p = fetch(`/cuadro/${i}`).then((r) => { if (!r.ok) throw new Error(`cuadro ${i}: ${r.status}`); return r.blob(); }).then((b) => createImageBitmap(b));
    cache.set(i, p);
    while (cache.size > 24) { const k = cache.keys().next().value!; cache.get(k)!.then((b) => b.close?.(), () => {}); cache.delete(k); }
  }
  return p;
};

const leerLook = async (hash: string, fin: number): Promise<Look> => {
  const leido = S.parseAddress(catalogo, hash);
  if (!leido) throw new Error(`No se entiende el look: ${hash}`);
  const eng = capas(leido.screen, "engine"), reel = capas(leido.screen, "reel");
  const tr = [...eng].reverse().find((l) => (l.effect as any).transition);
  const trans = tr ? { e: tr.effect as any as EngineEffect, p: paramsOf(tr.effect, tr.params) } : null;
  let enter: Enter | null = null;
  if (trans) {
    const e0 = trans.e.transition!.enter(trans.p), lento = Number(trans.p.slow) || 1;
    enter = { ...e0, pre: Math.max(1, Math.round(e0.pre * lento)), post: Math.max(1, Math.round(e0.post * lento)) };
  }
  // F01, F04, F05 y F06 leen el video directo (otros momentos de la toma): van solos y sin tubo debajo
  const propio = !eng.length && !!reel.length && !!(reel[0].effect as any).first;
  const abrir = (c: Layer[]) => navegador.offline({ layers: c, footage: FA, width: A.ancho, height: A.alto, frames: fin, from: 0, under: !propio, footageAt: async (s: number) => traer(Math.min(A.total - 1, Math.max(0, Math.round(s * A.fps)))) } as any);
  // B12 y B14 son tomas completas de la película original: el motor las arma él mismo
  const entero = eng.some((l) => (l.effect as any).whole) ? buildStack(eng, FA) : null;
  if (eng.length) {
    const st = getStage(A.ancho, A.alto);
    // E07: fotos de lugares con pantallas
    for (const l of eng) { const r = (l.effect as any).recipe?.(paramsOf(l.effect, l.params), FA, 0, aspecto(), 0); if (r?.place) givePhoto(st, r.place.name, await loadPhoto(r.place.name)); }
  }
  // C10 suelta una fuga cada segundo; con `fugas` solo entra en los instantes pedidos
  const sinFuga = A.fugas ? reel.filter((l) => l.effect.id !== "C10") : reel;
  return {
    base: eng.filter((l) => !(l.effect as any).transition), trans, enter, entero, propio, motor: eng.length > 0, whys: (leido as any).whys ?? [],
    reel: sinFuga.length ? await abrir(sinFuga) : null,
    reelFuga: A.fugas?.length && sinFuga.length < reel.length ? await abrir(reel) : null,
  };
};
const aReloj = (x: number) => Math.round((x * RELOJ) / A.fps);
/** El tramo que manda en el cuadro t del reloj. */
const tramoEn = (t: number) => { for (let k = A.tramos.length - 1; k > 0; k--) if (t >= aReloj(A.tramos[k].a)) return A.tramos[k]; return A.tramos[0]; };

const iniciar = async (a: Args) => {
  for (const l of LK.values()) { l.reel?.dispose(); l.reelFuga?.dispose(); }
  LK.clear();
  A = a;
  FA = def("toma-a", a); FB = def("toma-b", a);
  const fin = Math.max(1, aReloj(a.total));
  for (const t of a.tramos) if (!LK.has(t.look)) LK.set(t.look, await leerLook(t.look, fin));
  // las tomas del video: cada corte usa la transición del look que entra (o la del que sale)
  const cs = a.cortes.map(aReloj).filter((x) => x > 0 && x < fin), bordes = [0], entra: (Enter | undefined)[] = [undefined];
  for (const c of cs) {
    const e = LK.get(tramoEn(c).look)!.enter ?? LK.get(tramoEn(c - 1).look)!.enter;
    if (e && c - bordes[bordes.length - 1] >= 2) { bordes.push(c); entra.push(e); }
  }
  bordes.push(fin);
  tomas = [];
  for (let k = 0; k + 1 < bordes.length; k++) {
    const len = bordes[k + 1] - bordes[k], sig = bordes[k + 2] !== undefined ? entra[k + 1] : undefined;
    // en una toma muy corta la transición se encoge para no pisar la siguiente
    const e = entra[k] && { ...entra[k]!, post: Math.max(1, Math.min(entra[k]!.post, len - (sig ? Math.min(sig.pre, len >> 1) : 0))), pre: Math.max(1, Math.min(entra[k]!.pre, (bordes[k] - bordes[k - 1]) >> 1)) };
    tomas.push({ len, g: k % 2 ? FB : FA, enter: e });
  }
  return { avisos: [...LK].flatMap(([h, l]) => l.whys.map((w: any) => `${h}: ${typeof w === "string" ? w : JSON.stringify(w)}`)), looks: LK.size, cortes: tomas.length - 1 };
};

const aspecto = () => A.w0 / A.h0;
/** Ancho del video, en anchos de tubo, para que se vea completo. */
const anchoVisible = () => 0.945 * Math.min(1, 0.75 * aspecto());
const toma = (g: FootageDef, t: number, f: number) => {
  // f: el cuadro que manda para esta toma (la que sale conserva su look mientras se rompe)
  const tr = tramoEn(f), L = LK.get(tr.look)!, a = aspecto();
  const R = merge([{ cam: breathe(flat(SPAN), t) }, ...L.base.flatMap((l) => { const e = l.effect as any as EngineEffect; return e.recipe ? [e.recipe(paramsOf(e, l.params), g, t, a, 0)] : []; })]);
  const s: any = specOf(g, t, R, a, 0), p = s.look.plate;
  const look = { ...s.look };
  if (A.margen < 1) {
    // los instrumentos (B13, B15, B16) reciben el video completo dentro de su propio cuadro 4:3
    if (look.video) look.video = { ...look.video, w: anchoVisible() };
    // muro de imágenes y pantallas de un cuarto: cada pantalla es 4:3 y se llena con el centro del video
    if (p && (look.tile || look.room)) look.plate = { ...p, w: Math.max(1, 0.75 * a) };
    // las fotos de cuartos son horizontales: en vertical la cámara se acerca hasta llenar el alto
    if (look.room && a < 16 / 9) look.room = { ...look.room, at: [look.room.at[0] + (tr.mira[0] - 0.5) * 0.7, 0.5], span: Math.min(look.room.span, 0.98 * (9 / 16) * a) };
  }
  if (p && !look.room && !look.tile) {
    const w = p.w * (LLENO + (1 - LLENO) * A.margen);
    look.plate = { ...p, w, gain: (p.gain ?? 0.75) * tr.luz };
    const c = look.cam, [x, y] = tr.mira;
    look.cam = { ...c, at: [c.at[0] + (x - 0.5) * w, c.at[1] + ((y - 0.5) * w * 4) / 3 / a] };
  }
  return { ...s, look };
};
// una viñeta mayor a 1 deja luz negativa en las esquinas de un cuadro vertical y salen blancas
const sinEsquinas = (e: any) => { if (e.final.uVig > 1) e.final = { ...e.final, uVig: 1 }; };
const dibujarMotor = async (i: number, t: number): Promise<HTMLCanvasElement> => {
  const stage = getStage(A.ancho, A.alto);
  const L = LK.get(tramoEn(t).look)!;
  if (L.entero) {
    const ahora = await traer(i), previo = await traer(Math.max(0, i - 1));
    const obra = A.margen < 1 ? { ...L.entero, frame: (x: number) => { const fr = L.entero!.frame(x), v = fr.a.look.video as any; return v && v.kind !== "scan" ? { ...fr, a: { ...fr.a, look: { ...fr.a.look, video: { ...v, w: anchoVisible() } } } } as any : fr; } } : L.entero;
    const plan = planAt(obra, t, scaleOf(A.ancho, A.alto));
    if (A.margen < 1 && plan.a.fit !== undefined) plan.a = { ...plan.a, fit: anchoVisible() };
    const e = inputs(plan, () => true, { frame: () => ahora, before: () => previo, started: () => true });
    if ("wait" in e) throw new Error(`cuadro ${i}: falta una imagen`);
    sinEsquinas(e);
    stage.engine.render(e);
    return stage.canvas;
  }
  const shots = sequence(0, tomas.map((k) => ({ name: k.g.id, len: k.len, cut: 0, pulse: false, enter: k.enter, make: (_l: number, f: number) => toma(k.g, t, f) })) as any);
  const fr = frameAt(shots, t);
  // qué cuadro del video se ve en cada una de las dos tomas mientras dura la transición
  const idDe = (s: any) => s?.plate?.name ?? s?.footage?.clip;
  const actual = tomas.length < 2 ? 0 : shots.findIndex((s: any) => t >= s.from && t < s.to);
  const enSrc = (x: number) => Math.min(A.total - 1, Math.max(0, Math.round((x * A.fps) / RELOJ)));
  const img = new Map<string, ImageBitmap>();
  const aqui = tomas[Math.max(0, actual)]?.g ?? FA;
  img.set(footageKey(aqui), await traer(i));
  if (fr.b) {
    const saliendo = idDe(fr.a) === aqui.id;
    const corte = saliendo ? shots[actual].to : shots[actual].from;
    const iCorte = enSrc(corte);
    const otro = aqui === FA ? FB : FA;
    img.set(footageKey(otro), await traer(saliendo ? Math.min(A.total - 1, iCorte + 1) : Math.max(0, iCorte - 1)));
  }
  const antes = await traer(Math.max(0, i - 1));
  const fotos: Pictures = { frame: (f) => img.get(footageKey(f)) ?? null, before: () => antes, started: () => true };
  const plan = planOf(fr, t % NOISE_LOOP, scaleOf(A.ancho, A.alto), aspecto(), (id) => (id === FA.id ? FA : id === FB.id ? FB : undefined));
  const e = inputs(plan, () => true, fotos);
  if ("wait" in e) throw new Error(`cuadro ${i}: falta una imagen`);
  sinEsquinas(e);
  stage.engine.render(e);
  return stage.canvas;
};

const cuadro = async (i: number, tipo: string, calidad: number) => {
  const t = Math.round((i * RELOJ) / A.fps);
  const L = LK.get(tramoEn(t).look)!;
  // sin filtros de señal ni de tubo, los de película van directo sobre el video
  let c: any = L.motor ? await dibujarMotor(i, t) : await traer(i);
  const f = L.reelFuga ? (A.fugas ?? []).findIndex((x) => { const d = t - Math.round((x * RELOJ) / A.fps); return d >= 0 && d < 7; }) : -1;
  // cada fuga usa otro segundo del reloj, así cada una entra desde otro lado
  if (f >= 0) c = await L.reelFuga.frame((f % 7) * RELOJ + t - Math.round((A.fugas![f] * RELOJ) / A.fps), c, null);
  else if (L.reel) c = await L.reel.frame(t, c, null);
  if (!c.toBlob) { const k = document.createElement("canvas"); k.width = A.ancho; k.height = A.alto; k.getContext("2d")!.drawImage(c, 0, 0, A.ancho, A.alto); c = k; }
  const blob: Blob = await new Promise((r) => c.toBlob((b: Blob) => r(b), tipo, calidad));
  const r = await fetch(`/listo/${i}`, { method: "POST", body: blob });
  if (!r.ok) throw new Error(`no se guardó el cuadro ${i}`);
  return true;
};

// Una muestra del sitio tal como la dibuja el editor (para comparar con la referencia)
const muestraSitio = async (hash: string, ancho: number, alto: number, n: number, tipo: string, calidad: number) => {
  const { screen } = S.parseAddress(catalogo, hash)! as any;
  const footage = FOOTAGE.find((f) => f.id === screen.footage) ?? FOOTAGE[0];
  const eng = capas(screen, "engine"), reel = capas(screen, "reel");
  const em = await motor.offline({ layers: eng, footage, width: ancho, height: alto, frames: n, from: 0, under: false, footageAt: null } as any);
  const er = reel.length ? await navegador.offline({ layers: reel, footage, width: ancho, height: alto, frames: n, from: 0, under: true, footageAt: null } as any) : null;
  const url = (k: number) => `machina/clips/${footage.clip}/${String(k).padStart(3, "0")}.jpg`;
  const carga = async (k: number) => createImageBitmap(await (await fetch(url(k))).blob());
  let previa: any = null;
  for (let i = 0; i < n; i++) {
    const pic = await carga(Math.floor((i * footage.fps) / 30) % (footage.count ?? 97));
    let c: any = await em.frame(i, pic as any, previa);
    previa = pic;
    if (er) c = await er.frame(i, c, null);
    const blob: Blob = await new Promise((r) => c.toBlob((b: Blob) => r(b), tipo, calidad));
    await fetch(`/listo/${i}`, { method: "POST", body: blob });
  }
  return n;
};
(window as any).vhs = { iniciar, cuadro, muestraSitio };
