# 001 — Rediseño mobile-first del sitio web

| | |
|---|---|
| **Estado** | **P0 hecha** (desplegada el 2026-12-06 y aprobada por el usuario en su teléfono el 2026-12-07) · P1/P2 siguen en Borrador |
| **Fecha** | 2026-12-06 |
| **Rama** | `rediseno-mobile-first` (sale de `main` @ 9747ebd), en el worktree `.claude/worktrees/rediseno-mobile-first` |
| **Hito** | Presentación al cliente el **2026-12-07**, mostrada sobre todo **en celular** (también en PC) |
| **Aprueba** | El usuario (dueño del proyecto) — ver `specs/README.md` |
| **Documentos relacionados** | `plan.md`, `tasks.md` (esta carpeta) · `CONTEXTO-DESARROLLO.md` · `PLAN-DE-ACCION.md` |

---

## 1. Contexto

El sitio del Cuerpo de Bomberos Voluntarios de Restrepo es estático (`web/`, 11 páginas, un
`styles.css` y un `main.js`, sin build step; media en Cloudinary). Ya tiene un sistema de diseño sólido
(tokens del logo, galón rojo-dorado, cruz como marca de agua, Archivo + Inter) y se construyó
"mobile-first" en intención: la mayoría de las reglas base son de teléfono y crecen con `min-width`.

Pero la presentación del 7 de diciembre se hará **en el celular del cliente**, y la auditoría de
hoy muestra que el sitio *funciona* en teléfono sin *verse* cuidado en teléfono: casi no hay scroll
horizontal, pero sí una barra fija que se come un quinto de la pantalla, textos partidos en columnas,
flyers convertidos en miniaturas, objetivos táctiles diminutos y páginas de hasta 13 pantallas de alto.

## 2. Problema — hallazgos de la auditoría (2026-12-06)

**Método.** Chrome headless (v158) controlado por CDP desde Node 24, emulación de dispositivo con
`deviceScaleFactor: 1` (para no recortar el lado derecho), táctil activado en anchos de teléfono y
tablet. Las 11 páginas en 360×800, 390×844, 768×1024 y 1440×900 con captura de primer pantallazo y de
página completa, más mediciones (sin capturas completas) en 320×568, 1024×768, 1280×800 y 1920×1080.
Se midió por página y ancho: desborde horizontal, objetivos táctiles < 44×44 px, texto < 16 px,
tamaño de los campos de formulario, alto de la barra fija y posición de la CTA principal. Aparte, una
línea base aproximada de rendimiento (360 px, red "4G lenta" emulada, CPU ×4): FCP, LCP y CLS con el
origen de cada desplazamiento.

