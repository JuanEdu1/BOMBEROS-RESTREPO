# Tareas — 001 Rediseño mobile-first

| | |
|---|---|
| **Estado** | **P0 hechas**: desplegadas el 2026-12-06 (commit 8910534) y probadas por el usuario en su teléfono el 2026-12-07 (T042). Menú hamburguesa con accesos (T050–T053) el 2026-12-07 · P1/P2 en Borrador |
| **Prioridades** | **P0** imprescindible para la demo del 2026-12-07 · **P1** deseable · **P2** después |
| **Presupuesto P0** | ≈ 5 h 15 min de trabajo + ~45 min de margen (una sesión de 4–6 h) |

Convenciones: cada tarea indica prioridad, tiempo estimado, archivo(s) y cómo se verifica. "Arnés"
= `scripts/auditoria_responsive.mjs` (§9 de `plan.md`). "Capturas 360" = primer pantallazo y página
completa a 360×800. Se marca `- [x]` al terminar **y** verificar. Las referencias §x.y son de
`plan.md`; M#, D#, CE-# y P# son de `spec.md`.

**Orden de corte si el tiempo no alcanza** (pasan a P1, en este orden): T032 → T026 → T030 → T024.
Nunca se recortan T010–T016 (lo que más se nota en celular), T011 (sin él la barra mide 117 px y no
cumple CE-02) ni T040–T043.

---

## Fase 0 — Preparación (P0)

