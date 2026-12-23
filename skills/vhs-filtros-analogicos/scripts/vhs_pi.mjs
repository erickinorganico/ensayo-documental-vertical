#!/usr/bin/env node
// Aplica un look de VHS Productions a un video ya montado, sin abrir el editor.
//   node vhs_pi.mjs entrada.mp4 salida.mp4 --look "#A13+C08?A13.track=0.2" [opciones]
//   node vhs_pi.mjs entrada.mp4 salida.mp4 --plan plan.json
// Ver SKILL.md para las opciones.
import { spawn, spawnSync, execFileSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createRequire } from "node:module";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2), libres = [], op = {};
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith("--")) { const k = argv[i].slice(2); op[k] = argv[i + 1] !== undefined && !argv[i + 1].startsWith("--") ? argv[++i] : true; }
  else libres.push(argv[i]);
}
const morir = (m) => { console.error(m); process.exit(1); };
const LOOKS = JSON.parse(fs.readFileSync(path.join(AQUI, "looks.json"), "utf8"));
const resolver = (l) => { if (l === null || l === "limpio") return null; if (String(l).startsWith("#")) return l; const x = LOOKS[l]; if (!x) morir(`No existe el look "${l}". Hay: ${Object.keys(LOOKS).join(", ")}`); return x.look; };
if (op.lista) { for (const [k, v] of Object.entries(LOOKS)) console.log(`${k}\n   ${v.uso}\n   ${v.look}`); process.exit(0); }

// ------------------------------------------------------------------ el repo original
const REPO = path.resolve(op.repo || process.env.VHS_REPO || ["E:/PensamientosInorganicos/Herramientas/vhs-productions", path.join(os.homedir(), "vhs-productions")].find((p) => fs.existsSync(path.join(p, "AGENTS.md"))) || path.join(os.homedir(), "vhs-productions"));
const npm = (args) => { const r = spawnSync("npm", args, { cwd: REPO, stdio: ["ignore", "ignore", "inherit"], shell: process.platform === "win32" }); if (r.status) morir(`npm ${args.join(" ")} falló en ${REPO}`); };
if (!fs.existsSync(path.join(REPO, "AGENTS.md"))) {
  console.log(`Bajando el motor a ${REPO} ...`);
  const r = spawnSync("git", ["clone", "--depth", "1", "https://github.com/dmitrykurash/vhs-productions.git", REPO], { stdio: "inherit" });
  if (r.status) morir("No se pudo clonar el repo.");
}
if (!fs.existsSync(path.join(REPO, "node_modules", "esbuild"))) { console.log("Instalando dependencias ..."); npm(["install", "--no-audit", "--no-fund"]); }
if (!fs.existsSync(path.join(REPO, "app/.media"))) { console.log("Preparando texturas (una sola vez, cerca de un minuto) ..."); npm(["run", "media"]); }
if (!fs.existsSync(path.join(REPO, "app/dist/index.html"))) npm(["run", "build"]);