Capturas, métricas y arnés: `C:\Users\ardil\AppData\Local\Temp\claude\s\820969312040\scratchpad\audit\`
(`metrics.json`, `resumen-metricas.txt`, `_arnes/`). Es una carpeta temporal: el arnés se debe llevar al
repo antes de implementar (tarea T001).

### 2.1 Hallazgos en celular

| # | Hallazgo | Dónde (página · ancho) | Evidencia |
|---|---|---|---|
| M1 | **La barra de emergencia se parte en 2 filas** y deja un separador «·» colgando al final de la primera. Como toda la barra superior es *sticky*, ocupa **167 px fijos**: 21 % de la pantalla a 360×800, **29 % a 320×568** y 16 % a 768×1024 (a 600–1023 px reaparecen las etiquetas y vuelve a partirse). A 390 cabe en una fila (121 px). | Las 10 páginas con barra · 320, 360, 768 | `*__360x800__fold.png`, `index__768x1024__full.jpg`; `topbarH` en `metrics.json` |
| M2 | **Ese salto de 1 a 2 filas es además un CLS de 0,119** (> 0,1): con la fuente de respaldo la barra cabe en una fila; al llegar Inter se parte y empuja toda la página 46 px hacia abajo. | certificado-y-ventas (constante) e Inicio (según cuándo llegue la fuente) · 360 | `_arnes/perf.mjs`: fuentes del desplazamiento `HEADER.site-header [48→94]`, `MAIN [121→167]` |
| M3 | **Textos "despedazados" en columnas.** `.services__foot-text` y `.hero__emergency` son `inline-flex` con texto mezclado con `<strong>`/`<a>`: cada trozo se vuelve una columna («¿Tu negocio necesita el │ certificado de seguridad humana │ o equipos de seguridad?», «Llama ya al │ 119 │ o al │ 123 │ .»). | Inicio (×3), servicios, certificado-y-ventas, 404 · 320–768 (en PC deja el punto suelto) | `index__390x844__full.jpg` tramo 2; `certificado-y-ventas__360x800__full.jpg` |
| M4 | **Scroll horizontal real a 320 px**: el botón «Entrar al portal de certificados» (`white-space: nowrap`, 295 px) agranda el viewport de layout a **340 px**, así que la página entera se ve encogida o se arrastra de lado. A 360 se sale del relleno de su tarjeta. | certificado-y-ventas · 320 (y 360 dentro de la tarjeta) | `metrics.json` (`W: 340`), `_arnes/debug320.mjs` |
| M5 | **Flyers verticales convertidos en miniaturas.** La regla móvil `.framed img { aspect-ratio: 16/10 }` (al final del CSS) pisa a `.framed--poster img { aspect-ratio: auto }`: el flyer se muestra a ~160 px de ancho dentro de una caja gris. | certificado-y-ventas (×2), prevención (×2) · < 768 | `certificado-y-ventas__360x800__full.jpg`, `prevencion__360x800__full.jpg` |
| M6 | **Hero de Inicio poco aprovechado**: 678 px de alto bajo la barra de 167 px (360×800). La foto del equipo —el activo más fuerte para el cliente— queda casi oculta bajo el velo oscuro y el texto; las cifras quedan fuera de la primera pantalla. A 320×568 la CTA principal no aparece sin scroll. | Inicio · 320, 360 | `index__360x800__fold.png`, `index__320x568__fold.png` |
| M7 | **Objetivos táctiles pequeños en todas las páginas**: 11 enlaces del footer de **20 px** de alto por página, miga «Inicio» 34×16, «119»/«123» del aviso de emergencia del hero 23×25 (Inicio, 404) y de 20 px en el footer, botón cerrar de la ventana de detalle **36×36**, casillas de consentimiento 20×20. Total: 13–15 objetivos < 44 px por página (sin contar enlaces dentro de párrafos). | Todas · 360 | `resumen-metricas.txt` §Objetivos táctiles |
| M8 | **Texto pequeño**: etiquetas de los tiles a **13,1 px** (5 páginas); texto de los pasos a 14,7 px; ayudas de formulario 13,1 px; nota del formulario 13,6 px; `small` del sello «+23 años» a **10,6 px**. El cuerpo general sí está en 16 px y los campos en 16 px (no hay zoom de iOS). | Inicio, servicios, certificado, quiénes somos, donaciones, voluntariado, contacto · 360 | `resumen-metricas.txt` §Texto < 16px |
| M9 | **Tiles huérfanos**: en 2 columnas el último tile queda solo cuando el número es impar (servicios 9, donaciones 3, quiénes somos 3 × 3 grupos); alturas desiguales entre filas. | servicios, donaciones, quiénes somos · < 600 | `servicios__360x800__full.jpg` |
| M10 | **Teléfono partido en dos líneas** («310 399 / 7890», «310 / 399 7890»). | Inicio, comunidad, quiénes somos (bandas CTA), certificado-y-ventas · 360–390 | `comunidad__360x800__full.jpg` |
| M11 | **Ventana de detalle (tiles) incómoda en celular**: botón cerrar de 36 px, la CTA «Cotizar por WhatsApp» queda debajo del pliegue del modal sin indicio de que hay más, y el flyer se ve como caja gris vacía al abrir (carga diferida). | certificado-y-ventas, servicios, Inicio · 360 | `certificado-y-ventas__360x800__modal.png` |
| M12 | **Páginas muy largas**: Inicio 10.295 px (**12,9 pantallas** a 360), certificado 9,9, quiénes somos y prevención 9,1. Contribuyen: tarjetas de comunidad 3:2 a ancho completo, 6 tarjetas de prevención apiladas, pasos en tarjetas altas, dos avisos seguidos en Inicio y un footer de una columna de ~1.000 px. | Inicio, certificado, quiénes somos, prevención · 360 | `docH` en `metrics.json` |
| M13 | **Estados hover "pegados" y flash de tap** (por código; la emulación no lo reproduce): `.btn:hover`, `.social-link:hover` (translateY) y `.video__play:hover` (scale) no están dentro de `@media (hover: hover)`; no hay `-webkit-tap-highlight-color` ni `touch-action: manipulation`. | Global | `styles.css` §Botones, §Contacto, §Video |
| M14 | Detalles de espaciado: título de las bandas CTA pegado al párrafo; lede del page-hero pegado a los botones; «Síguenos en redes» pegado a la lista de datos en contacto; el guion del *kicker* se descuadra cuando el kicker ocupa dos líneas; botón de play propio superpuesto a los controles nativos del video. | Varias · 360–768 | capturas `__full.jpg` |

### 2.2 Hallazgos en PC

| # | Hallazgo | Dónde | Evidencia |
|---|---|---|---|
| D1 | La marca del header se parte («Bomberos / Voluntarios») porque el nav de 7 ítems + CTA la aprieta. | Todas · 1280, 1440, 1920 | `*__1440x900__fold.png` |
| D2 | El texto de los heros no se alinea con la retícula: empieza en x≈392 a 1440 y x≈632 a 1920, mientras el logo y el contenido empiezan en 182 / 422 (el `max-width` va en el `.container`, que se centra). | Inicio y páginas internas · ≥ 1024 | `index__1920x1080__fold.png` |
| D3 | Menú hamburguesa en portátiles de 1024–1279 px (p. ej. 1366×768 con escala 125 % ≈ 1093 px). | Todas · 1024 | `index__1024x768__fold.png` |
| D4 | Escala tipográfica corta en pantallas grandes: el h1 del hero tope en 41,6 px y los h2 en 27 px a 1440. | Todas · ≥ 1280 | capturas 1440 |
| D5 | M3 también se ve en PC (punto final suelto: «…línea 119 .», «…normatividad colombiana vigente .»). | Inicio, certificado · 1440 | `certificado-y-ventas__1440x900__full.jpg` |

### 2.3 Lo que ya está bien (no se debe romper)

- Sin desborde horizontal en 87 de las 88 combinaciones página × ancho (la excepción es M4).
- Menú móvil: el panel recibe los taps (el punto de prueba cae dentro del panel), trae las líneas
  119/123 y la trampa de foco; los gotchas de `CONTEXTO-DESARROLLO.md` §7 están resueltos.
- Campos de formulario a 16 px y 48–54 px de alto; etiquetas visibles; consentimiento en el mensaje.
- Cuerpo de texto a 16 px; contraste de la paleta validado (AA) en `CONTEXTO-DESARROLLO.md` §3.
- Peso contenido: Inicio ≈ 341 KB codificados en 11 recursos a 360 px (DPR 1, tras recorrer la página);
  LCP de Inicio 1,5–1,8 s en 4G lenta emulada con CPU ×4 (una corrida atípica de 11 s con la CDN en frío).

### 2.4 Lo que no se pudo verificar

- **Lighthouse**: no se pudo ejecutar en esta sesión; no hay puntaje base. El LCP/CLS de arriba es
  una medición propia por CDP sobre servidor local (sin gzip), no equivalente a Lighthouse.
- **Teléfono real**: nada de lo anterior se probó en hardware (hover pegado, flash de tap, zoom de
  iOS, notch, teclado en pantalla). La emulación no los reproduce.
- **Contraste sobre fotos** (hero): no se midió automáticamente.
- **Mapa de Google** (iframe diferido): sale en blanco en las capturas headless; no indica un fallo real.

## 3. Objetivo

Que el sitio se vea **pensado para el celular** —primera pantalla limpia, emergencias siempre a un
toque sin robar pantalla, textos y botones cómodos para el pulgar, flyers legibles, páginas más
cortas— y **igual de cuidado en PC**, sin cambiar la identidad de marca, sin contenido nuevo y sin
romper lo que ya funciona. Para la demo de mañana, lo imprescindible (P0) debe caber en una sesión
de 4–6 h.

## 4. Alcance

### Dentro
- Presentación responsive de las 11 páginas de `web/`: layout, tipografía, espaciado, objetivos
  táctiles, comportamiento táctil, primera pantalla y ventana de detalle.
- Componentes: barra superior (emergencia + header + menú), heros, tiles + ventana de detalle,
  tarjetas, pasos, checklist, split/flyers, bandas CTA, formularios, contacto, footer, video, 404.
- Ajustes de PC (1024–1920) que salgan de la misma revisión (D1–D5).
- Capa "nativa" mínima para móvil (hover solo con puntero, sin flash de tap, `:active`, `svh`).
- Cache busting (`?v=N`) y actualización de `CONTEXTO-DESARROLLO.md`.
- Llevar el arnés de auditoría al repo para repetir la medición.

### Fuera
- **Portar a Django** (los nombres de componentes se mantienen compatibles, pero no se porta nada).
- **Contenido nuevo**: textos, datos de la entidad, cifras, fotos o flyers nuevos. Ocultar o acortar
  textos existentes en celular es una decisión editorial → pregunta abierta P3.
- **El portal de certificados** (`portal/`): no se toca. Solo se trata la *presentación* del bloque
  `#descargar` que ya existe en `certificado-y-ventas.html` (ver pregunta abierta P4).
