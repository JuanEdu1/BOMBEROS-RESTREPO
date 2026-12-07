// Resumen de metrics.json del arnés de auditoría.
import { readFileSync } from 'node:fs';
const m = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const VPS = ['320x568', '360x800', '390x844', '768x1024', '1024x768', '1280x800', '1440x900', '1920x1080'];
const pages = Object.keys(m).filter((k) => !k.startsWith('_'));

console.log('\n## Desborde horizontal (scrollW > W)');
for (const p of pages) for (const v of VPS) {
  const r = m[p][v]; if (!r) continue;
  if (r.scrollW > r.W || r.overflow.length) console.log(p, v, 'scrollW', r.scrollW, JSON.stringify(r.overflow));
}

console.log('\n## Topbar / primer pantallazo');
for (const v of VPS) {
  const r = m.index[v]; if (!r) continue;
  console.log(v, 'topbar', r.topbarH, `(${Math.round(r.topbarH / r.H * 100)}%)`, 'emerg', r.emergencyBarH, 'hero', JSON.stringify(r.firstSection), 'cta', JSON.stringify(r.firstCta), 'docH', r.docH, `(${(r.docH / r.H).toFixed(1)} pantallas)`, 'toggle', r.navToggleVisible);
}
console.log('\n## Alto de documento (pantallas) por página a 360 y 390');
for (const p of pages) {
  const a = m[p]['360x800'], b = m[p]['390x844'], c = m[p]['1440x900'];
  console.log(p.padEnd(22), a && `${a.docH}px ${(a.docH / a.H).toFixed(1)}`, '|', b && `${b.docH}px ${(b.docH / b.H).toFixed(1)}`, '|', c && `${c.docH}px ${(c.docH / c.H).toFixed(1)}`, '| topbar360', a && a.topbarH, '| h1', a && JSON.stringify(a.h1), '| cta360', a && JSON.stringify(a.firstCta));
}

console.log('\n## Objetivos táctiles <44 (no inline) por página, 360');
for (const p of pages) {
  const r = m[p]['360x800']; if (!r) continue;
  const groups = {};
  for (const t of r.smallTargets) { const k = `${t.el} ${t.w}x${t.h}`; (groups[k] = groups[k] || []).push(t.text); }
  console.log(`- ${p}: ${r.smallTargets.length} (+${r.inlineSmallTargets.length} inline)`);
  for (const [k, v] of Object.entries(groups)) console.log('    ', k, '×' + v.length, v.slice(0, 3).join(' | '));
}
console.log('\n## Objetivos táctiles <44 a 1440 (solo distintos de 360)');
for (const p of ['index']) {
  const r = m[p]['1440x900'];
  for (const t of r.smallTargets) if (t.el.includes('nav__link')) console.log('  ', p, t.el, t.w + 'x' + t.h, t.text);
}

console.log('\n## Texto < 16px a 360 (unión de páginas, por selector)');
const agg = {};
for (const p of pages) { const r = m[p]['360x800']; if (!r) continue; for (const t of r.smallText) { agg[t.k] = agg[t.k] || { chars: 0, pages: new Set() }; agg[t.k].chars += t.chars; agg[t.k].pages.add(p); } }
Object.entries(agg).sort((a, b) => b[1].chars - a[1].chars).slice(0, 45).forEach(([k, v]) => console.log('  ', k.padEnd(48), v.chars, [...v.pages].length + ' págs'));

console.log('\n## Inputs (360)');
for (const p of pages) { const r = m[p]['360x800']; if (!r || !r.inputs.length) continue; console.log(p, r.inputs.map((i) => `${i.el}[${i.type}] ${i.fs}px ${i.w}x${i.h}`).join(' ; ')); }

console.log('\n## Recursos (360)');
for (const p of pages) { const r = m[p]['360x800']; if (r) console.log(p.padEnd(22), JSON.stringify(r.resources)); }
console.log('\n## Extras');
for (const k of Object.keys(m).filter((k) => k.startsWith('_'))) console.log(k, JSON.stringify(m[k]));
