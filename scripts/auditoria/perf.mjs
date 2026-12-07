// Línea base aproximada de rendimiento móvil por CDP (no es Lighthouse).
// Red "4G lenta" emulada (RTT 150 ms, 1,6 Mbps bajada, 750 kbps subida) + CPU x4, viewport 360x800.
const PORT = process.env.CDP_PORT || '9333';
const BASE = process.env.BASE_URL || 'http://127.0.0.1:8765/';
const PAGES = (process.argv[2] || 'index,certificado-y-ventas,contacto,servicios').split(',');
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const page = list.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = new Map(); const lis = [];
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } else lis.forEach((f) => f(m)); };
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable'); await send('Network.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 360, height: 800, deviceScaleFactor: 2, mobile: true });
await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
await send('Network.setCacheDisabled', { cacheDisabled: true });
await send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6 * 1024 * 1024 / 8, uploadThroughput: 750 * 1024 / 8 });
await send('Emulation.setCPUThrottlingRate', { rate: 4 });
// Observadores instalados antes de que cargue el documento
await send('Page.addScriptToEvaluateOnNewDocument', { source: `
  window.__lcp = 0; window.__cls = 0; window.__lcpEl = '';
  new PerformanceObserver(l => { for (const e of l.getEntries()) { window.__lcp = e.startTime; window.__lcpEl = (e.element && (e.element.tagName + '.' + e.element.className)) || e.url; } }).observe({ type: 'largest-contentful-paint', buffered: true });
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) { window.__cls += e.value; (window.__shifts = window.__shifts || []).push({ v: +e.value.toFixed(3), t: Math.round(e.startTime), src: (e.sources||[]).map(s => s.node ? (s.node.nodeName + "." + (s.node.className||"")) + " " + JSON.stringify([s.previousRect.y, s.currentRect.y, s.previousRect.height, s.currentRect.height]) : "?") }); } }).observe({ type: 'layout-shift', buffered: true });
` });
for (const p of PAGES) {
  const loaded = new Promise((r) => lis.push((m) => m.method === 'Page.loadEventFired' && r()));
  const t0 = Date.now();
  await send('Page.navigate', { url: BASE + p + '.html' });
  await loaded;
  const loadMs = Date.now() - t0;
  await new Promise((r) => setTimeout(r, 2500));
  const r = await send('Runtime.evaluate', { returnByValue: true, expression: `(() => {
    const fcp = performance.getEntriesByName('first-contentful-paint')[0];
    const res = performance.getEntriesByType('resource');
    const hero = res.filter(x => x.name.includes("foto-grupal")).map(x => ({ u: x.name.split("upload/")[1].slice(0,40), start: Math.round(x.startTime), end: Math.round(x.responseEnd), kb: Math.round((x.encodedBodySize||x.transferSize||0)/1024) })); const fonts = res.filter(x => x.name.includes("fonts")).map(x => Math.round(x.responseEnd)); return { hero, fonts, fcp: fcp ? Math.round(fcp.startTime) : null, lcp: Math.round(window.__lcp), lcpEl: window.__lcpEl, cls: +window.__cls.toFixed(3), shifts: window.__shifts, requests: res.length,
      encodedKB: Math.round(res.reduce((s, x) => s + (x.encodedBodySize || 0), 0) / 1024) };
  })()` });
  console.log(p, 'loadEvent', loadMs + 'ms', JSON.stringify(r.result.result.value));
}
await send('Emulation.setCPUThrottlingRate', { rate: 1 });
await send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 });
ws.close();