- **Cambiar la identidad de marca**: colores, tipografías, logo, galón, cruz, iconografía Lucide.
- Backend de formularios, CSP, dominio, modo oscuro.

## 5. Usuarios e historias

Los criterios usan "teléfono" = viewport de 360×800 salvo que se diga otra cosa; deben cumplirse
también a 320, 390 y 768.

### HU-1 · Ciudadano en una emergencia (prioridad máxima)
*Como vecino de Restrepo con una emergencia, quiero llamar a los bomberos con un toque desde cualquier
página del celular, para no perder segundos buscando el número.*

- **Dado** que abro cualquier página en el teléfono, **cuando** termina de cargar, **entonces** veo sin
  hacer scroll los accesos para llamar al **119** y al **123**, cada uno con un área táctil ≥ 44×44 px.
- **Dado** que bajé hasta la mitad de una página, **cuando** quiero llamar, **entonces** los accesos de
  emergencia siguen visibles y la zona fija que los contiene no ocupa más de **112 px** de alto
  (≤ 14 % de una pantalla de 800 px) y se ve en **una sola fila**.
- **Dado** que la página está cargando, **cuando** llega la fuente web, **entonces** la barra fija no cambia
  de alto (no empuja el contenido).
- **Dado** que abrí el menú, **cuando** busco las líneas, **entonces** siguen dentro del panel y los
  enlaces del panel navegan al tocarlos (comportamiento actual, no debe romperse).
