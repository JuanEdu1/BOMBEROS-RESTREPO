// Vuelca, página por página, lo que debe quedar igual al pasar la web de estática a Django (spec 003,
// CE-01 y CE-03): texto visible, ids, enlaces, imágenes, metadatos y JSON-LD.
//
// Uso:
//   node scripts/auditoria/texto_visible.mjs <base_url> <carpeta_salida> [paginas,separadas,por,coma]
//   git diff --no-index --stat <salida_estatica> <salida_django>
//
// Por CDP (Node 24, WebSocket global), contra un Chrome headless con --remote-debugging-port (CDP_PORT,
// por defecto 9333). El JavaScript de la página va APAGADO: así el texto no depende del año en curso,
// de los contadores animados ni del momento del scroll, y lo que se compara es lo que manda el servidor.
// `.tile__detail` y los demás bloques ocultos no salen en el texto visible, pero sí en «textos».
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [BASE_ARG, SALIDA] = process.argv.slice(2);
if (!BASE_ARG || !SALIDA) {
  console.error('Uso: node texto_visible.mjs <base_url> <carpeta_salida> [paginas]');
  process.exit(2);
}
const BASE = BASE_ARG.endsWith('/') ? BASE_ARG : BASE_ARG + '/';
const PORT = process.env.CDP_PORT || '9333';
const PAGINAS = (process.argv[4] ||
  'index,quienes-somos,servicios,certificado-y-ventas,prevencion,comunidad,voluntariado,donaciones,contacto,politica-de-datos,404'
).split(',');

const lista = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const pestana = lista.find((t) => t.type === 'page');
const ws = new WebSocket(pestana.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let n = 0;
const pendientes = new Map();
const oyentes = [];
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pendientes.has(m.id)) { pendientes.get(m.id)(m); pendientes.delete(m.id); }
  else oyentes.forEach((f) => f(m));
};
const enviar = (method, params = {}) => new Promise((r) => {
  const i = ++n; pendientes.set(i, r); ws.send(JSON.stringify({ id: i, method, params }));
});

await enviar('Page.enable');
await enviar('Network.enable');
await enviar('Network.setCacheDisabled', { cacheDisabled: true });
await enviar('Emulation.setScriptExecutionDisabled', { value: true });
await enviar('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });

// Se evalúa con Runtime.evaluate, que corre aunque la página tenga el JavaScript apagado.
const EXTRAER = `(() => {
  const limpio = (t) => (t || '').replace(/\\s+/g, ' ').trim();
  const visible = document.body.innerText.split('\\n').map(limpio).filter(Boolean);
  const textos = [];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const p = w.currentNode.parentElement;
    if (p && (p.closest('script') || p.closest('style'))) continue;
    const t = limpio(w.currentNode.nodeValue);
    if (t) textos.push(t);
  }
  const ids = [...document.querySelectorAll('[id]')].map((e) => e.tagName.toLowerCase() + '#' + e.id);
  const enlaces = [...document.querySelectorAll('a[href]')].map((a) => {
    const extra = ['target', 'rel', 'aria-label', 'aria-current'].filter((k) => a.hasAttribute(k))
      .map((k) => k + '=' + limpio(a.getAttribute(k))).join(' ');
    // Los enlaces del mismo sitio se anotan como ruta absoluta: «servicios.html» y «/servicios.html» son el mismo.
    const u = new URL(a.href);
    const destino = u.origin === location.origin ? u.pathname + u.search + u.hash : a.getAttribute('href');
    return destino + (extra ? '  [' + extra + ']' : '');
  });
  const imagenes = [...document.querySelectorAll('img, source, video, iframe')].map((e) => {
    const k = ['src', 'srcset', 'sizes', 'alt', 'width', 'height', 'loading', 'fetchpriority', 'poster', 'media', 'type', 'title'];
    return e.tagName.toLowerCase() + ' ' + k.filter((x) => e.hasAttribute(x)).map((x) => x + '=' + limpio(e.getAttribute(x))).join(' | ');
  });
  const meta = [];
  meta.push('html lang=' + document.documentElement.lang);
  meta.push('title=' + document.title);
  for (const m of document.querySelectorAll('meta[name], meta[property]')) {
    meta.push((m.getAttribute('name') || m.getAttribute('property')) + '=' + limpio(m.getAttribute('content')));
  }
  for (const l of document.querySelectorAll('link[rel]')) {
    const rel = l.getAttribute('rel');
    if (rel === 'stylesheet' && /assets\\/css|static\\//.test(l.getAttribute('href') || '')) { meta.push('link stylesheet (propio)'); continue; }
    meta.push('link ' + rel + ' ' + (l.getAttribute('href') || '') + (l.getAttribute('as') ? ' as=' + l.getAttribute('as') : '') +
      (l.hasAttribute('imagesrcset') ? ' imagesrcset=' + limpio(l.getAttribute('imagesrcset')) : '') +
      (l.hasAttribute('imagesizes') ? ' imagesizes=' + limpio(l.getAttribute('imagesizes')) : ''));
  }
  const ordenar = (v) => Array.isArray(v) ? v.map(ordenar) : (v && typeof v === 'object')
    ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, ordenar(v[k])])) : v;
  const jsonld = [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => {
    try { return JSON.stringify(ordenar(JSON.parse(s.textContent)), null, 1); } catch (e) { return 'JSON INVÁLIDO: ' + e.message; }
  });
  const formularios = [...document.querySelectorAll('form')].map((f) =>
    'form ' + [...f.attributes].map((a) => a.name + '=' + a.value).join(' | ') + '\\n  campos: ' +
    [...f.elements].map((e) => (e.name || e.id || e.type) + ':' + e.type + (e.required ? '*' : '')).join(', '));
  return { visible, textos, ids, enlaces, imagenes, meta, jsonld, formularios };
})()`;

mkdirSync(SALIDA, { recursive: true });
for (const p of PAGINAS) {
  const cargada = new Promise((r) => oyentes.push((m) => m.method === 'Page.loadEventFired' && r()));
  let estado = null;
  const respuesta = (m) => {
    if (m.method === 'Network.responseReceived' && m.params.type === 'Document') estado = m.params.response.status;
  };
  oyentes.push(respuesta);
  await enviar('Page.navigate', { url: BASE + p + '.html' });
  await cargada;
  oyentes.length = 0;
  await new Promise((r) => setTimeout(r, 300));
  const r = await enviar('Runtime.evaluate', { returnByValue: true, expression: EXTRAER });
  const v = r.result.result.value;
  const bloques = [
    ['ESTADO HTTP', [String(estado)]],
    ['META', v.meta],
    ['TEXTO VISIBLE', v.visible],
    ['TEXTOS (todos los nodos, también ocultos)', v.textos],
    ['IDS', v.ids],
    ['ENLACES', v.enlaces],
    ['IMÁGENES Y MEDIOS', v.imagenes],
    ['FORMULARIOS', v.formularios],
    ['JSON-LD', v.jsonld],
  ];
  writeFileSync(join(SALIDA, p + '.txt'), bloques.map(([t, l]) => '=== ' + t + '\n' + l.join('\n')).join('\n\n') + '\n');
  console.log(p, estado, v.visible.length + ' líneas visibles', v.ids.length + ' ids', v.enlaces.length + ' enlaces');
}
await enviar('Emulation.setScriptExecutionDisabled', { value: false });
ws.close();
