// Arnés de auditoría responsive por CDP (Node 24, WebSocket global).
// Uso: node audit.mjs <outDir> [base] [port]
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const OUT = process.argv[2];
const BASE = process.argv[3] || 'http://127.0.0.1:8765/';
const PORT = process.argv[4] || '9333';
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
mkdirSync(OUT, { recursive: true });

const PAGES = ['index', 'quienes-somos', 'servicios', 'certificado-y-ventas', 'prevencion', 'comunidad',
  'voluntariado', 'donaciones', 'contacto', 'politica-de-datos', '404'];

const SHOTS = [
  { name: '360x800', w: 360, h: 800, mobile: true },
  { name: '390x844', w: 390, h: 844, mobile: true },
  { name: '768x1024', w: 768, h: 1024, mobile: true },
  { name: '1440x900', w: 1440, h: 900, mobile: false },
];
const MEASURE_ONLY = [
  { name: '320x568', w: 320, h: 568, mobile: true },
  { name: '1024x768', w: 1024, h: 768, mobile: false },
  { name: '1280x800', w: 1280, h: 800, mobile: false },
  { name: '1920x1080', w: 1920, h: 1080, mobile: false },
];

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function connect() {
  const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  const page = list.find((t) => t.type === 'page');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0;
  const pending = new Map();
  const listeners = new Map();
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) {
      const { res, rej } = pending.get(m.id);
      pending.delete(m.id);
      m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result);
    } else if (m.method && listeners.has(m.method)) {
      for (const fn of listeners.get(m.method)) fn(m.params);
    }
  };
  const send = (method, params = {}) => new Promise((res, rej) => {
    const i = ++id; pending.set(i, { res, rej });
    ws.send(JSON.stringify({ id: i, method, params }));
  });
  const once = (method, timeout = 30000) => new Promise((res) => {
    const arr = listeners.get(method) || []; listeners.set(method, arr);
    const fn = (p) => { arr.splice(arr.indexOf(fn), 1); clearTimeout(t); res(p); };
    const t = setTimeout(() => { arr.splice(arr.indexOf(fn), 1); res(null); }, timeout);
    arr.push(fn);
  });
  return { send, once, ws };
}

async function evaluate(cdp, expr) {
  const r = await cdp.send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + JSON.stringify(r.exceptionDetails.exception?.description));
  return r.result.value;
}

const PREP = `(async () => {
  document.documentElement.style.scrollBehavior = 'auto';
  const step = Math.max(200, Math.floor(innerHeight * 0.8));
  const H = document.documentElement.scrollHeight;
  for (let y = 0; y < H; y += step) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 70)); }
  window.scrollTo(0, document.documentElement.scrollHeight);
  await new Promise(r => setTimeout(r, 150));
  window.scrollTo(0, 0);
  document.querySelectorAll('.reveal').forEach(el => el.classList.add('is-visible'));
  const imgs = [...document.images].filter(i => !i.complete);
  await Promise.race([Promise.all(imgs.map(i => new Promise(r => { i.onload = i.onerror = r; }))), new Promise(r => setTimeout(r, 6000))]);
  if (document.fonts) await Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 3000))]);
  await new Promise(r => setTimeout(r, 650));
  return true;
})()`;