- **Dado** que toco «119», **entonces** el teléfono abre el marcador con ese número (`tel:119`).
- **Dado** cualquier número de teléfono del sitio, **entonces** nunca se parte en dos líneas.

### HU-2 · Dueño de un establecimiento que busca el certificado
*Como dueño de un negocio, quiero entender desde el celular cómo se tramita el certificado de
seguridad humana y contactar a la estación, y si ya lo tengo, saber dónde descargarlo.*

- **Dado** que entro a *Certificado y ventas* en el teléfono, **cuando** carga, **entonces** veo en la
  primera pantalla el título de la página y el botón «Escribir por WhatsApp».
- **Dado** que llego al flyer del certificado, **cuando** lo veo, **entonces** se muestra completo y
  legible, ocupando al menos el 85 % del ancho del contenido (no una miniatura en una caja gris).
- **Dado** el bloque «¿Ya tienes tu certificado?», **cuando** lo veo a 320 px, **entonces** su botón cabe
  dentro de la tarjeta (el texto puede ir en dos líneas) y la página no se desplaza de lado.
- **Dado** que abro el detalle de un equipo, **cuando** aparece la ventana, **entonces** el botón cerrar
  mide ≥ 44×44 px y la acción «Cotizar por WhatsApp» se ve sin tener que adivinar que hay más contenido.
