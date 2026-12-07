# Plan técnico — 001 Rediseño mobile-first

| | |
|---|---|
| **Estado** | Borrador (depende de `spec.md`; se aprueba junto con ella) |
| **Fecha** | 2026-12-06 |
| **Archivos principales** | `web/assets/css/styles.css` · `web/*.html` (solo `?v=N` en P0) · `CONTEXTO-DESARROLLO.md` |

Los identificadores M#, D#, HU-#, RNF-# y CE-# remiten a `spec.md`. Los fragmentos de CSS de este
documento son **bocetos para fijar la intención**, no código final: se ajustan al implementar y se
verifican con el arnés (§9).

---

## 1. Resumen

Refactor **incremental** de `styles.css` en tres capas, en este orden:

1. **Arreglos de alto impacto en teléfono** (P0): barra fija en una fila, texto partido en columnas,
   flyers, desborde a 320 px, hero de Inicio, objetivos táctiles, tamaños mínimos, teléfonos sin
   cortes, capa táctil, espaciados y dos ajustes de PC baratos (marca en una línea).
2. **Compactación y escala fluida** (P1): tokens tipográficos y de espaciado con `clamp()`, layouts
   compactos de tarjetas/pasos/footer en teléfono, ventana de detalle con CTA fija, alineación del
   hero en PC, y la barra de acciones inferior si se aprueba (pregunta P1 de la spec).
3. **Higiene mobile-first** (P2): consolidar breakpoints, absorber los bloques `max-width` en las
   reglas base, revisar el breakpoint del menú, container queries para el paso a Django.

No hay cambios de HTML en P0 salvo el `?v=N`. `main.js` no se toca en P0.

## 2. Estrategia: refactor incremental frente a reescritura

| Criterio | Refactor incremental | Reescritura mobile-first |
|---|---|---|
| Riesgo para la demo de mañana | Bajo: cambios acotados por componente, verificables uno a uno. | Alto: 981 líneas con decisiones documentadas en comentarios; reescribir reabre los bugs del menú (§8). |
| Base actual | Ya es mayoritariamente mobile-first (reglas base de teléfono + `min-width`); sin desborde en 87/88 combinaciones. | Se tiraría trabajo que funciona. |
| Dónde están los problemas | Concentrados en ~12 componentes (spec §2). | — |
| Deuda que queda | Bloques `max-width` al final del CSS (559/599/767/1279) y breakpoints dispersos (560, 640, 700, 860, 900, 960, 980). | Se eliminaría de una vez. |
| Esfuerzo | P0 ≈ 5 h. | Varios días + regresión completa. |

**Recomendación: refactor incremental.** La base es sana y la deuda (breakpoints dispersos, bloques
`max-width`) no es lo que el cliente va a ver. La reescritura no cabe en el plazo y su principal
beneficio —un CSS "puro" mobile-first— se consigue igual en P2, componente por componente, cuando ya
haya un arnés que detecte regresiones.

Regla para P0: cada arreglo de teléfono se escribe **en la sección de su componente** (no en el
bloque "COMPACTO EN MÓVIL" del final), o se comprueba explícitamente que ninguna regla posterior lo
pisa. El bug de los flyers (M5) nació justamente de una regla móvil al final del archivo que pisaba a
otra de igual especificidad.

## 3. Escala de breakpoints

Las variables CSS no funcionan dentro de `@media`, así que la escala se documenta como convención en
la cabecera de `styles.css` y en `CONTEXTO-DESARROLLO.md` §3.

| Nombre | Desde | Uso | Hoy |
|---|---|---|---|
| base | 0 | Teléfono. Diseño de referencia: **360 px**; se valida a 320. | igual |
| `sm` | **600 px** | Teléfono grande / apaisado: grids de 2–3 columnas, formulario en 2 columnas. | 560, 600, 640, 700 |
| `md` | **768 px** | Tablet: split en 2 columnas, cifras en 4 columnas. | 768, 860, 900 |
| `lg` | **1024 px** | PC: gutter 32 px, etiquetas completas en la barra de emergencia, ritmo vertical de escritorio. | 960, 980, 1024 |
| `nav` | **1280 px** | Nav completo. **Acoplado** a `MOBILE_NAV` en `main.js` (§8, R3). | 1280 |
| `xl` | 1440 px | Solo verificación; el contenedor sigue en 1140 px. | — |