const MEASURE = `(() => {
  const W = innerWidth, H = innerHeight;
  const menu = document.getElementById('navMenu');
  const scrim = document.getElementById('navScrim');
  const vis = (el) => el.checkVisibility ? el.checkVisibility({ checkVisibilityCSS: true }) : !!el.offsetParent;
  const sel = (el) => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    const cls = [...el.classList].slice(0, 2);
    if (cls.length) s += '.' + cls.join('.');
    return s;
  };
  const txt = (el) => (el.getAttribute('aria-label') || el.textContent || el.value || '').replace(/\\s+/g, ' ').trim().slice(0, 40);
  const skip = (el) => (menu && menu.contains(el) && getComputedStyle(menu).position === 'fixed') || el === scrim || !!el.closest('dialog');
  const out = { W, H, scrollW: document.documentElement.scrollWidth, docH: document.documentElement.scrollHeight };

  // Desborde horizontal: el elemento sale del viewport pero su padre no (causa raíz)
  const overflow = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (skip(el) || !vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > W + 1 || r.left < -1) {
      const p = el.parentElement; const pr = p.getBoundingClientRect();
      if (pr.right > W + 1 || pr.left < -1) continue;
      // ¿lo recorta un ancestro distinto de body/html?
      let a = el.parentElement, clipped = false;
      while (a && a !== document.body && a !== document.documentElement) {
        const cs = getComputedStyle(a);
        if (cs.overflowX !== 'visible') { clipped = true; break; }
        a = a.parentElement;
      }
      overflow.push({ el: sel(el), text: txt(el), left: Math.round(r.left), right: Math.round(r.right), clippedByAncestor: clipped });
    }
  }
  out.overflow = overflow;

  // Objetivos táctiles < 44x44
  const small = [], inline = [];
  for (const el of document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button]')) {
    if (skip(el) || !vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    if (r.width < 44 || r.height < 44) {
      const cs = getComputedStyle(el);
      const parentText = (el.parentElement.textContent || '').replace(/\\s+/g, ' ').trim();
      const isInline = cs.display === 'inline' && parentText.length > (el.textContent || '').trim().length + 3;
      (isInline ? inline : small).push({ el: sel(el), text: txt(el), w: Math.round(r.width), h: Math.round(r.height) });
    }
  }
  out.smallTargets = small; out.inlineSmallTargets = inline;

  // Texto < 16px (agrupado por selector y tamaño)
  const fonts = {};
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) {
    const t = tw.currentNode;
    if (!t.textContent.trim()) continue;
    const el = t.parentElement;
    if (!el || el.closest('script,style,noscript,svg') || skip(el) || !vis(el)) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 16) { const k = sel(el) + ' @' + fs.toFixed(1) + 'px'; fonts[k] = (fonts[k] || 0) + t.textContent.trim().length; }
  }
  out.smallText = Object.entries(fonts).sort((a, b) => b[1] - a[1]).map(([k, chars]) => ({ k, chars }));

  // Inputs
  out.inputs = [...document.querySelectorAll('input:not([type=hidden]), select, textarea')].filter(vis).map(el => {
    const r = el.getBoundingClientRect();
    return { el: sel(el), type: el.type, fs: parseFloat(getComputedStyle(el).fontSize), w: Math.round(r.width), h: Math.round(r.height) };
  });

  // Primer pantallazo
  const topbar = document.getElementById('topbar');
  out.topbarH = topbar ? Math.round(topbar.getBoundingClientRect().height) : 0;
  const emb = document.querySelector('.emergency-bar');
  out.emergencyBarH = emb ? Math.round(emb.getBoundingClientRect().height) : 0;
  const firstSec = document.querySelector('main > section, main > *');
  if (firstSec) { const r = firstSec.getBoundingClientRect(); out.firstSection = { el: sel(firstSec), top: Math.round(r.top), h: Math.round(r.height) }; }
  const h1 = document.querySelector('h1');
  if (h1) { const r = h1.getBoundingClientRect(); out.h1 = { fs: parseFloat(getComputedStyle(h1).fontSize), lines: Math.round(r.height / parseFloat(getComputedStyle(h1).lineHeight || 1)), bottom: Math.round(r.bottom) }; }
  const firstBtn = document.querySelector('main .btn');
  if (firstBtn) { const r = firstBtn.getBoundingClientRect(); out.firstCta = { text: txt(firstBtn), top: Math.round(r.top), bottom: Math.round(r.bottom), aboveFold: r.bottom <= H }; }
  const body = getComputedStyle(document.body);
  out.bodyFs = parseFloat(body.fontSize);
  out.navToggleVisible = !!document.getElementById('navToggle') && vis(document.getElementById('navToggle')) && getComputedStyle(document.getElementById('navToggle')).display !== 'none';
  // Peso de recursos (solo lo que el navegador reporta)
  const res = performance.getEntriesByType('resource');
  out.resources = { count: res.length, transferKB: Math.round(res.reduce((s, r) => s + (r.transferSize || 0), 0) / 1024), encodedKB: Math.round(res.reduce((s, r) => s + (r.encodedBodySize || 0), 0) / 1024) };
  return out;
})()`;

async function load(cdp, url) {
  const loaded = cdp.once('Page.loadEventFired', 45000);
  await cdp.send('Page.navigate', { url });
  await loaded;
}

async function setVp(cdp, vp) {
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: vp.w, height: vp.h, deviceScaleFactor: 1, mobile: vp.mobile, screenWidth: vp.w, screenHeight: vp.h });
  await cdp.send('Emulation.setTouchEmulationEnabled', vp.mobile ? { enabled: true, maxTouchPoints: 5 } : { enabled: false });
}