- **Dado** el aviso «Todos los equipos cumplen la normatividad colombiana vigente», **entonces** se lee
  como una frase continua, no en columnas.
- *(Condicionado a la pregunta P4)* **Dado** que ya tengo certificado, **cuando** entro a la página,
  **entonces** llego al bloque de descarga en ≤ 2 toques.

### HU-3 · Posible voluntario o donante
*Como persona interesada en ser voluntario o en donar, quiero entender rápido qué se necesita y
postularme o escribir desde el celular sin pelear con el formulario.*

- **Dado** el formulario de voluntariado o de contacto en un iPhone, **cuando** toco un campo, **entonces**
  la página no hace zoom (campos ≥ 16 px; ya se cumple y no debe romperse).
- **Dado** el formulario, **entonces** cada campo mide ≥ 44 px de alto, la casilla de consentimiento y su
  texto forman un objetivo de ≥ 44 px de alto, y el botón de envío ocupa el ancho completo en teléfono.
- **Dado** que envío el formulario, **entonces** se abre WhatsApp con el mensaje armado (flujo actual
  intacto, incluido el caso de pop-up bloqueado).
- **Dado** las bandas «Postularme ahora» / «Quiero apoyar», **entonces** el título está separado del
  párrafo, el botón ocupa el ancho completo y el teléfono de la nota no se parte.
- **Dado** los requisitos y pasos, **entonces** el texto de cuerpo se lee a ≥ 16 px.

### HU-4 · El cliente revisando la demo en su celular (y luego en PC)
*Como representante de la entidad que revisa la propuesta en su propio celular, quiero que el sitio se
vea profesional desde la primera pantalla, con el equipo real y la identidad de los bomberos, para
aprobarlo.*

- **Dado** Inicio en el teléfono, **cuando** carga, **entonces** la primera pantalla muestra: la barra de
  emergencia en una fila, la marca, el título del hero, la CTA principal y **la foto del equipo
  reconocible** (personas visibles en al menos 200 px de alto sin texto encima), según la opción de
  hero que se apruebe (P2).
- **Dado** que recorro las 11 páginas, **entonces** no aparece: scroll lateral, texto partido en
  columnas, flyers en miniatura, tiles huérfanos descuadrados, botones que se salen de su tarjeta,
  etiquetas de tarjetas por debajo de 14 px.
- **Dado** que toco botones y tarjetas, **entonces** responden al instante (`:active`), sin destello gris
  y sin quedarse en estado hover.
- **Dado** el mismo sitio en PC a 1280, 1440 y 1920, **entonces** la marca del header va en una línea, el
  nav no se solapa, el texto del hero se alinea con el resto del contenido y los títulos tienen una
  escala acorde a la pantalla.
- **Dado** que tengo activado "reducir movimiento", **entonces** no hay animaciones de entrada ni de
  hover (comportamiento actual, extendido a lo nuevo).

## 6. Requisitos no funcionales