- **P0**: las reglas nuevas usan esta escala; las existentes no se mueven (salvo las que se tocan por
  un hallazgo).
- **P2**: se migran 560/640/700 → 600, 860/900 → 768, 960/980 → 1024, revisando cada componente con
  el arnés; y los bloques `@media (max-width: …)` se absorben en las reglas base.
- Se mantienen los cortes por contenido cuando un componente lo necesite (regla de la skill
  `responsive-design`: *breakpoints por contenido, no por dispositivo*), pero se documentan.

## 4. Tipografía y espaciado fluidos

Fórmula: `clamp(min, intercepto + pendiente·vw, max)`, interpolando entre **360 px** y **1440 px**
(pendiente = Δtamaño / 1080 px). El cuerpo **no** es fluido: se queda en 16 px fijos (RNF-03).

| Token nuevo | 360 px → 1440 px | Valor propuesto | Sustituye a |
|---|---|---|---|
| `--fs-display` (h1 de Inicio) | 32 → 56 px | `clamp(2rem, 1.5rem + 2.222vw, 3.5rem)` | `.hero__title` `clamp(2rem, 1.2rem + 2.6vw, 2.6rem)` (tope 41,6 px, D4) |
| `--fs-h1` (page-hero) | 28 → 44 px | `clamp(1.75rem, 1.417rem + 1.481vw, 2.75rem)` | `.page-hero h1` (tope 36,8 px) |
| `--fs-h2` | 24 → 36 px | `clamp(1.5rem, 1.25rem + 1.111vw, 2.25rem)` | `h2` (tope 27 px) |
| `--fs-h3` | 18 → 21 px | `clamp(1.125rem, 1.05rem + .278vw, 1.3125rem)` | `h3` 20 px fijo |
| `--fs-lead` | 17 → 19 px | `clamp(1.0625rem, 1.021rem + .185vw, 1.1875rem)` | ledes de hero y bandas |
| `--fs-ui` | 14 → 15 px | `clamp(.875rem, .854rem + .093vw, .9375rem)` | etiquetas de tile, ayudas, footer, migas |
| `--fs-micro` | 12 → 13 px | `clamp(.75rem, .729rem + .093vw, .8125rem)` | *kicker*, *badge*, `brand__place` |
| `--space-section` | 40 → 72 px | `clamp(2.5rem, 1.833rem + 2.963vw, 4.5rem)` | `.section` `clamp(var(--space-7), 6vw, var(--space-8))` + la recompresión de `--space-7/8/9` en ≥ 1024 |
| `--space-stack` | 24 → 32 px | `clamp(1.5rem, 1.333rem + .741vw, 2rem)` | márgenes bajo `section-heading` |

- P0 usa solo `--fs-display` (hero) y el mínimo de `--fs-ui` en tiles; el resto es P1, para no mover
  toda la escala la víspera de la demo.
- Los `rem` respetan el tamaño de letra que el usuario elija en su navegador; el `vw` sumado a un
  `rem` mantiene el zoom funcional (no usar `vw` solo).
- Longitud de línea: `max-width: 60ch` en párrafos de teléfono ya se cumple por ancho; en PC se
  mantienen los `max-width` actuales (56–72 ch).

## 5. Capa "nativa" para móvil

Base tomada de la skill `mobile-native`, aplicando solo lo que tiene un *porqué* en este sitio:

```css
html { -webkit-tap-highlight-color: transparent; }          /* M13: sin destello gris al tocar */
a, button, summary, label, [role="button"] { touch-action: manipulation; }
.btn, .tile, .nav__toggle, .nav__close, .modal__close { -webkit-user-select: none; user-select: none; }

/* Movimiento en hover solo con puntero real (hoy .btn, .social-link y .video__play no lo están) */
@media (hover: hover) and (pointer: fine) {
  .btn:hover { transform: translateY(-1px); }
  .social-link:hover { transform: translateY(-1px); }
  .video__play:hover { transform: scale(1.06); }
}
.tile:active, .btn:active { transform: scale(.98); }        /* feedback al presionar, 100–150 ms */
```

- Los cambios de **color** en `:hover` se quedan sin filtrar, porque comparten regla con
  `:focus-visible` (paridad exigida en `CONTEXTO-DESARROLLO.md` §7); lo que se queda "pegado" y molesta
  es el movimiento.
- **No** se agrega `overscroll-behavior: none` al `html`: es un documento y el *pull-to-refresh* es
  bienvenido. El `.modal__body` ya tiene `overscroll-behavior: contain`.