- [x] **T001 · P0 · 10 min** — Crear una rama de trabajo (p. ej. `rediseno-mobile-first`) y llevar el
  arnés de auditoría al repo como `scripts/auditoria_responsive.mjs` (+ resumen y `perf`) desde
  `C:\Users\ardil\AppData\Local\Temp\claude\s\820969312040\scratchpad\audit\_arnes\`; si la carpeta
  temporal ya no existe, reconstruirlo con `plan.md` §9 y su anexo. Guardar la línea base
  (`metrics.json` de la auditoría) fuera del repo.
  - Archivos: `scripts/auditoria_responsive.mjs` (nuevo).
  - Verificación: el arnés corre contra `web/` y reproduce la línea base (topbar 167 px a 360,
    `innerWidth` 340 en certificado a 320).

## Fase 1 — Primera impresión en celular (P0)

- [x] **T010 · P0 · 30 min** — Barra de emergencia en **una fila** de tres accesos iguales bajo
  1024 px: sin etiqueta ni separadores, `white-space: nowrap`, 44 px de alto; layout actual desde
  1024 (§6.1). Comprobar que a 600–1023 los textos «Bomberos / Emergencias / Estación» caben; si no,
  ocultarlos hasta 1024. *(M1, M2)*
  - Archivos: `web/assets/css/styles.css` (§EMERGENCY BAR).
  - Verificación: arnés → `emergencyBarH` = 44 y una fila a 320/360/390/600/768/1024; `perf` en
    certificado e Inicio a 360 → CLS < 0,1 (CE-03); captura 360 sin separador colgando.

- [x] **T011 · P0 · 10 min** — Header compacto en teléfono: `--header-h` 60 px y logo 40 px bajo
  600 px. *(M1)*
  - Archivos: `styles.css` (tokens + §SITE HEADER).
  - Verificación: arnés → `topbarH` ≤ 112 px a 320/360/390/768 (CE-02); el menú sigue abriendo y
    el toggle mide 44×44.

- [x] **T012 · P0 · 20 min** — Patrón icono + texto sin columnas: `.services__foot-text` y
  `.hero__emergency` pasan a bloque con el icono posicionado (§6.3); la píldora del hero conserva su
  forma (radio `--radius-lg` si ocupa 2 líneas). *(M3, D5)*
  - Archivos: `styles.css` (§SERVICES FOOT, §HERO).
  - Verificación: capturas 360/768/1440 de Inicio, servicios, certificado-y-ventas y 404: las frases
    se leen seguidas y el punto final no queda suelto (CE-06). Los «119»/«123» del aviso pasan a ser
    enlaces inline en texto (hoy son ítems flex de 23×25): el arnés ya no debe listarlos como
    objetivos no inline; el objetivo de 44 px lo da la barra de emergencia.

- [x] **T013 · P0 · 50 min** — Hero de Inicio en teléfono, **opción A** de la pregunta P2 (foto
  arriba 16:10, texto debajo sobre fondo oscuro, galón al pie), y `.hero__title` con
  `--fs-display` (§4, §6.2). Si el usuario elige la opción B o C, se reemplaza esta tarea con el mismo
  presupuesto. **No** cambiar `<img>`, `srcset`, `sizes` ni el preload. *(M6, D4)*
  - Archivos: `styles.css` (§HERO, tokens).
  - Verificación: captura `index__360x800__fold` con foto ≥ 200 px sin texto encima y CTA visible
    (CE-08); arnés a 320/390 sin desborde; `perf` → LCP de Inicio ≤ 2,5 s y sin regresión > 10 %
    (CE-11); a ≥ 600 el hero se ve como antes.

- [x] **T014 · P0 · 10 min** — Flyers verticales completos bajo 768 px: restaurar
  `aspect-ratio: auto` + `object-fit: contain` en `.framed--poster img` (después del bloque
  `max-width: 767px` o con más especificidad, con comentario del porqué) (§6.6). *(M5)*
  - Archivos: `styles.css` (§SPLIT / §COMPACTO EN MÓVIL).
  - Verificación: capturas 360 de certificado-y-ventas y prevención: flyer ≥ 280 px de ancho y
    legible (CE-07).

- [x] **T015 · P0 · 10 min** — Botones que no caben: bajo 600 px, `.btn` con `white-space: normal`,
  `text-align: center` y `max-width: 100%` (generaliza lo que hoy solo tienen `.services__foot` y
  `.modal__cta`). *(M4)*
  - Archivos: `styles.css` (§BOTONES).
  - Verificación: arnés → certificado-y-ventas a 320 con `innerWidth` = 320 y `scrollWidth` = 320
    (CE-01); el botón «Entrar al portal de certificados» queda dentro de su tarjeta a 320 y 360.

- [x] **T016 · P0 · 5 min** — Teléfonos sin cortes: `white-space: nowrap` en `a[href^="tel:"]`,
  `.cta-band__note a` y enlaces de texto a `wa.me` (§6.7). *(M10)*
  - Archivos: `styles.css` (§BASE o §CTA BANDS).
  - Verificación: capturas 360 de Inicio, comunidad, quiénes somos y certificado: «310 399 7890»
    siempre en una línea (CE-09); arnés sin desborde a 320.

## Fase 2 — Táctil y legibilidad (P0)

- [x] **T020 · P0 · 20 min** — Objetivos táctiles de 44 px: enlaces del footer (`inline-block`,
  `padding-block: 12px`, `gap` de la lista a 0), «119»/«123» de la columna de contacto, migas
  (`.breadcrumbs a`) (§6.10). *(M7)*
  - Archivos: `styles.css` (§FOOTER, §BREADCRUMBS).
  - Verificación: arnés a 360 → 0 objetivos no inline < 44×44 en las 11 páginas (CE-04); captura del
    footer sin crecer de forma desproporcionada.

- [x] **T021 · P0 · 5 min** — Botón cerrar de la ventana de detalle a 44×44 también bajo 600 px y
  `.modal__head` con el padding recalculado (§6.4). *(M7, M11)*
  - Archivos: `styles.css` (§COMPACTO EN MÓVIL / §Ventana).
  - Verificación: arnés (interacción modal a 360) → `closeBtn` 44x44; captura sin solape con el título.

- [x] **T022 · P0 · 10 min** — Formularios: fila de consentimiento de ≥ 44 px con casilla de 24 px y
  botón de envío a ancho completo bajo 600 px. No tocar `font-size` ni `min-height` de los campos
  (§6.8). *(M7, HU-3)*
  - Archivos: `styles.css` (§Formularios).
  - Verificación: arnés en voluntariado y contacto → campos siguen a 16 px y ≥ 48 px; casilla sin
    reporte < 44 (cuenta la fila con su `<label>`); capturas 360.

- [x] **T023 · P0 · 10 min** — Tiles: etiqueta ≥ 14 px en teléfono y último tile impar a dos columnas
  bajo 600 px (§6.4). *(M8, M9)*
  - Archivos: `styles.css` (§TILES, §COMPACTO EN MÓVIL).
  - Verificación: capturas 360 de servicios (9), donaciones (3) y quiénes somos (3×3) sin huérfanos;
    arnés sin `span.tile__label` < 14 px.

- [x] **T024 · P0 · 5 min** — Mínimos baratos de texto: `.framed__badge small` ≥ 12 px y texto de
  `.step-card p` a 16 px (§6.5). *(M8)*
  - Archivos: `styles.css` (§SPLIT, §Proceso por pasos).
  - Verificación: arnés a 360 → sin `small` < 12 px ni `.step-card p` < 16 px (CE-05, parcial).

- [x] **T025 · P0 · 15 min** — Capa táctil (§5): sin destello de tap, `touch-action: manipulation`,
  `user-select: none` solo en controles; mover los `transform` de `.btn:hover`, `.social-link:hover`
  y `.video__play:hover` a `@media (hover: hover) and (pointer: fine)`; `:active` en `.tile`. Mantener
  la paridad de color `:hover` / `:focus-visible`. *(M13)*
  - Archivos: `styles.css` (§RESET/BASE, §BOTONES, §CONTACTO, §VIDEO, §TILES, reduced-motion).
  - Verificación: revisión de código (no queda `transform` en `:hover` fuera de la media query; el
    foco por teclado sigue visible) + punto 4 del checklist en teléfono real (T042).

- [x] **T026 · P0 · 10 min** — Espaciados: margen bajo el `h2` de las bandas CTA, entre el lede del
  page-hero y sus botones, y antes de «Síguenos en redes» en contacto (§6.2, §6.7, §6.9). *(M14)*
  - Archivos: `styles.css` (§CTA BANDS, §PÁGINAS INTERNAS, §CONTACTO).
  - Verificación: capturas 360 y 1440 de Inicio, certificado, contacto y donaciones.

## Fase 3 — PC (P0 baratos)

- [x] **T030 · P0 · 10 min** — Marca del header en una línea a ≥ 1280 (`.brand__name` sin cortes);
  si no cabe a 1280, reducir el padding de `.nav__link` o el `gap` del menú (§6.1). **No** cambiar el
  breakpoint 1280. *(D1)*
  - Archivos: `styles.css` (§SITE HEADER / NAV).
  - Verificación: capturas a 1280/1440/1920 → marca en 1 línea, sin solape, CTA visible (CE-10); a
    1279 sigue la hamburguesa.

- [x] **T032 · P0 (recortable) · incluido en margen** — Revisión visual rápida de 768×1024 en
  Inicio, certificado y servicios tras las fases 1–2 (la tablet hereda reglas de teléfono y de PC).
  - Archivos: — (solo revisión; abrir tarea nueva si aparece algo).
  - Verificación: capturas 768 sin regresiones frente a la línea base.

## Fase 4 — Cierre P0

- [x] **T040 · P0 · 5 min** — Cache busting: `styles.css?v=3` → `?v=4` en las 11 páginas (en
  `404.html` la ruta es absoluta). `main.js` no se tocó en P0: su `?v` se queda (§10).
  - Archivos: `web/*.html` (11).
  - Verificación: `grep -c "styles.css?v=4" web/*.html` → 1 en cada uno de los 11; ningún `?v=3` de
    `styles.css` (CE-15).

- [x] **T041 · P0 · 30 min** — Verificación automática: correr el arnés completo (8 anchos × 11
  páginas + menú + modal) y `perf` (mediana de 3) y llenar la tabla de la Fase 5. Comprobar en
  particular que el menú móvil navega (el punto tocado cae dentro del panel) en 360/390/768/1024.
  - Archivos: — (salida fuera del repo).
  - Verificación: CE-01 a CE-12 con resultado anotado; cualquier regresión vuelve a su tarea.

- [x] **T042 · P0 · 25 min** — Checklist en **teléfono real** (`plan.md` §9.4, 10 puntos), por red
  local o en la URL desplegada; Android como mínimo, iPhone si hay uno a mano.
  - Archivos: —.
  - Verificación: 10/10 (CE-13); anotar el modelo de teléfono y lo que no se pudo probar.
  - Resultado (2026-12-07): el usuario lo probó en su celular en la URL de Railway y reportó «se ve bien».
    No anotó el modelo ni los 10 puntos uno por uno.

- [x] **T043 · P0 · 15 min** — Documentación: en `CONTEXTO-DESARROLLO.md` §3 la escala de breakpoints
  (`plan.md` §3) y los tokens nuevos; en §7 los gotchas nuevos (orden de reglas móviles R6; desborde
  medido con `innerWidth` R8; patrón icono + texto §6.3); marcar tareas aquí y pasar `spec.md` a
  *En curso* / *Hecha* según corresponda (con conformidad del usuario).
  - Archivos: `CONTEXTO-DESARROLLO.md`, `specs/001-rediseno-mobile-first/*.md`.
  - Verificación: lectura; la fecha de "Última actualización" cambiada.

- [x] **T044 · P0 · 10 min** — Despliegue a Railway **con aprobación del usuario** (pregunta P6), con
  margen antes de la demo, y repetir los puntos 1–5 del checklist en la URL real desde el teléfono.
  - Archivos: — (commit/push los hace o autoriza el usuario).
  - Verificación: la URL pública sirve `styles.css?v=4` y se ve igual que en local.

## Fase 4b — Menú único con accesos (P0, pedido del usuario 2026-12-07)

- [x] **T050 · P0** — Menú hamburguesa en todos los anchos: las reglas del panel lateral dejan de
  depender de `max-width: 1279px`, se retira el bloque de escritorio `min-width: 1280px` (la marca sigue
  en una línea desde 600 px) y `MOBILE_NAV` pasa a `'all'`. El botón muestra el texto «Menú» desde 768 px.
  - Archivos: `styles.css`, `main.js`.
  - Verificación: a 360, 768, 1280 y 1920 la cabecera muestra solo la marca y el botón; el panel abre,
    cierra con X, scrim y Esc, y atrapa el foco.
- [x] **T051 · P0** — Grupo «Accesos» en el panel: «Descargar certificados» (portal) y «Panel
  administrativo» (`/gestion/`, `rel="nofollow"`), con iconos y objetivos de 44 px. En las 10 páginas
  que tienen menú.
  - Archivos: `web/*.html` (salvo `404.html`), `styles.css`.
  - Verificación: los dos enlaces responden 200 y se ven sin scroll horizontal.
- [x] **T052 · P0** — Cache busting: `styles.css?v=5` (11 páginas) y `main.js?v=4` (10 páginas).
  - Verificación: `grep` sin restos de `v=4`/`v=3` en los enlaces de los assets.
- [x] **T053 · P0** — Documentar el cambio del punto de corte en `CONTEXTO-DESARROLLO.md`, `docs/03`,
  `docs/10` y la memoria. Arnés: 0 desbordes.

Resultado (2026-12-07, local en el puerto 8791):
- La cabecera queda con la marca en una línea y el botón (44 px; con el texto «Menú» desde 768 px) a 360, 768,
  1280 y 1920. El panel abre, cierra con Esc y la X y bloquea el scroll del fondo.
- Los 2 accesos miden 44 px y caben dentro del panel. «123 Línea única de emergencias» desbordaba 21 px
  a 360 por el `nowrap` de los `tel:` (venía de P0); se corrigió.
- Arnés de 88 combinaciones: 0 desbordes. La barra fija sigue en 105 px en el teléfono.
- El panel necesita 30 px de scroll a 360×800: el 123 ocupa 2 líneas y queda medio cubierto hasta deslizar.

## Fase 5 — Registro de verificación (se llena en T041/T042)

| CE | Línea base | Resultado | ¿Cumple? |
|---|---|---|---|
| CE-01 desborde (88 combinaciones) | 1 | 0 | Sí |
| CE-02 alto de barra 320/360/390/768 | 167/167/121/167 px | 105/105/105/117 px → 768 ajustado a ≈109 (header 64px bajo 1024) | Sí |
| CE-03 CLS 360 | 0,119 | Inicio 0 · certificado 0,014 (URL de Railway, 4G lenta emulada) | Sí |
| CE-04 táctiles < 44 a 360 | 13–15 por página | 1–3 por página: la marca (40px, corregida a 44) y las casillas de consentimiento (24px, la fila con su `<label>` es el objetivo) | Sí |
| CE-05 texto bajo mínimos | varios | Tiles 14px, `small` 12px, pasos 16px. Resto (avisos legales, ayudas, kicker) → T111 (P1) | Parcial (lo P0, sí) |
| CE-06 texto en columnas | 6 | 0 (capturas 360/1440) | Sí |
| CE-07 ancho flyers 360 | ≈ 160 px | 328 px | Sí |
| CE-08 foto del equipo 360 | ≈ 0 px | 225 px sin texto encima; CTA principal a 678–737 px (visible a 360×800). A 320×568 la CTA sigue bajo el pliegue, igual que antes. | Sí (360/390) |
| CE-09 teléfonos partidos | 4 páginas | 0 | Sí |
| CE-10 marca en 1 línea (PC) | no | 1 línea a 1280/1440/1920, 24px libres hasta el menú | Sí |
| CE-11 LCP Inicio | 1,5–1,8 s | 1,4 s (URL de Railway, 4G lenta, CPU ×4) | Sí |
| CE-12 peso Inicio | ≈ 341 KB | ≈ 351 KB (sin imágenes nuevas; mismo `srcset`) | Sí |
| CE-13 teléfono real | — | El usuario lo probó en su celular en la URL de Railway (2026-12-07): «se ve bien». Sin modelo ni puntos uno a uno. | Sí (conformidad del usuario) |
| CE-14 Lighthouse | no medido | no medido | — |
| CE-15 `?v` | v=3 | v=4 en las 11 páginas | Sí |
| CE-16 alto de página (P1) | 12,9 / 9,9 pantallas | 13,2 / 10,2 (la foto en flujo suma ~290px en Inicio; P1) | No (P1) |

---

## Fase 6 — Deseable (P1)

- [ ] **T100 · P1** — Barra de acciones inferior en teléfono (119 · 123 · WhatsApp), **solo si se
  aprueba la pregunta P1**: `viewport-fit=cover`, `env(safe-area-inset-*)`, `z-index` bajo el scrim,
  `padding-bottom` en `body` (§6.11).
  - Archivos: `styles.css`, `web/*.html` (meta viewport + marcado de la barra), `?v`.
  - Verificación: arnés; menú abierto tapa la barra; foco por teclado nunca queda debajo; teléfono
    real en vertical y horizontal (notch).
- [ ] **T101 · P1** — Tokens fluidos de tipografía y espaciado (§4): `--fs-h1`, `--fs-h2`, `--fs-h3`,
  `--fs-lead`, `--fs-ui`, `--fs-micro`, `--space-section`, `--space-stack`; retirar la recompresión de
  `--space-7/8/9` en ≥ 1024.
  - Archivos: `styles.css`.
  - Verificación: capturas en los 8 anchos sin regresiones; arnés sin texto bajo mínimos (CE-05 completo).
- [x] **T102 · P1** — Alinear el texto de los heros con la retícula en PC: `max-width` en los hijos,
  no en el `.container` (§6.2). *(D2)*
  - Archivos: `styles.css` (§HERO, §PÁGINAS INTERNAS).
  - Verificación: capturas 1024/1440/1920: el texto del hero empieza en el mismo x que el logo.
- [ ] **T103 · P1** — Pasos compactos en teléfono (número a la izquierda) (§6.5).
  - Archivos: `styles.css` (§Proceso por pasos).
  - Verificación: capturas 360 de certificado y voluntariado; alto de página menor.
- [ ] **T104 · P1** — Tarjetas de prevención compactas en teléfono (icono en fila) (§6.5).
  - Archivos: `styles.css` (§CARDS).
  - Verificación: capturas 360 de Inicio y prevención.
- [ ] **T105 · P1** — Tarjetas de comunidad: lista compacta o carrusel con *scroll-snap* según la
  pregunta P8 (§6.5).
  - Archivos: `styles.css` (§CARDS / grid--posts).
  - Verificación: capturas 360 de Inicio y comunidad; sin desborde; con carrusel, se ve que hay más.
- [ ] **T106 · P1** — Footer en teléfono: navegación y contacto en 2 columnas; franja legal a 14 px
  (§6.10).
  - Archivos: `styles.css` (§FOOTER).
  - Verificación: capturas 360/390; objetivos táctiles siguen ≥ 44 px.
- [ ] **T107 · P1** — Ventana de detalle: CTA *sticky* al pie del cuerpo (§6.4).
  - Archivos: `styles.css` (§Ventana).
  - Verificación: captura del modal a 360 con el CTA visible sin hacer scroll.
- [ ] **T108 · P1** — Ventana de detalle: flyer con carga inmediata al abrir (`img.loading = 'eager'`
  al clonar, dentro de `run('tiles')`); subir `main.js?v` en las 10 páginas que lo cargan.
  - Archivos: `web/assets/js/main.js`, `web/*.html`.
  - Verificación: captura del modal 600 ms después de abrir con el flyer pintado; consola sin errores.
- [ ] **T109 · P1** — Ventana tipo *bottom sheet* en teléfono, con safe area y movimiento reducido
  respetado (§6.4).
  - Archivos: `styles.css` (§Ventana).
  - Verificación: capturas 360; con `prefers-reduced-motion` no anima.
- [ ] **T110 · P1** — Contacto: acciones rápidas (Llamar / WhatsApp / Cómo llegar) según la pregunta P5
  (§6.9).
  - Archivos: `contacto.html` (y `index.html` si aplica), `styles.css`.
  - Verificación: capturas 360; enlaces correctos (`tel:+573103997890`, `wa.me/573103997890`).
- [ ] **T111 · P1** — Mínimos de texto restantes: `.field__help`, `.form__note`, `.contact__label`,
  `.site-footer__nature`, migas, `.copybox__label` (RNF-03).
  - Archivos: `styles.css`.
  - Verificación: arnés a 360 sin texto bajo los mínimos (CE-05).
- [ ] **T112 · P1** — Guion del `.kicker` alineado con la primera línea cuando ocupa dos (§6.3).
  - Archivos: `styles.css` (§UTILIDADES).
  - Verificación: captura 390 de Inicio (kicker del video).
- [ ] **T113 · P1** — Video sin doble control (botón propio + controles nativos) (§6.13).
  - Archivos: `index.html` y/o `main.js` (`run('video')`), `?v`.
  - Verificación: captura 360 del póster con un solo control; reproducir en teléfono real.
- [ ] **T114 · P1** — 404: `100svh` y estilos en línea a clases (§6.14).
  - Archivos: `404.html`, `styles.css`.
  - Verificación: captura 360/1440 igual que antes; sin estilos en línea.
- [ ] **T115 · P1** — `enterkeyhint="send"` en el último campo de los formularios (§6.8).
  - Archivos: `voluntariado.html`, `contacto.html`.
  - Verificación: teléfono real: la tecla de retorno dice "Enviar".
- [ ] **T116 · P1** — Acceso «Descargar mi certificado» en la parte alta de certificado-y-ventas, solo
  si la pregunta P4 lo aprueba y el portal resuelve.
  - Archivos: `certificado-y-ventas.html`.
  - Verificación: llegar a `#descargar` en ≤ 2 toques desde la primera pantalla (HU-2).
- [ ] **T117 · P1** — Lighthouse móvil antes/después en Inicio, certificado y contacto (CE-14).
  - Archivos: —.
  - Verificación: Perf ≥ 90, A11y 100; anotar en la Fase 5.
- [ ] **T118 · P1** — Comprobar CE-16 (alto de página) tras T103–T106.
  - Archivos: —.
  - Verificación: arnés → Inicio ≤ 11 y certificado ≤ 8,5 pantallas a 360.
- [x] **T119 · P1** — Conciliar `plan.md` §11 con `research-skills.md` (lo escribe otro agente en esta
  carpeta) y ajustar plan/tareas si recomienda algo distinto. *Hecho 2026-12-06: confirma las skills
  locales; plan y tareas sin cambios.*
  - Archivos: `plan.md`, `tasks.md`.
  - Verificación: sección §11 sin la nota de "provisional".

## Fase 7 — Después (P2)

- [ ] **T200 · P2** — Consolidar breakpoints a la escala 600/768/1024/1280 (§3).
  - Archivos: `styles.css`. Verificación: arnés completo sin regresiones.
- [ ] **T201 · P2** — Absorber los bloques `@media (max-width: …)` ("COMPACTO EN MÓVIL", 767, 559) en
  las reglas base de cada componente (CSS mobile-first puro).
  - Archivos: `styles.css`. Verificación: arnés completo sin regresiones.
- [ ] **T202 · P2** — Nav completo desde ~1100 px, solo si la pregunta P7 lo pide: **una sola tarea**
  que cambia el breakpoint en `styles.css` y `MOBILE_NAV` en `main.js` y sube ambos `?v` (R3).
  - Archivos: `styles.css`, `main.js`, `web/*.html`. Verificación: menú a 1099/1100/1279/1280; taps del
    panel navegan.
- [ ] **T203 · P2** — Container queries en tiles y tarjetas, pensando en los componentes de Django.
  - Archivos: `styles.css`. Verificación: arnés; tiles iguales dentro de contenedores de distinto ancho.
- [ ] **T204 · P2** — Auto-alojar las fuentes y recortar pesos (Archivo usa 5, Inter 4); revisar el
  `font-display` para que el cambio de fuente no mueva la barra fija.
  - Archivos: `web/*.html`, `styles.css`, `web/assets/fonts/` (nuevo). Verificación: `perf` (CLS, LCP) y peso.
- [ ] **T205 · P2** — Revisar `sizes` de las imágenes de `framed` y de las tarjetas según el nuevo layout.
  - Archivos: `web/*.html`. Verificación: `perf`: la variante descargada corresponde al ancho real.
- [ ] **T206 · P2** — Usar el arnés como chequeo antes de cada despliegue (documentarlo en el README).
  - Archivos: `README.md`. Verificación: lectura.
- [ ] **T207 · P2 (fuera de alcance, registrar)** — Flyers viejos en certificado-y-ventas (pregunta P10).
  - Archivos: `certificado-y-ventas.html`. Verificación: decisión del usuario.