| ID | Requisito |
|---|---|
| RNF-01 | **Sin scroll horizontal de 320 a 1920 px** en las 11 páginas: el viewport de layout es igual al ancho del dispositivo y `scrollWidth == innerWidth` (se excluye `#navMenu`, que vive fuera de pantalla a propósito). |
| RNF-02 | **Objetivos táctiles ≥ 44×44 px** (área real, puede ser mayor que lo visible) para todo control que no sea un enlace dentro de un párrafo, y ≥ 8 px de separación entre objetivos contiguos. Los enlaces inline en texto corrido quedan exentos (excepción *inline* de WCAG 2.5.8), salvo teléfonos y líneas de emergencia en listas, que sí deben medir 44 px de alto. |
| RNF-03 | **Tipografía mínima**: cuerpo y texto corrido ≥ 16 px; texto secundario de interfaz (etiquetas de tarjeta, ayudas, notas, migas, footer) ≥ 14 px; micro-etiquetas en mayúsculas con tracking (*kicker*, *badge*, `brand__place`) ≥ 12 px. Campos de formulario ≥ 16 px (evita el zoom de iOS). Nunca se desactiva el zoom (`user-scalable=no` / `maximum-scale` prohibidos). |
| RNF-04 | **Contraste WCAG 2.1 AA**: 4,5:1 texto normal, 3:1 texto grande y bordes/iconos de controles. Solo tokens de `:root`; todo texto sobre foto con velo que garantice AA. |
| RNF-05 | **Rendimiento móvil**: objetivo de `CONTEXTO-DESARROLLO.md` §7 (Lighthouse móvil Perf ≥ 90, A11y 100); **CLS < 0,1** en las páginas auditadas; LCP de Inicio ≤ 2,5 s en 4G lenta emulada; sin librerías, fuentes ni imágenes nuevas; el peso de Inicio no crece más de 10 %; se conserva el preload del LCP con `imagesrcset` idéntico al `srcset`. |
| RNF-06 | **`prefers-reduced-motion`** respetado en todo lo nuevo (sin transform/animación; contadores y reveal ya cumplen). |
| RNF-07 | **Safe areas / notch**: ningún control interactivo bajo el notch, la isla o el indicador de inicio, también en horizontal. Si se agrega un elemento fijo inferior o `viewport-fit=cover`, se compensa con `env(safe-area-inset-*)` con valor de respaldo. Alturas de pantalla completa con `svh`/`dvh`, no `100vh`. |
| RNF-08 | **Se conserva la marca**: tokens de color, Archivo/Inter, galón `--chevron-band`, cruz como marca de agua, iconos Lucide, sin emojis. |
| RNF-09 | **Robustez**: sin JS todo el contenido sigue visible; cada bloque nuevo de `main.js` va en `run(nombre, fn)`; los gotchas de `CONTEXTO-DESARROLLO.md` §7 siguen resueltos (ver `plan.md` §8). |
| RNF-10 | **Interacción táctil**: estilos `:hover` con movimiento solo bajo `@media (hover: hover) and (pointer: fine)`; feedback `:active` en controles; sin destello de tap; paridad `:hover` / `:focus-visible` intacta para teclado. |
| RNF-11 | **Portabilidad**: sin build step; clases nuevas en BEM coherente con el catálogo, portables 1:1 a plantillas Django. |
| RNF-12 | **Compatibilidad** *(propuesta, a confirmar en P9)*: Chrome Android y Safari iOS de los últimos 3 años, Samsung Internet; en PC, Chrome, Edge, Firefox y Safari actuales. |

## 7. Criterios de éxito medibles

Se miden con el mismo arnés de la auditoría (`plan.md` §9), en las 11 páginas, antes y después.