const empaquetar = async () => {
  const req = createRequire(path.join(REPO, "package.json"));
  const esbuild = req("esbuild");
  const { reelPlugin } = await import(pathToFileURL(path.join(REPO, "app/src/reel/esbuild-plugin.mjs")).href);
  const alias = { name: "vhs", setup(b) { b.onResolve({ filter: /^@vhs\// }, (a) => b.resolve("./" + a.path.slice(5), { resolveDir: REPO, kind: a.kind })); } };
  const r = await esbuild.build({ stdin: { contents: fs.readFileSync(path.join(AQUI, "pagina.ts"), "utf8"), resolveDir: REPO, loader: "ts", sourcefile: "pagina.ts" }, bundle: true, format: "iife", target: "es2022", jsx: "automatic", write: false, minify: true, define: { "process.env.NODE_ENV": '"production"' }, loader: { ".json": "json" }, logLevel: "error", plugins: [alias, reelPlugin()] });
  return r.outputFiles[0].text;
};

// ------------------------------------------------------------------ medir y cortar
const FF = op.ffmpeg || "ffmpeg", FP = op.ffprobe || "ffprobe";
const medir = (f) => {
  const j = JSON.parse(execFileSync(FP, ["-v", "error", "-show_streams", "-show_format", "-of", "json", f], { maxBuffer: 1 << 26 }));
  const v = j.streams.find((s) => s.codec_type === "video");
  if (!v) morir(`${f} no tiene video`);
  const [n, d] = (v.avg_frame_rate !== "0/0" ? v.avg_frame_rate : v.r_frame_rate).split("/").map(Number);
  const rot = Math.abs(Number(v.side_data_list?.find((s) => s.rotation !== undefined)?.rotation ?? 0)) % 180 === 90;
  return { w: rot ? v.height : v.width, h: rot ? v.width : v.height, fps: n / d, fpsTxt: `${n}/${d}`, dur: Number(j.format.duration), audio: j.streams.some((s) => s.codec_type === "audio") };
};
const detectarCortes = (f, umbral) => {
  const r = spawnSync(FF, ["-hide_banner", "-i", f, "-vf", `scale=320:-2,select='gt(scene,${umbral})',showinfo`, "-an", "-f", "null", "-"], { encoding: "utf8", maxBuffer: 1 << 28 });
  return [...r.stderr.matchAll(/pts_time:([\d.]+)/g)].map((m) => Number(m[1]));
};
const par = (x) => Math.max(2, Math.round(x / 2) * 2);

// ------------------------------------------------------------------ Chrome
const buscarChrome = () => {
  const c = [op.chrome, process.env.CHROME, "C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", "/opt/google/chrome/chrome"];
  return c.find((x) => typeof x === "string" && fs.existsSync(x)) || morir("No encontré Chrome ni Edge: usa --chrome <ruta>.");
};
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const abrirChrome = async (url) => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "vhs-pi-"));
  const gpu = process.platform === "linux" ? ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] : ["--use-angle=default"];
  const ch = spawn(buscarChrome(), ["--headless=new", "--no-first-run", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", ...(process.platform === "linux" ? ["--no-sandbox", "--disable-dev-shm-usage"] : []), ...gpu, "--ignore-gpu-blocklist", "--no-proxy-server", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "about:blank"], { stdio: "ignore" });
  const cerrar = () => { try { ch.kill("SIGKILL"); } catch {} try { fs.rmSync(dir, { recursive: true, force: true, maxRetries: 3 }); } catch {} };
  let puerto = 0;
  for (let i = 0; i < 120 && !puerto; i++) { await espera(250); try { puerto = Number(fs.readFileSync(path.join(dir, "DevToolsActivePort"), "utf8").split("\n")[0]); } catch {} }
  if (!puerto) { cerrar(); morir("Chrome no arrancó."); }
  const pag = (await (await fetch(`http://127.0.0.1:${puerto}/json`)).json()).find((t) => t.type === "page");
  const ws = new WebSocket(pag.webSocketDebuggerUrl);
  await new Promise((r, x) => { ws.onopen = r; ws.onerror = x; });
  let id = 0; const pend = new Map();
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
  const enviar = (method, params = {}) => new Promise((r) => { const n = ++id; pend.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  const evaluar = async (expr) => {
    const r = await enviar("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    const e = r.result?.exceptionDetails; if (e) throw new Error(e.exception?.description ?? e.text);
    return r.result?.result?.value;
  };
  await enviar("Page.navigate", { url });
  for (let i = 0; i < 200; i++) { if (await evaluar("typeof window.vhs === 'object'").catch(() => false)) return { evaluar, cerrar }; await espera(100); }
  cerrar(); morir("La página del motor no cargó.");
};

// ------------------------------------------------------------------ servidor local
const servidor = (js, lector, guardar) => new Promise((ok) => {
  const TIPOS = { ".png": "image/png", ".jpg": "image/jpeg", ".mp4": "video/mp4", ".json": "application/json", ".woff2": "font/woff2" };
  const dist = path.join(REPO, "app/dist");
  const s = http.createServer(async (q, r) => {
    const p = decodeURIComponent(new URL(q.url, "http://x").pathname);
    try {
      if (p === "/") return r.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }).end("<!doctype html><meta charset=utf-8><body style='margin:0;background:#000'><script src=/motor.js></script>");
      if (p === "/motor.js") return r.writeHead(200, { "Content-Type": "text/javascript; charset=utf-8" }).end(js);
      if (p.startsWith("/cuadro/")) { const b = await lector(Number(p.slice(8))); return r.writeHead(200, { "Content-Type": "image/jpeg" }).end(b); }
      if (p.startsWith("/listo/")) { const t = []; for await (const x of q) t.push(x); guardar(Number(p.slice(7)), Buffer.concat(t)); return r.writeHead(200).end("ok"); }
      const f = path.join(dist, p);
      if (!f.startsWith(dist) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.writeHead(404).end();
      const n = fs.statSync(f).size, m = /bytes=(\d+)-(\d*)/.exec(q.headers.range ?? ""), tipo = TIPOS[path.extname(f)] ?? "application/octet-stream";
      if (m) { const a = +m[1], b = m[2] ? Math.min(n - 1, +m[2]) : n - 1; r.writeHead(206, { "Content-Type": tipo, "Content-Range": `bytes ${a}-${b}/${n}`, "Content-Length": b - a + 1, "Accept-Ranges": "bytes" }); return fs.createReadStream(f, { start: a, end: b }).pipe(r); }
      r.writeHead(200, { "Content-Type": tipo, "Content-Length": n, "Accept-Ranges": "bytes" }); fs.createReadStream(f).pipe(r);
    } catch (e) { r.writeHead(500).end(String(e)); }
  });
  s.listen(0, "127.0.0.1", () => ok(s));
});

// Los cuadros del video, leídos en orden y guardados unos cuantos hacia atrás y hacia adelante
const lectorDe = (f, w, h, fps, total, desde = 0) => {
  const mem = new Map(); let sig = 0, fin = false, buf = Buffer.alloc(0), pedido = 0; const colas = [];
  const p = spawn(FF, ["-v", "error", ...(desde ? ["-ss", String(desde)] : []), "-i", f, "-an", "-vf", `fps=${fps},scale=${w}:${h}:flags=lanczos`, "-frames:v", String(total), "-c:v", "mjpeg", "-q:v", "2", "-pix_fmt", "yuvj444p", "-f", "image2pipe", "-"], { stdio: ["ignore", "pipe", "inherit"] });
  const revisar = () => { for (let k = colas.length - 1; k >= 0; k--) { const c = colas[k]; const i = Math.min(c.i, fin ? sig - 1 : c.i); if (mem.has(i)) { colas.splice(k, 1); c.ok(mem.get(i)); } else if (fin || i < sig) { colas.splice(k, 1); c.no(new Error(`cuadro ${c.i} fuera de memoria`)); } } };
  const FIN = Buffer.from([0xff, 0xd9]);
  p.stdout.on("data", (d) => {
    let ini = Math.max(0, buf.length - 1); buf = Buffer.concat([buf, d]);
    for (let j; (j = buf.indexOf(FIN, ini)) >= 0; ini = 0) { mem.set(sig++, buf.subarray(0, j + 2)); buf = Buffer.from(buf.subarray(j + 2)); }
    for (const k of mem.keys()) if (k < pedido - 90) mem.delete(k); else break;
    revisar(); if (sig > pedido + 120) p.stdout.pause();
  });
  p.stdout.on("end", () => { fin = true; revisar(); });
  return { leer: (i) => new Promise((ok, no) => { pedido = Math.max(pedido, i); if (sig <= pedido + 60) p.stdout.resume(); colas.push({ i, ok, no }); revisar(); }), cerrar: () => p.kill() };
};

// ------------------------------------------------------------------ un tramo con un look
const JS = await empaquetar();
const CALIDAD = 0.96, MARGEN = Number(op.margen ?? 0);
const renderTramo = async ({ entrada, tramos, W, H, m, fps, desde, total, cortes, destino, crf, etiqueta }) => {
  const enc = spawn(FF, ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", m.fpsTxt, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", String(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-map_metadata", "-1", destino], { stdio: ["pipe", "inherit", "inherit"] });
  const lec = lectorDe(entrada, W, H, m.fpsTxt, total, desde);
  const listos = new Map(); let escribe = 0;
  const srv = await servidor(JS, lec.leer, (i, b) => { listos.set(i, b); while (listos.has(escribe)) { enc.stdin.write(listos.get(escribe)); listos.delete(escribe++); } });
  const url = `http://127.0.0.1:${srv.address().port}/`;
  const n = Math.max(1, Math.min(Number(op.hilos) || (process.platform === "linux" ? Math.min(4, os.cpus().length) : 2), total));
  const chs = await Promise.all(Array.from({ length: n }, () => abrirChrome(url)));
  const t0 = Date.now(); let sig = 0, hechos = 0;
  try {
    const inf = await Promise.all(chs.map((c) => c.evaluar(`vhs.iniciar(${JSON.stringify({ tramos, ancho: W, alto: H, w0: m.w, h0: m.h, fps, total, cortes, margen: MARGEN, fugas: FUGAS && FUGAS.map((x) => Math.round(x * fps) - Math.round(desde * fps)).filter((x) => x > -7 && x < total) })})`)));
    if (inf[0].avisos.length) console.log("  avisos del motor:", inf[0].avisos.join(" | "));
    console.log(`  ${etiqueta}: ${total} cuadros, ${inf[0].looks} look(s), transición en ${inf[0].cortes} corte(s)`);
    await Promise.all(chs.map(async (c) => {
      while (sig < total) {
        while (sig - escribe > 40) await espera(20);
        const i = sig++; if (i >= total) break;
        await c.evaluar(`vhs.cuadro(${i},"image/jpeg",${CALIDAD})`);
        if (++hechos % 100 === 0 || hechos === total) console.log(`  ${hechos}/${total} (${((Date.now() - t0) / hechos / 1000).toFixed(2)} s por cuadro)`);
      }
    }));
  } finally { chs.forEach((c) => c.cerrar()); lec.cerrar(); srv.closeAllConnections?.(); srv.close(); }
  enc.stdin.end();
  await new Promise((r, x) => enc.on("close", (c) => (c ? x(new Error("ffmpeg falló al escribir")) : r())));
};

// ------------------------------------------------------------------ principal
if (op.sitio) {
  // réplica exacta de una dirección del sitio sobre su propia muestra
  const [salida] = libres, n = Number(op.cuadros) || 90, W = Number(op.ancho) || 960, H = par((W * 9) / 16);
  const enc = spawn(FF, ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-map_metadata", "-1", salida], { stdio: ["pipe", "inherit", "inherit"] });
  const srv = await servidor(JS, async () => Buffer.alloc(0), (i, b) => enc.stdin.write(b));
  const c = await abrirChrome(`http://127.0.0.1:${srv.address().port}/`);
  try { await c.evaluar(`vhs.muestraSitio(${JSON.stringify(op.sitio)},${W},${H},${n},"image/jpeg",0.96)`); } finally { c.cerrar(); srv.closeAllConnections?.(); srv.close(); }
  enc.stdin.end(); await new Promise((r) => enc.on("close", r)); console.log("listo", salida); process.exit(0);
}
const [entrada, salida] = libres;
if (!entrada || !salida || (!op.look && !op.plan && !op.catalogo)) morir('Uso: node vhs_pi.mjs entrada.mp4 salida.mp4 --look <nombre o "#dirección"> | --plan plan.json   (--lista muestra los looks)');
const m = medir(entrada), fps = m.fps;
const luzDe = (l) => Number(op.luz ?? LOOKS[l]?.luz ?? 1), MIRA = op.mira ? String(op.mira).split(",").map(Number) : [0.5, 0.5];
const listaT = (v) => (v === undefined || v === "segundo" ? null : v === "no" ? [] : Array.isArray(v) ? v : String(v).split(",").map(Number));
const FUGAS = listaT(op.fugas ?? (op.plan ? JSON.parse(fs.readFileSync(op.plan, "utf8")).fugas : undefined)); // null: una por segundo, como el sitio
// ------------------------------------------------------------------ hoja para elegir look
if (op.hoja) {
  // node vhs_pi.mjs video.mp4 hoja.jpg --look a,b,"#..." --hoja 0.9,4.8,9.5   -> una fila por look
  const looks = String(op.look).split(/,(?=#|[a-z])/), ts = String(op.hoja).split(",").map(Number).sort((a, b) => a - b);
  const W = par(Number(op.ancho) || 360), H = par((W * m.h) / m.w), total = Math.round(m.dur * fps), dir = fs.mkdtempSync(path.join(os.tmpdir(), "vhs-pi-hoja-"));
  const cs = op.cortes === "no" ? [] : (op.cortes && !String(op.cortes).startsWith("auto") ? String(op.cortes).split(",").map(Number) : detectarCortes(entrada, 0.3));
  for (const [k, nom] of looks.entries()) {
    const idx = ts.map((t) => Math.min(total - 1, Math.round(t * fps))), lec = lectorDe(entrada, W, H, m.fpsTxt, total);
    const srv = await servidor(JS, lec.leer, (i, b) => idx.forEach((x, j) => x === i && fs.writeFileSync(path.join(dir, `${String(k * ts.length + j).padStart(4, "0")}.jpg`), b)));
    const c = await abrirChrome(`http://127.0.0.1:${srv.address().port}/`);
    try {
      const look = resolver(nom) ?? "#A13?tape=0&track=0";
      const inf = await c.evaluar(`vhs.iniciar(${JSON.stringify({ tramos: [{ a: 0, b: total, look, luz: luzDe(nom), mira: MIRA }], ancho: W, alto: H, w0: m.w, h0: m.h, fps, total, cortes: cs.map((x) => Math.round(x * fps)), margen: MARGEN, fugas: FUGAS && FUGAS.map((x) => Math.round(x * fps)) })})`);
      if (inf.avisos.length) console.log(nom, inf.avisos);
      for (const i of [...new Set(idx)]) await c.evaluar(`vhs.cuadro(${i},"image/jpeg",0.95)`);
      console.log(`fila ${k + 1}: ${nom}`);
    } finally { c.cerrar(); lec.cerrar(); srv.closeAllConnections?.(); srv.close(); }
  }
  spawnSync(FF, ["-v", "error", "-y", "-framerate", "1", "-i", path.join(dir, "%04d.jpg"), "-vf", `tile=${ts.length}x${looks.length}:padding=6`, "-frames:v", "1", "-q:v", "2", salida], { stdio: "inherit" });
  fs.rmSync(dir, { recursive: true, force: true }); console.log("listo", salida); process.exit(0);
}
if (op.catalogo) {
  // node vhs_pi.mjs video.mp4 carpeta --catalogo lista.json --desde 5 --hasta 7   -> un mp4 y un jpg por entrada
  const lista = JSON.parse(fs.readFileSync(op.catalogo, "utf8")), d0 = Number(op.desde) || 0, total = Math.round(((Number(op.hasta) || m.dur) - d0) * fps);
  const W = par(Number(op.ancho) || 360), H = par((W * m.h) / m.w); fs.mkdirSync(salida, { recursive: true });
  const cs = (op.cortes && op.cortes !== "no" ? String(op.cortes).split(",").map(Number) : []).map((x) => Math.round((x - d0) * fps));
  // los cuadros del pedazo, en memoria: se usan para todas las entradas
  const lec = lectorDe(entrada, W * 2, H * 2, m.fpsTxt, total, d0), cuadros = []; for (let i = 0; i < total; i++) cuadros.push(await lec.leer(i)); lec.cerrar();
  let sig = 0;
  await Promise.all(Array.from({ length: Number(op.hilos) || 2 }, async () => {
    let fr = []; const srv = await servidor(JS, async (i) => cuadros[Math.min(i, total - 1)], (i, b) => { fr[i] = b; });
    const url = `http://127.0.0.1:${srv.address().port}/`; let c = await abrirChrome(url), usos = 0;
    while (sig < lista.length) {
      const e = lista[sig++], f = path.join(salida, `${e.id}.mp4`), t0 = Date.now(); if (fs.existsSync(f)) continue;
      if (++usos % 12 === 0) { c.cerrar(); c = await abrirChrome(url); }
      fr = [];
      try {
        const inf = await c.evaluar(`vhs.iniciar(${JSON.stringify({ tramos: [{ a: 0, b: total, look: e.look, luz: e.luz ?? 1.15, mira: e.mira ?? [0.5, 0.5] }], ancho: W, alto: H, w0: m.w, h0: m.h, fps, total, cortes: cs, margen: MARGEN, fugas: null })})`);
        for (let i = 0; i < total; i++) await c.evaluar(`vhs.cuadro(${i},"image/jpeg",0.94)`);
        const r = spawnSync(FF, ["-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", m.fpsTxt, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", String(op.crf || 27), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-map_metadata", "-1", "-movflags", "+faststart", f], { input: Buffer.concat(fr), stdio: ["pipe", "ignore", "ignore"], maxBuffer: 1 << 28 });
        if (r.status) throw new Error("ffmpeg");
        fs.writeFileSync(path.join(salida, `${e.id}.jpg`), fr[Math.min(total - 1, Number(op.poster) || 12)]);
        console.log(`${e.id} ${((Date.now() - t0) / 1000).toFixed(0)} s ${inf.avisos.join(" | ")}`);
      } catch (x) { console.log(`FALLA ${e.id} ${e.look}: ${String(x.message).slice(0, 300)}`); c.cerrar(); c = await abrirChrome(url); }
    }
    c.cerrar(); srv.closeAllConnections?.(); srv.close();
  }));
  process.exit(0);
}
const plan = op.plan ? JSON.parse(fs.readFileSync(op.plan, "utf8")) : { tramos: [{ look: op.look }] };
const ini = Number(op.desde) || 0, finT = Math.min(m.dur, Number(op.hasta) || m.dur);
const W = par(Number(op.ancho) || (op.previa ? 360 * (m.w > m.h ? m.w / m.h : 1) : m.w)), H = par((W * m.h) / m.w);
const crf = op.crf || (op.previa ? 23 : 17);
let cortes = op.cortes ?? plan.cortes ?? "auto";
if (cortes === "no") cortes = [];
if (typeof cortes === "string" && cortes.startsWith("auto")) { cortes = detectarCortes(entrada, Number(cortes.split(":")[1]) || 0.3); console.log(`Cortes detectados: ${cortes.map((c) => c.toFixed(2)).join(", ") || "ninguno"}`); }
else if (typeof cortes === "string") cortes = cortes.split(",").map(Number);
// los tramos en cuadros; lo que nadie cubre queda limpio
const N0 = Math.round(ini * fps), N1 = Math.round(finT * fps);
const marcas = plan.tramos.map((t) => ({ a: Math.max(N0, Math.round((t.de ?? 0) * fps)), b: Math.min(N1, Math.round((t.a ?? m.dur) * fps)), look: resolver(t.look), luz: Number(t.luz ?? luzDe(t.look)), mira: t.mira ?? MIRA })).filter((t) => t.b > t.a).sort((x, y) => x.a - y.a);
const tramos = []; let p0 = N0;
for (const t of marcas) { if (t.a < p0) morir("Dos tramos del plan se enciman."); if (t.a > p0) tramos.push({ a: p0, b: t.a, look: null }); tramos.push(t); p0 = t.b; }
if (p0 < N1) tramos.push({ a: p0, b: N1, look: null });
// los tramos con look que se tocan van en un solo bloque: así el corte entre dos looks también lleva transición
const bloques = [];
for (const t of tramos) { const u = bloques.at(-1); if (t.look && u?.tramos) { u.tramos.push(t); u.b = t.b; } else bloques.push(t.look ? { a: t.a, b: t.b, tramos: [t] } : { a: t.a, b: t.b }); }
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "vhs-pi-tramos-")), partes = [];
console.log(`${path.basename(entrada)}: ${m.w}x${m.h} a ${fps.toFixed(3)} fps -> ${W}x${H}, ${tramos.length} tramo(s)`);
for (const [k, t] of bloques.entries()) {
  const f = path.join(tmp, `t${k}.mp4`), total = t.b - t.a; partes.push(f);
  if (!t.tramos) {
    const r = spawnSync(FF, ["-v", "error", "-y", "-ss", String(t.a / fps), "-i", entrada, "-an", "-vf", `fps=${m.fpsTxt},scale=${W}:${H}:flags=lanczos,format=yuv420p`, "-frames:v", String(total), "-c:v", "libx264", "-preset", "medium", "-crf", String(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-map_metadata", "-1", f], { stdio: "inherit" });
    if (r.status) morir("ffmpeg falló en un tramo limpio");
  } else await renderTramo({ entrada, tramos: t.tramos.map((x) => ({ ...x, a: x.a - t.a, b: x.b - t.a })), W, H, m, fps, desde: t.a / fps, total, cortes: cortes.map((c) => Math.round(c * fps) - t.a).filter((c) => c > 0 && c < total), destino: f, crf, etiqueta: `${(t.a / fps).toFixed(2)}-${(t.b / fps).toFixed(2)} s` });
}
const lista = path.join(tmp, "l.txt"); fs.writeFileSync(lista, partes.map((x) => `file '${x.replace(/\\/g, "/")}'`).join("\n"));
const r = spawnSync(FF, ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, ...(m.audio ? ["-ss", String(ini), "-t", String(finT - ini), "-i", entrada, "-map", "0:v", "-map", "1:a:0", "-c:a", ini || finT < m.dur ? "aac" : "copy", ...(ini || finT < m.dur ? ["-b:a", "256k"] : [])] : ["-map", "0:v"]), "-c:v", "copy", "-map_metadata", "-1", "-movflags", "+faststart", salida], { stdio: "inherit" });
fs.rmSync(tmp, { recursive: true, force: true });
if (r.status) morir("ffmpeg falló al unir");
console.log("listo", salida); process.exit(0);