- `user-select: none` nunca en `body` (las direcciones y teléfonos deben poder copiarse).
- `viewport-fit=cover` **solo** si se aprueba la barra inferior (§6.11); sin compensar con
  `env(safe-area-inset-*)` metería contenido bajo el notch en horizontal.
- `theme-color` (#E71118) ya coincide con lo primero que se ve (la barra roja); no se toca.

## 6. Cambios por componente

### 6.1 Barra superior: `.emergency-bar` + `.site-header` + nav — **P0** (M1, M2, D1)

**Problema.** La barra de emergencia es `flex-wrap` con etiqueta, tres enlaces y separadores; se
parte en 2 filas a 320–379 px y a 600–~1000 px, y el salto al cargar Inter produce el CLS de 0,119.

**Cambio.**
- Teléfono y tablet (< 1024): **una fila de tres accesos iguales**, sin etiqueta ni separadores, que
  no puede partirse:
  ```css
  .emergency-bar__inner { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0; padding-block: 0; }
  .emergency-bar__label, .emergency-bar__sep { display: none; }
  .emergency-bar__line { justify-content: center; white-space: nowrap; min-height: 44px; }
  @media (min-width: 1024px) { /* layout actual: etiqueta, separadores, alineado a la izquierda */ }
  ```
  Entre 600 y 1023 los textos `u-hide-mobile` («Bomberos», «Emergencias», «Estación») caben en tres
  columnas de ≥ 200 px; si no cabe alguno, se ocultan hasta `lg` (verificar a 600 y 768).
- Header en teléfono: `--header-h` de 72 → **60 px** y logo de 48 → 40 px bajo 600 px. Barra total ≈
  44 + 61 = **105 px** (CE-02 pide ≤ 112).
- PC: `.brand__name { white-space: nowrap; }` y, si a 1280 no cabe, bajar el padding de
  `.nav__link` (hoy 8px 9px) o el `gap` del menú. Verificar a 1280, 1440 y 1920 (CE-10).
- El scroll a anclas se ajusta solo: `main.js` mide `--topbar-h` en `load`, `resize` y
  `fonts.ready`.
- **Prohibido** (ver §8): esconder la barra al hacer scroll con `transform`, o cualquier
  `filter`/`backdrop-filter`/`transform` en `.topbar` o `.site-header`.

### 6.2 Heros — **P0** (M6) y **P1** (D2, D4)

**Inicio, teléfono (< 600 px), opción A de la pregunta P2 (recomendada): foto arriba, texto debajo.**
- `.hero__media` pasa de `position: absolute; inset: 0` a bloque en flujo con
  `aspect-ratio: 16 / 10` (≈ 225 px a 360), mostrando al equipo completo; `object-position` se ajusta
  para centrar las caras.
- `.hero__overlay` se limita a un degradado inferior sobre la foto (transición al fondo) y el
  contenido queda sobre un fondo sólido (`--color-ink` con el rojo profundo del velo actual hacia
  abajo), así el texto mantiene AA sin depender de la foto.
- `.hero__chevrons` se conserva al pie del hero.
- Cálculo de primera pantalla a 360×800: 105 (barra) + 225 (foto) + ~150 (kicker + título) + ~130
  (lede) + 52 (CTA) ≈ 660 px → CTA principal y foto visibles (CE-08).
- **Se conserva** el mismo `<img>` con su `srcset`, `sizes="100vw"`, `fetchpriority="high"` y el
  `<link rel="preload">` con `imagesrcset` idéntico (si cambia `sizes`, hay que cambiar también
  `imagesizes` en el preload: gotcha de `CONTEXTO-DESARROLLO.md` §4).
- ≥ 600 px: el hero actual (foto de fondo con velo) sin cambios.
- Opción B (si el usuario la prefiere): foto de fondo, velo transparente en el tercio superior y
  contenido alineado abajo (`display: flex; align-items: flex-end; min-height: calc(100svh - var(--topbar-h))`).
  Mismo esfuerzo; se cambia la tarea T013.

**Todos los heros.**
- `.hero__emergency`: ver §6.3.
- `.page-hero__lede` + `.hero__actions`: margen entre ambos (hoy pegados, M14).
- `.hero__title` con `--fs-display` (P0); `.page-hero h1` con `--fs-h1` (P1).
- **P1 (D2)**: alinear el texto del hero con la retícula en PC. Hoy `max-width: 720px/760px` va en
  el `.container` (que se centra); pasa a los hijos (`.hero__content > * { max-width: … }`) y el
  contenedor conserva su ancho y su borde izquierdo.

### 6.3 Patrón "icono + texto" (texto partido en columnas) — **P0** (M3, D5)

`display: flex/inline-flex` convierte cada trozo de texto y cada `<strong>`/`<a>` en un ítem
independiente; `grid` tiene el mismo problema. Solución **solo CSS**, sin tocar el HTML de 5 páginas:
el contenedor vuelve a ser bloque y el icono se posiciona.

```css
.services__foot-text, .hero__emergency {
  display: block; position: relative;
  padding-left: calc(20px + var(--space-2));   /* ancho del icono + separación */
}
.services__foot-text > .ico, .hero__emergency > .ico { position: absolute; left: 0; top: .2em; }
/* .hero__emergency conserva su píldora: inline-block + radio --radius-lg cuando ocupe 2 líneas */
```

Afecta a Inicio (×3), servicios, certificado-y-ventas y 404. Se revisan también, por si acaso, los
demás `flex` con texto suelto (hoy `.form__note`, `.kicker`, `.card__more` solo tienen un nodo de
texto y no fallan). P1: el guion del `.kicker` se alinea con la primera línea
(`align-items: flex-start` + margen superior en `::before`).

### 6.4 Tiles y ventana de detalle — **P0** parcial, resto **P1** (M8, M9, M11)

- **P0** etiqueta de tile ≥ 14 px en teléfono (hoy 13,1 px en el bloque "COMPACTO EN MÓVIL").
- **P0** tile huérfano: en 2 columnas, el último tile impar ocupa las dos:
  `.grid--tiles > .tile-item:last-child:nth-child(odd) { grid-column: 1 / -1; }` solo bajo 600 px
  (a 600–899 la rejilla es de 3 y a ≥ 900 de 4 en certificado; revisar 8 tiles a 3 columnas).
- **P0** `.modal__close` de 36 → **44 px** (también bajo 600 px) y `.modal__head` con el padding
  recalculado.
- **P1** CTA de la ventana siempre visible: `.modal__cta { position: sticky; bottom: 0; background: #fff; }`
  con sombra superior, dentro de `.modal__body` (contenedor con scroll).
- **P1** flyer sin caja vacía: en `run('tiles')` de `main.js`, al clonar el detalle, poner
  `img.loading = 'eager'` (o precargar en `pointerdown`). Toca JS → subir también `main.js?v`.
- **P1** ventana tipo *bottom sheet* en teléfono (anclada abajo, esquinas superiores redondeadas,
  `padding-bottom: env(safe-area-inset-bottom, 0)`), con la animación ya condicionada a
  `prefers-reduced-motion: no-preference`.

### 6.5 Tarjetas, pasos y checklist — **P1** (M8, M12)

- `.step-card`: en teléfono, número a la izquierda y texto a la derecha (grid de 2 columnas), sin
  tarjeta alta por paso; texto a 16 px (hoy 14,7 px).
- `.card--tip` (prevención, Inicio): en teléfono, icono a la izquierda en fila, padding menor.
- `.card--post` (comunidad, Inicio): lista compacta con imagen a la izquierda (40 %) o carrusel con
  `scroll-snap-type: x mandatory` según la pregunta P8. Si es carrusel: `touch-action` innecesario
  (scroll nativo), indicador visual de que hay más tarjetas, y nada de autoplay.
- `.framed__badge small` ≥ 12 px (hoy 10,6 px) — **P0** por barato.
- `.checklist`: sin cambios (ya funciona); solo verificar a 320.

### 6.6 Split, `framed` y flyers — **P0** (M5)

- Restaurar `aspect-ratio: auto` y `object-fit: contain` para `.framed--poster img` también bajo
  768 px, y que `.framed--poster` use todo el ancho disponible hasta 420 px. Meta: ≥ 280 px de ancho a
  360 (CE-07).
- Regla de orden: la corrección va **después** del bloque `@media (max-width: 767px)` o se sube la
  especificidad (`.framed.framed--poster img`), y se documenta en un comentario.

### 6.7 Bandas CTA — **P0** (M10, M14)

- `.cta-band h2 { margin-bottom: var(--space-3); }` (hoy el título queda pegado al párrafo).
- Teléfonos sin cortes: `a[href^="tel:"], .cta-band__note a, a[href^="https://wa.me/"]:not(.btn) { white-space: nowrap; }`.
- Botones a ancho completo bajo 600 px (ya existe para `< 560`; unificar a 600 en P2).

### 6.8 Formularios — **P0** parcial (HU-3)

- Ya cumplen 16 px y ≥ 48 px de alto: **no tocar** `font-size` ni `min-height` de los campos.
- **P0** consentimiento: `.field--check` con `min-height: 44px; align-items: center` y casilla de 24 px;
  el `<label>` ya está asociado, así que toda la fila es objetivo táctil.
- **P0** botón de envío `width: 100%` bajo 600 px.
- **P1** `.field__help` y `.form__note` a ≥ 14 px; `enterkeyhint="send"` en el último campo (HTML).

### 6.9 Contacto y mapa — **P0** parcial, **P1**

- **P0** separación entre la lista de datos y «Síguenos en redes» (M14).
- **P1** acciones rápidas en teléfono (Llamar / WhatsApp / Cómo llegar) con los datos ya publicados;
  «Cómo llegar» depende de la pregunta P5.
- El iframe del mapa no se toca (en headless sale en blanco por la carga diferida; verificar en el
  teléfono real).

### 6.10 Footer — **P0** parcial, **P1** (M7, M12)

- **P0** objetivos táctiles: enlaces de `.site-footer__col` como `display: inline-block;
  padding-block: 12px` (≥ 44 px de alto) y `gap` de la lista a 0 para no alargar más el footer; los
  «119»/«123» de la columna de contacto con relleno propio.
- **P0** migas (`.breadcrumbs a`) con relleno vertical hasta 44 px de alto efectivo.
- **P1** teléfono: navegación y contacto en 2 columnas, marca + lema arriba, franja legal a 14 px
  (hoy 13,1 px).

### 6.11 Botón WhatsApp / llamada de emergencia (barra de acciones inferior) — **P1, condicionado a P1 de la spec**

Hoy no existe botón flotante. Si se aprueba:
- Barra fija inferior solo bajo 768 px con 3 acciones (119 · 123 · WhatsApp de la estación), 56 px +
  `env(safe-area-inset-bottom, 0)`; `<a href>` simples (sin `window.open`).
- `viewport-fit=cover` en el `<meta name="viewport">` de las 11 páginas (cambio de HTML) y compensar
  con `env(safe-area-inset-*)` en la barra y en `.container` (horizontal).
- `z-index` **por debajo** de `.nav__scrim` (`calc(var(--z-overlay) - 2)`) para que el menú la tape,
  y `body { padding-bottom: … }` para que no oculte el final de la página ni el foco (*focus not
  obscured*, WCAG 2.2).
- Con barra inferior, la barra de emergencia superior podría dejar de ser *sticky* en teléfono:
  decisión del usuario (pregunta P1).

### 6.12 Tablas y listas de precios

No hay: el sitio **no publica precios** (`CONTEXTO-DESARROLLO.md` §5, todo va a WhatsApp/correo).
Lo más cercano son los `.copybox` de donaciones (entidad y NIT), que ya hacen `flex-wrap` y se ven
bien a 320. Si en el futuro se publican precios, usar lista de tarjetas en teléfono, no tabla.

### 6.13 Video — **P1** (M14)

El botón de play propio se superpone a los controles nativos (`controls`) en el póster. Opciones:
quitar `controls` hasta el primer `play` (en `main.js`, dentro de `run('video')`) o esconder el botón
propio cuando el navegador muestra controles. Toca JS/HTML → P1.

### 6.14 Página 404 — **P1**

`min-height: 100vh` en línea → `100svh` (con `100vh` como respaldo previo) y pasar los 7 estilos en
línea a clases. El arreglo de §6.3 ya corrige su aviso de emergencia en P0.

### 6.15 Escritorio (1024–1920) — resumen

| Qué | Prioridad |
|---|---|
| Marca en una línea (D1) | P0 |
| Punto suelto en avisos (D5) | P0 (sale con §6.3) |
| Escala `--fs-display` del hero (D4) | P0 |
| Alineación del hero con la retícula (D2) | P1 |
| `--fs-h1`/`--fs-h2` fluidos (D4) | P1 |
| Nav completo desde ~1100 px (D3) | P2, condicionado a P7 |

## 7. Archivos afectados

| Archivo | P0 | P1 | P2 |
|---|---|---|---|
| `web/assets/css/styles.css` | Casi todas las tareas | Tokens fluidos, compactos, modal, barra inferior | Consolidación de breakpoints |
| `web/*.html` (11) | Solo `styles.css?v=4` | `viewport-fit=cover` (si barra inferior), `enterkeyhint`, 404 sin estilos en línea, `main.js?v` si se toca JS | — |
| `web/assets/js/main.js` | — | `run('tiles')` (carga del flyer), `run('video')` | `MOBILE_NAV` solo si cambia el breakpoint (junto con CSS) |
| `scripts/auditoria_responsive.mjs` (nuevo) | Arnés de auditoría (§9) | `perf` integrado | — |
| `CONTEXTO-DESARROLLO.md` | Breakpoints, tokens nuevos, gotchas nuevos (§3, §7) | — | — |
| `specs/001-rediseno-mobile-first/tasks.md` | Marcar tareas | — | — |

`portal/` no se toca en ninguna fase.

## 8. Riesgos

### Gotchas ya resueltos que **no** se deben reintroducir

| ID | Gotcha | Cómo se protege en este plan |
|---|---|---|
| R1 | `.topbar` debe llevar `z-index: var(--z-overlay)`. Con `--z-sticky` el panel del menú móvil queda bajo `.nav__scrim` (z 39) y los taps no navegan. | §6.1 no toca el `z-index`. La verificación incluye abrir el menú y comprobar que el punto tocado cae dentro del panel (`elementFromPoint`), como en la auditoría. |
| R2 | Nada de `backdrop-filter`, `filter` ni `transform` en `.site-header` ni en `.topbar`: crean bloque contenedor y atrapan al panel `position: fixed`. | Prohibido el patrón "esconder header al hacer scroll" con `transform`. Las reglas táctiles nuevas (`:active` con `scale`) se aplican a `.btn`/`.tile`, nunca a ancestros del panel. |
| R3 | El breakpoint del menú (1280 px) está duplicado en `styles.css` y en `MOBILE_NAV` de `main.js`. | P0 y P1 no lo cambian. Si P2 lo cambia, es **una sola tarea** que edita ambos archivos y sube los dos `?v`. |
| R4 | `.js .reveal { opacity: 0 }`: si el JS falla, el contenido queda invisible. Cada bloque de `main.js` va envuelto en `run(nombre, fn)` con try/catch. | Todo JS nuevo (P1) va en su propio `run()`. No se agregan `.reveal` a elementos críticos de la primera pantalla (barra, hero). |
| R5 | `window.open(url, '_blank', 'noopener')` devuelve siempre `null`; no tratarlo como pop-up bloqueado. | El flujo de formularios no se toca. La barra inferior (P1) usa `<a href>` simples, sin `window.open`. |

### Riesgos nuevos

| ID | Riesgo | Mitigación |
|---|---|---|
| R6 | Reglas móviles al final del CSS que pisan reglas de componente con la misma especificidad (así nació M5). | Escribir cada arreglo en la sección de su componente o comprobar el orden; capturas de antes/después en 360. |
| R7 | El hero apilado (opción A) cambia el LCP o duplica la descarga de la imagen. | Mismo `<img>`, mismo `srcset`/`sizes`, mismo preload; comparar LCP y peso con `perf` (CE-11, CE-12). |
| R8 | `body { overflow-x: hidden }` **no** impide que el viewport de layout crezca en móvil (a 320 px pasó a 340): esconde el síntoma en PC y no en el teléfono. | Medir el desborde como `innerWidth ≠ ancho del dispositivo`, no solo `scrollWidth`. No confiar en `overflow-x: hidden` para "arreglar" desbordes. |
| R9 | Una barra fija inferior (P1) tapa el foco, el final de la página o queda sobre el menú. | `z-index` bajo el scrim, `padding-bottom` en `body`, prueba de *focus not obscured* con teclado. |
| R10 | La emulación no reproduce hover pegado, destello de tap, zoom de iOS, notch ni teclado. | Checklist en teléfono real antes de la demo (§9.4). |
| R11 | Caché de Caddy de 24 h: el cliente ve el CSS viejo. | Subir `?v` en las 11 páginas (§10) y verificar en la URL desplegada desde el teléfono. |
| R12 | Despliegue tardío la víspera de la demo. | Desplegar con margen (pregunta P6) y repetir la verificación en la URL real. |
| R13 | `100vh` en la 404 (barra del navegador) y `dvh` en heros (salto de layout al hacer scroll). | `svh` para heros/páginas completas, `dvh` solo para el modal (ya lo usa). |

## 9. Verificación

### 9.1 Arnés de capturas y mediciones (el mismo de la auditoría)

Copia en `C:\Users\ardil\AppData\Local\Temp\claude\s\820969312040\scratchpad\audit\_arnes\`
(`audit.mjs`, `summary.mjs`, `perf.mjs`, `debug320.mjs`, `crop.py`). Tarea T001: llevarlo a
`scripts/auditoria_responsive.mjs` (carpeta temporal: puede borrarse). Pasos:

```bash
# 1) Servir el sitio
cd web && python -m http.server 8765 --bind 127.0.0.1
# 2) Chrome headless con depuración remota (escala 1: si no, el viewport de layout queda más
#    ancho que la ventana y la captura recorta el lado derecho)
"C:/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --remote-debugging-port=9333 \
  --user-data-dir=<carpeta-temporal> --hide-scrollbars --force-device-scale-factor=1 about:blank
# 3) Auditoría (Node 24, WebSocket global) y resumen
node scripts/auditoria_responsive.mjs <carpeta-salida>
node <summary> <carpeta-salida>/metrics.json
```

Por cada página y ancho el arnés:
1. `Emulation.setDeviceMetricsOverride({ width, height, deviceScaleFactor: 1, mobile })` y
   `Emulation.setTouchEmulationEnabled` en teléfono/tablet.
2. Navega, desactiva `scroll-behavior: smooth`, recorre la página para disparar `IntersectionObserver`
   y la carga diferida, fuerza `.reveal.is-visible`, espera imágenes y fuentes.
3. Mide con `Runtime.evaluate` (ver anexo): viewport de layout y `scrollWidth`; elementos que salen
   del viewport (causa raíz, excluyendo `#navMenu`, el scrim y `<dialog>`); objetivos táctiles
   < 44×44 separando los inline; texto < 16 px agrupado por selector; tamaño y fuente de los campos;
   alto de `#topbar`, del hero y posición de la primera CTA.
4. Captura primer pantallazo (PNG) y página completa (JPEG, `captureBeyondViewport`).
5. Interacciones: menú abierto a 390 (con `elementFromPoint` dentro del panel) y ventana de detalle
   a 360 y 1440.

Anchos: capturas en **360×800, 390×844, 768×1024, 1440×900**; mediciones en **320×568, 1024×768,
1280×800, 1920×1080**.

### 9.2 Rendimiento

`perf.mjs`: 360×800 DPR 2, red emulada 150 ms RTT / 1,6 Mbps, CPU ×4, caché desactivada; FCP, LCP
(con el elemento), CLS **con el origen de cada desplazamiento**. Correr 2–3 veces y quedarse con la
mediana (la primera corrida con la CDN en frío sale atípica). Lighthouse móvil (CE-14) cuando esté
disponible en el entorno; no se pudo ejecutar en la auditoría.

### 9.3 Criterios

Se comparan uno a uno los CE-01…CE-16 de la spec contra la línea base de `metrics.json` y se anota
el resultado en `tasks.md` (Fase 5). Lo que no se pudo medir se declara como tal.

### 9.4 Teléfono real (obligatorio antes de la demo)

Servir por red local (`python -m http.server 8000 --bind 0.0.0.0` y abrir `http://<IP-del-PC>:8000/`
desde el teléfono en la misma Wi-Fi; Windows pedirá permiso de firewall) o usar la URL de Railway ya
desplegada. Android: depuración con `chrome://inspect`. Checklist:

1. Inicio: barra de emergencia en una fila; foto del equipo visible; CTA visible.
2. Tocar «119» abre el marcador (cancelar la llamada).
3. Abrir el menú, tocar «Certificados»: navega. Cerrar con el botón del panel.
4. Ningún botón queda "levantado" después de tocarlo; sin destello gris.
5. Certificado: flyer legible; abrir un tile, cerrar con la X; el CTA de WhatsApp se ve.
6. Voluntariado: tocar un campo no hace zoom; la casilla de consentimiento se marca tocando el texto.
7. Enviar el formulario de contacto: abre WhatsApp con el mensaje.
8. Girar a horizontal: nada queda bajo el notch; sin scroll lateral.
9. Recorrer las 11 páginas sin scroll lateral.
10. Con "reducir movimiento" activado, sin animaciones de entrada.

## 10. Cache busting

- Al tocar `styles.css`: `styles.css?v=3` → **`?v=4`** en las **11** páginas. Ojo: `404.html` usa ruta
  absoluta (`/assets/css/styles.css?v=3`) y **no** carga `main.js`.
- Si se toca `main.js` (P1): `main.js?v=3` → `?v=4` en las 10 páginas que lo cargan.
- Comprobación: `grep -c "styles.css?v=4" web/*.html` devuelve 1 por archivo (11 archivos) y no queda
  ningún `?v=3`.
- Un solo incremento por despliegue (no por commit).

## 11. Skills de apoyo

**Conciliada con [`research-skills.md`](research-skills.md) (2026-12-06).** La investigación confirma
esta selección: las skills ya instaladas son las mejores para HTML/CSS puro y no hace falta instalar
nada para la demo. Plan y tareas no cambian.

- **Base:** `mobile-native` + `responsive-design` (CSS puro, sin dependencias de framework).
- **Solo consulta:** `ui-ux-pro-max` con `--domain ux`; su `--stack` no aplica (solo trae `html-tailwind`).
- **No se usan en esta spec:** `frontend-design` (empuja a reinventar la estética, fuera de alcance) y
  `apple-design` (gestos y animación, no es el problema actual).
- **Externa opcional, requiere visto bueno del usuario para instalarla:**
  `vercel-labs/agent-skills@web-design-guidelines` (≈951K instalaciones, 3 auditorías de seguridad en
  verde), como auditoría final de solo lectura después de las P0; ignorar sus reglas de React. Se
  instalaría con `npx skills add vercel-labs/agent-skills@web-design-guidelines -g -y`.
- **Descartadas:** `pbakaus/impeccable` (Snyk *Fail*, descarga un binario), `taste-skill` (instala un
  hook `Stop` y empuja a rediseñar todo), `ui-taste` (sin repo verificable).

| Skill local | Qué se toma para este plan |
|---|---|
| `responsive-design` (`~/.claude/skills/responsive-design/`, refs `breakpoint-strategies.md`, `fluid-layouts.md`, `container-queries.md`) | Mobile-first con `min-width`; breakpoints por contenido; tipografía y espaciado fluidos con `clamp(min, rem + vw, max)` (fórmula de §4); objetivos de 44×44; cuidado con `100vh`; container queries para componentes (P2, útil al portar a Django). |
| `mobile-native` (`~/.claude/skills/mobile-native/`) | Hover solo con `(hover: hover) and (pointer: fine)`; sin `-webkit-tap-highlight-color`; `touch-action: manipulation`; feedback `:active`; `svh` para heros y `dvh` para modales; inputs ≥ 16 px y **nunca** desactivar el zoom; `viewport-fit=cover` + `env(safe-area-inset-*)` solo con elementos fijos; `user-select: none` solo en controles; probar en hardware real. |
| `ui-ux-pro-max` (`~/.claude/skills/ui-ux-pro-max/`, `references/quick-reference.md`) | Prioridades: accesibilidad y táctil primero (contraste 4,5:1, 44×44 con 8 px de separación), luego layout (sin scroll horizontal, `readable-font-size` 16 px, `line-length` 35–60 caracteres en móvil, `fixed-element-offset`, `viewport-units`), y `focus-not-obscured` para cualquier barra fija. |

## Anexo — núcleo de las mediciones (para reconstruir el arnés si se pierde)

```js
// Dentro de Runtime.evaluate, tras preparar la página (ver §9.1)
const W = innerWidth;                       // en emulación móvil, si algo desborda, innerWidth CRECE
const vis = el => el.checkVisibility({ checkVisibilityCSS: true });
const menu = document.getElementById('navMenu');
const skip = el => (menu?.contains(el) && getComputedStyle(menu).position === 'fixed')
                || el.id === 'navScrim' || el.closest('dialog');
// 1) Desborde: elemento fuera del viewport cuyo padre está dentro (causa raíz)
// 2) Táctiles: a[href], button, input, select, textarea, summary con ancho o alto < 44
//    (inline = display:inline dentro de un texto más largo → se reporta aparte)
// 3) Texto: TreeWalker de nodos de texto visibles, font-size < 16 agrupado por selector
// 4) Primer pantallazo: alto de #topbar, rect del primer <section>, rect de la primera .btn de <main>
```