| ID | Métrica | Línea base (2026-12-06) | Meta |
|---|---|---|---|
| CE-01 | Combinaciones página × ancho (320, 360, 390, 768, 1024, 1280, 1440, 1920) con viewport de layout ≠ ancho del dispositivo o `scrollWidth > innerWidth` | 1 de 88 (certificado @320 → 340 px) | 0 de 88 |
| CE-02 | Alto de la barra fija (`#topbar`) a 320 / 360 / 390 / 768 | 167 / 167 / 121 / 167 px | ≤ 112 px en los cuatro, emergencia en una fila |
| CE-03 | CLS a 360 px, 4G lenta + CPU ×4 (Inicio, certificado, contacto, servicios) | 0,119 en certificado (Inicio 0–0,119) | < 0,1 en todas (ideal 0) |
| CE-04 | Objetivos táctiles no inline < 44×44 px a 360, por página | 13–15 (404: 2) | 0 |
| CE-05 | Texto bajo los mínimos de RNF-03 a 360 | pasos 14,7 px · ayudas 13,1 · tiles 13,1 · `small` 10,6 | 0 casos fuera de la lista de excepciones |
| CE-06 | Bloques de texto partidos en columnas | 6 (Inicio ×3, servicios, certificado, 404) | 0 (revisión de capturas 360/768/1440) |
| CE-07 | Ancho visible de los flyers verticales a 360 | ≈ 160 px | ≥ 280 px |
| CE-08 | Inicio a 360×800: alto de foto del equipo visible sin texto encima en la primera pantalla | ≈ 0 px | ≥ 200 px *(opción A de P2)* |
| CE-09 | Teléfonos partidos en dos líneas | 4 páginas | 0 |
| CE-10 | Marca del header a 1280 / 1440 / 1920 | 2 líneas | 1 línea, sin solape con el nav |
| CE-11 | LCP de Inicio (360, 4G lenta, CPU ×4, local) | 1,5–1,8 s | ≤ 2,5 s y sin regresión > 10 % |
| CE-12 | Peso codificado de Inicio a 360 tras recorrerla | ≈ 341 KB / 11 recursos | ≤ 375 KB |
| CE-13 | Checklist en teléfono real (ver `plan.md` §9.4) | no realizado | 10 de 10 en Android (y en iPhone si hay uno disponible) |
| CE-14 | Lighthouse móvil (Inicio, certificado, contacto): Perf / A11y | no medido | ≥ 90 / 100 |
| CE-15 | `?v=` de `styles.css` (y de `main.js` si se toca) igual y subido en las 11 páginas | v=3 | v=4 |
| CE-16 | Páginas más largas a 360 (Inicio / certificado) | 12,9 / 9,9 pantallas | ≤ 11 / ≤ 8,5 *(meta P1; P0 no la exige)* |

## 8. Preguntas abiertas (para el usuario)

### Decisiones del usuario (2026-12-06)

| Pregunta | Decisión |
|---|---|
| P11 — ¿P0 hoy? | **Sí**: se implementan las P0; P1/P2 siguen en Borrador. |
| P2 — Hero de Inicio en celular | **Opción A**: foto arriba en 16:10, texto debajo sobre fondo oscuro. |
| P1 — Emergencias en celular | **Barra compacta arriba** (una fila). La barra inferior (T100) no se hace por ahora. |
| P4 — Portal en la demo | Queda resuelta por la rama: el rediseño sale de `main`, donde no existe el botón «Entrar al portal» (vive en `portal-certificados`). En la demo no aparece. M4 tampoco se reproduce en `main`; T015 se aplica igual como protección. |
| Rama | Rama nueva `rediseno-mobile-first` desde `main`, en un worktree aparte para no interferir con la sesión que trabaja la spec 002 en `portal-certificados`. |

### Decisión del usuario (2026-12-07): menú hamburguesa en todos los anchos

| Pregunta | Decisión |
|---|---|
| P7 — Menú en portátiles y PC | Resuelta y ampliada: **todo el menú va en el botón hamburguesa también en PC**. La cabecera queda solo con la marca y el botón «Menú»; los 7 enlaces y «Ser voluntario» se abren en el panel lateral que ya usaba el celular. |
| Accesos nuevos en el menú | Un grupo **«Accesos»** dentro del panel, con dos enlaces: **«Descargar certificados»**, que lleva al portal (`portal-certificados-production.up.railway.app/`, donde están el ingreso de establecimientos y la consulta por cédula), y **«Panel administrativo»**, que lleva a `/gestion/`. Son URL provisionales de Railway; la spec 003 los pasa a rutas internas. |

Tareas: T050–T053 en `tasks.md`.

Siguen abiertas: P3, P5, P6, P8, P9 y P10.