async function shot(cdp, file, full, vp) {
  let params = { format: file.endsWith('.png') ? 'png' : 'jpeg' };
  if (params.format === 'jpeg') params.quality = 72;
  if (full) {
    const m = await cdp.send('Page.getLayoutMetrics');
    const h = Math.min(Math.ceil(m.cssContentSize.height), 15000);
    params = { ...params, captureBeyondViewport: true, clip: { x: 0, y: 0, width: vp.w, height: h, scale: 1 } };
  }
  const r = await cdp.send('Page.captureScreenshot', params);
  writeFileSync(join(OUT, file), Buffer.from(r.data, 'base64'));
}

(async () => {
  const cdp = await connect();
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  const results = {};
  const pages = ONLY || PAGES;
  for (const vp of [...SHOTS, ...MEASURE_ONLY]) {
    await setVp(cdp, vp);
    for (const p of pages) {
      const url = BASE + p + '.html';
      try {
        await load(cdp, url);
        await evaluate(cdp, PREP);
        const m = await evaluate(cdp, MEASURE);
        results[p] = results[p] || {};
        results[p][vp.name] = m;
        const isShot = SHOTS.includes(vp);
        await shot(cdp, `${p}__${vp.name}__fold.png`, false, vp);
        if (isShot) await shot(cdp, `${p}__${vp.name}__full.jpg`, true, vp);
        // captureBeyondViewport puede dejar el viewport cambiado: se reestablece
        await setVp(cdp, vp);
        console.log('ok', vp.name, p, 'overflow:', m.overflow.length, 'small:', m.smallTargets.length, 'scrollW:', m.scrollW);
      } catch (e) {
        console.log('ERR', vp.name, p, e.message);
      }
    }
  }
  writeFileSync(join(OUT, 'metrics.json'), JSON.stringify(results, null, 1));

  // Interacciones en 390x844: menú abierto y ventana de detalle
  const vp = SHOTS[1];
  await setVp(cdp, vp);
  try {
    await load(cdp, BASE + 'index.html'); await evaluate(cdp, PREP);
    await evaluate(cdp, `document.getElementById('navToggle').click(); new Promise(r => setTimeout(r, 500))`);
    await shot(cdp, 'index__390x844__menu-abierto.png', false, vp);
    const menuInfo = await evaluate(cdp, `(() => { const m = document.getElementById('navMenu'); const r = m.getBoundingClientRect();
      const top = document.elementFromPoint(r.left + 40, 200); return { menuLeft: Math.round(r.left), menuW: Math.round(r.width), scrollH: m.scrollHeight, clientH: m.clientHeight, hitInsideMenu: m.contains(top) }; })()`);
    console.log('menu', JSON.stringify(menuInfo));
    results._menu = menuInfo;
  } catch (e) { console.log('ERR menu', e.message); }
  for (const [p, idx, label] of [['index', 1, 'modal'], ['certificado-y-ventas', 0, 'modal'], ['servicios', 2, 'modal']]) {
    for (const v of [SHOTS[0], SHOTS[3]]) {
      try {
        await setVp(cdp, v);
        await load(cdp, BASE + p + '.html'); await evaluate(cdp, PREP);
        await evaluate(cdp, `document.querySelectorAll('.tile')[${idx}].click(); new Promise(r => setTimeout(r, 600))`);
        await shot(cdp, `${p}__${v.name}__${label}.png`, false, v);
        const mi = await evaluate(cdp, `(() => { const d = document.querySelector('dialog.modal'); const r = d.getBoundingClientRect(); const b = d.querySelector('.modal__body'); const c = d.querySelector('.modal__close').getBoundingClientRect();
          return { top: Math.round(r.top), h: Math.round(r.height), w: Math.round(r.width), bodyScroll: b.scrollHeight > b.clientHeight, closeBtn: Math.round(c.width) + 'x' + Math.round(c.height) }; })()`);
        console.log('modal', p, v.name, JSON.stringify(mi));
        results['_modal_' + p + '_' + v.name] = mi;
      } catch (e) { console.log('ERR modal', p, e.message); }
    }
  }
  writeFileSync(join(OUT, 'metrics.json'), JSON.stringify(results, null, 1));
  cdp.ws.close();
  process.exit(0);
})();