| # | Pregunta | Por qué importa | Propuesta por defecto |
|---|---|---|---|
| P1 | **Emergencias en celular**: ¿barra compacta arriba (una fila, 44 px) o **barra de acciones fija abajo** (119 · 123 · WhatsApp, zona del pulgar), o ambas? | Abajo libera la parte superior y queda al alcance del pulgar, pero agrega un elemento fijo nuevo y exige safe areas. | P0: compacta arriba. Barra inferior como P1 si se aprueba. |
| P2 | **Hero de Inicio en celular**: (A) foto arriba en 16:10 y texto debajo sobre fondo oscuro, (B) foto de fondo con velo más claro arriba y texto abajo, o (C) dejarlo como está con ajustes menores. | Es lo primero que verá el cliente. A muestra al equipo completo; B conserva el look actual; C es lo más rápido. | A (recomendada). |
| P3 | ¿Se permite **ocultar o acortar en celular textos secundarios ya existentes** (p. ej. el lede largo del hero de certificado, el segundo aviso de emergencia en Inicio), o solo cambios de presentación? | Acortar reduce mucho el alto de página (CE-16), pero es una decisión editorial. | Solo presentación en P0. |
| P4 | **Portal de certificados en la demo**: el botón «Entrar al portal de certificados» apunta a `certificados.bomberosrestrepo.org`, que aún no resuelve. ¿Se deja, se oculta para la demo o se despliega antes el portal? ¿Se quiere un acceso «Descargar mi certificado» arriba en la página? | Tocar un botón que no lleva a nada en plena demo es un riesgo. | Decidir antes de la demo; en P0 solo se arregla el desborde. |
| P5 | ¿Se agrega un enlace **«Cómo llegar»** (Google Maps con las coordenadas ya publicadas en el sitio) en Contacto? | Es un dato existente, pero un enlace nuevo. | P1 si se aprueba. |
| P6 | **Condiciones de la demo**: ¿qué teléfono (Android/iPhone, modelo)? ¿Se abre en la URL de Railway? ¿Con datos móviles? ¿Quién despliega y a qué hora? | Define en qué hardware se verifica (CE-13) y el plazo para desplegar (caché de Caddy de 24 h si no se sube `?v`). | Verificar en la URL de Railway en un Android de gama media. |
| P7 | ¿Es aceptable el **menú hamburguesa en portátiles de 1024–1279 px** o se quiere el nav completo desde ~1100 px? | Cambiarlo obliga a tocar `styles.css` y `MOBILE_NAV` de `main.js` a la vez y a compactar el nav. | Dejar 1280 en P0; evaluar en P2. |
| P8 | Tarjetas de **Comunidad** en celular: ¿carrusel horizontal deslizable o lista compacta (imagen a la izquierda)? | Reduce ~900 px de alto en Inicio. | Lista compacta (no esconde contenido tras un gesto). |
| P9 | ¿Navegadores y dispositivos mínimos (RNF-12)? | Define si se puede usar `svh`/`dvh`, `:has()`, `text-wrap`. | La propuesta de RNF-12. |
| P10 | *(Fuera de alcance, detectado en la auditoría)* `certificado-y-ventas.html` aún usa los flyers `importancia-del-botiquin-flayer` e `importancia-del-extintor-flayer`, que `CONTEXTO-DESARROLLO.md` §4 marca como reemplazados y "sin uso". ¿Se cambian? | Coherencia de contenido. | Registrar; no se toca en esta spec. |
| P11 | ¿Se aprueban las tareas **P0** para implementarlas hoy aunque el resto de la spec siga en Borrador? | La demo es mañana. | Sí, si el usuario está de acuerdo. |

## 9. Referencias

- Auditoría: `C:\Users\ardil\AppData\Local\Temp\claude\s\820969312040\scratchpad\audit\` —
  capturas `{página}__{ancho}x{alto}__fold.png` / `__full.jpg`, `index__390x844__menu-abierto.png`,
  `{página}__{ancho}__modal.png`, `metrics.json`, `resumen-metricas.txt`, arnés en `_arnes/`.
- Reglas del proyecto: `CONTEXTO-DESARROLLO.md` §3 (tokens), §7 (reglas no negociables), §8 (despliegue).
- Guías: skills locales `responsive-design`, `mobile-native`, `ui-ux-pro-max` (ver `plan.md` §11).
