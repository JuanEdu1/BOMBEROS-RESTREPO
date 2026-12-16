# 03 · Sitio web (`web/`)

> Corte: 6 de diciembre de 2026. Verificado contra los 11 HTML, `assets/css/styles.css` (981 líneas),
> `assets/js/main.js` (354 líneas), `robots.txt` y `sitemap.xml`. La versión de `main` y la de
> `portal-certificados` solo difieren en el bloque `#descargar` de `certificado-y-ventas.html`.

## Resumen técnico

- HTML, CSS y JavaScript vanilla. **Sin build step, sin dependencias, sin npm.**
- Toda la media viene de Cloudinary por URL absoluta. **No existe `assets/img/`.**
- Idioma `es-CO`. Un solo `h1` por página.
- CSS y JS se enlazan con versión: `assets/css/styles.css?v=3` y `assets/js/main.js?v=3` en todas las
  páginas (la 404 solo carga el CSS). Al tocarlos hay que subir el número (ver [05](05-despliegue-y-operacion.md#cache-busting)).
- Los enlaces internos son relativos (`servicios.html`), salvo en `404.html`, que usa rutas absolutas
  (`/assets/...`, `/contacto.html`) porque se sirve en cualquier profundidad de URL.

### Correr en local

```bash
cd web
python -m http.server 5500
# abrir http://127.0.0.1:5500/
```

Usar `python` (3.13), no `py` (ver [10](10-gotchas-tecnicos.md)). Este servidor no reproduce las
cabeceras ni la 404 de Caddy; para eso ver [05](05-despliegue-y-operacion.md#verificación-local).

## Mapa de páginas

| Página | `h1` | Propósito | Secciones y anclas | Datos estructurados | Robots |
|---|---|---|---|---|---|
| `index.html` (Inicio) | Voluntarios al servicio de Restrepo | Confianza y orientación: emergencias, voluntariado, donación, certificados. | Hero (`#inicio`) → cifras → servicios (`#servicios`, 6 tiles + pie a certificados) → quiénes somos (`#quienes-somos`) → video (`#video`) → banda voluntariado (`#voluntariado`) → comunidad (`#comunidad`) → prevención (`#prevencion`) → banda donaciones → ubicación y contacto con mapa (`#contacto`) | Organización | `noindex, follow` (temporal) |
| `quienes-somos.html` | Vecinos que se preparan para cuidar a sus vecinos | Legitimidad institucional. | `#mision`, `#vision`, `#lema`, `#naturaleza` (3 tiles), `#principios` (Honor, Abnegación, Disciplina), `#financiacion` (3 tiles), `#equipo`, banda voluntariado | Organización | `noindex, follow` (temporal) |
| `servicios.html` | Servicios al servicio de la vida y la comunidad | Qué hace la entidad en emergencias y prevención. | 9 tiles de servicios operativos, banda «En una emergencia, cada segundo cuenta», banda de capacitación | Organización | `noindex, follow` (temporal) |
| `certificado-y-ventas.html` (menú: «Certificados») | Certificado de seguridad humana y venta de equipos | Servicios de pago que sostienen a la entidad. | `#certificado` (qué es, Ley 1575 art. 42), `#verificacion` (qué se revisa), `#tramite` (4 pasos), `#descargar` (solo en la rama `portal-certificados`), `#ventas` (8 tiles), `#transparencia`, banda final | Organización + `Service` | `noindex, follow` (temporal) |
| `prevencion.html` | Consejos que salvan vidas | Educación en prevención del riesgo. | 6 consejos, 2 flyers destacados (extintor, botiquín), `#campanas` (galería de 6 flyers), `#faq` (4 preguntas en `<details>`), banda de charlas | Organización + `FAQPage` (4 preguntas) | `noindex, follow` (temporal) |
| `comunidad.html` | Presentes en la vida de Restrepo | Actividades y galería. | 4 tarjetas de actividades, galería (las imágenes abren en pestaña nueva; no hay lightbox), banda voluntariado | Organización | `noindex, follow` (temporal) |
| `voluntariado.html` | Conviértete en bombero voluntario de Restrepo | Conversión principal: postulación. | Por qué ser voluntario, requisitos (borrador), `#proceso` (4 pasos), `#formulario` | Organización | `noindex, follow` (temporal) |
| `donaciones.html` | Apoya a tus bomberos | Donaciones económicas, en especie y voluntariado. | Por qué importa, en qué se invierte, 3 tiles de formas de apoyar, canales (WhatsApp, correo, estación) con la identificación de la entidad (`copybox`), banda final | Organización | `noindex, follow` (temporal) |
| `contacto.html` | Hablemos: estamos cerca de ti | Canales de contacto, separados del canal de emergencia. | Aviso «¿Es una emergencia?», datos y redes, formulario, mapa | Organización | `noindex, follow` (temporal) |
| `politica-de-datos.html` | Política de tratamiento de datos personales | Aviso de la Ley 1581 de 2012. Texto modelo pendiente de revisión legal. | 7 apartados numerados | Organización | `noindex` (permanente) |
| `404.html` | No encontramos esta página | Error con identidad visual y líneas de emergencia. | Botones a Inicio y Contacto | Ninguno | `noindex` (permanente) |

«Organización» es un bloque JSON-LD con `@type` `["NGO", "FireStation", "LocalBusiness"]`, **idéntico
en las 10 páginas** que lo llevan (verificado comparando el contenido): nombre, `legalName`,
`alternateName`, `taxID`, URL, logo, imagen, descripción, lema (`slogan`), `foundingDate`, teléfono,
correo, dirección, coordenadas (`geo`), `hasMap`, redes (`sameAs`) y `areaServed`.

### Elementos comunes (chrome)

Se repiten en las 10 páginas de contenido (no en la 404):

- **Skip link** «Saltar al contenido principal» → `#main`.
- **Topbar** (`#topbar`, `position: sticky`): agrupa la barra de emergencias y la cabecera.
  - **Barra de emergencias**: 119 Bomberos · 123 Emergencias · estación 310 399 7890, cada uno con
    `tel:` y `aria-label`.
  - **Cabecera** (`#site-header`): logo + «Bomberos Voluntarios / Restrepo · Meta» y navegación.
- **Navegación (7 ítems + CTA):** Inicio · Quiénes somos · Servicios · Certificados · Prevención ·
  Comunidad · Contacto + botón «Ser voluntario». La página activa lleva `aria-current="page"`.
  Voluntariado, Donaciones y Política de datos se enlazan desde el pie.
- **Menú hamburguesa en todos los anchos** (desde el 7-dic-2026): la cabecera solo tiene la marca y el
  botón «Menú». El panel lateral lleva los 7 enlaces, «Ser voluntario», el grupo **«Accesos»**
  (Descargar certificados → portal de Railway; Panel administrativo → `/gestion/`) y las líneas
  119/123, porque al abrirse cubre la barra superior.
- **Pie (4 columnas):** identidad y lema / navegación / contacto (dirección, teléfono, correo,
  emergencias, política de datos) / redes y CTA. Franja legal:
  `© <año> Cuerpo de Bomberos Voluntarios Restrepo Meta · NIT 822006554-8` (el año lo pone `main.js`).

## Sistema de diseño

La fuente de verdad es el bloque `:root` de `assets/css/styles.css` (líneas 7–68). La paleta sale del logo
oficial. No se usan valores HEX crudos en los componentes, salvo blancos y transparencias puntuales.

### Color

| Token | Valor | Uso |
|---|---|---|
| `--color-primary` | `#E71118` | Rojo bomberil del logo. Botón primario, barra de emergencias. |
| `--color-primary-hover` | `#B00D12` | Hover y enlaces rojos sobre blanco (contraste 7,21:1). |
| `--color-primary-contrast` | `#FFFFFF` | Texto sobre rojo. |
| `--color-secondary` | `#327D44` | Verde de los cerros. Botón secundario, checks. |
| `--color-secondary-hover` | `#2A6B3A` | Hover del secundario. |
| `--color-accent` | `#F2A900` | Dorado del laurel. Solo acento sobre fondos oscuros. |
| `--color-accent-deep` | `#9A6900` | Dorado oscurecido para iconos y texto sobre crema. |
| `--color-emergency` | `var(--color-primary)` | Alias para la barra de emergencias. |
| `--color-bg` | `#FFFFFF` | Fondo. |
| `--color-surface` | `#F5F6F7` | Secciones alternas, tarjetas. |
| `--color-surface-2` | `#ECEEF0` | Superficie elevada, inputs. |
| `--color-border` | `#D9DCE0` | Bordes. |
| `--color-border-strong` | `#CDD2D8` | Borde de tarjeta en hover. |
| `--color-tint-red` / `--color-tint-red-border` | `#FCE7E8` / `#F6C9CB` | Fondos y bordes de iconos y avisos rojos. |
| `--color-tint-gold` | `#FDF1D6` | Fondo de iconos dorados. |
| `--color-text` | `#1A1A1A` | Texto principal (17,4:1). |
| `--color-text-muted` | `#4A4F55` | Texto secundario (8,27:1). |
| `--color-ink` | `#15171A` | Bandas oscuras (pie). |
| `--color-navy` | `#1B2A4A` | Azul de los uniformes: banner de páginas internas, skip link. |
| `--color-focus` | `var(--color-navy)` | Anillo de foco. Nunca rojo. |
| `--color-error` | `#B00020` | Validación de formularios (distinto del rojo de marca). |

**Motivo de marca:** galón o chevron rojo-dorado en diagonal (`--chevron-period: 18px`,
`--chevron-band`), usado en el hero, el banner de páginas internas y divisores. La cruz de Malta del
logo aparece como marca de agua decorativa (`aria-hidden`).

No hay modo oscuro. Los tokens `--color-success`, `--color-warning`, `--z-dropdown`, `--z-toast` y
`--icon-*` del plan **no existen** en el CSS.

### Tipografía

- Títulos: **Archivo** (`--font-head`), peso 800 en `h1`–`h4`, tracking ligeramente negativo.
- Cuerpo: **Inter** (`--font-body`), 16 px, `line-height` 1,6.
- Se cargan desde Google Fonts: Archivo 500–900 e Inter 400–700, con `display=swap`, de forma no
  bloqueante (`media="print"` + `onload`, con `<noscript>` de respaldo). La 404 las carga de forma normal.
- *Kickers*: mayúsculas, tracking 0,14 em, con una raya roja delante (`.kicker`).
- `h2` fluido: `clamp(1.35rem, 1rem + 1.4vw, 1.7rem)`.

`CONTEXTO-DESARROLLO.md` §3 dice Archivo 600–800 e Inter 400/500/600; el código pide más pesos.

### Espaciado, radios, sombras, capas y movimiento

| Grupo | Tokens |
|---|---|
| Espaciado (4/8) | `--space-1` 4 · `-2` 8 · `-3` 12 · `-4` 16 · `-5` 24 · `-6` 32 · `-7` 48 · `-8` 64 · `-9` 96 px. Desde 1024 px se compactan: `-7` 40, `-8` 52, `-9` 72. |
| Radios | `--radius-sm` 4 · `md` 8 · `lg` 12 · `xl` 16 · `2xl` 24 · `pill` 999 px. |
| Sombras | `--shadow-1`, `--shadow-2`, `--shadow-3`. |
| Contenedor | `--container-xl: 1140px`; `--gutter` 16 px (32 px desde 1024 px); `--header-h: 72px`. |
| Capas | `--z-sticky: 20`, `--z-overlay: 40`, `--z-modal: 100`. La topbar usa `--z-overlay` a propósito ([10](10-gotchas-tecnicos.md)). |
| Movimiento | `--ease-out: cubic-bezier(.16,1,.3,1)`, `--ease-in`, `--dur-fast` 150 ms, `--dur-base` 220 ms, `--dur-slow` 300 ms. Aparición al hacer scroll: 0,5 s. |

### Responsive

Mobile-first. Puntos de corte presentes en el CSS: 560, 600, 640, 700, 768, 860, 900, 960, 980 y 1024 px.
El menú es hamburguesa en todos los anchos: `MOBILE_NAV = 'all'` en `main.js` y el bloque del panel
en `styles.css` sin media query. Si vuelve un menú horizontal en PC, hay que poner la misma media query
en los dos sitios. Los grids usan
`minmax(0, 1fr)` para que una palabra larga no desborde la columna. Un bloque final
«COMPACTO EN MÓVIL» (≤599 px) ajusta tiles, ventana de detalle y botones.

## Componentes CSS

Catálogo real del CSS (los nombres siguen el catálogo del plan donde existe equivalente):

| Componente | Variantes | Notas |
|---|---|---|
| `.topbar` | — | Sticky; contiene barra de emergencias y cabecera. |
| `.emergency-bar` | — | Fondo rojo; enlaces de al menos 44 px de alto. |
| `.site-header`, `.brand`, `.nav` | `.is-scrolled` (sombra), `[data-open]` | Sin `backdrop-filter`, `filter` ni `transform` (ver [10](10-gotchas-tecnicos.md)). |
| `.btn` | `--primary`, `--secondary`, `--ghost-light`, `--on-red`, `--lg`, `--block` | Hover `translateY(-1px)` solo en dispositivos con hover. |
| `.hero` | — | Foto del equipo con doble overlay y chevrons; la imagen es el LCP. |
| `.page-hero` | — | Banner navy de las páginas internas, sin foto (se quitó en el commit `5982b8f`). |
| `.breadcrumbs` | — | En todas las páginas internas. |
| `.stats` / `.stat` | `.stat__num--text` | Cifras: 2003, años de servicio, 100 % voluntarios, 24/7. |
| `.tile` + `.tile__detail` | `.grid--tiles`, `.grid--tiles--4`, `.tile__icon--accent` | 35 botones compactos (Inicio 6, Servicios 9, Certificados 8, Donaciones 3, Quiénes somos 9) que abren la ventana de detalle. |
| `.modal` | `.modal-points`, `.modal-figure`, `.modal__cta` | `<dialog>` creado por `main.js`. |
| `.card` | `--tip`, `--post` | Consejos de prevención y actividades. |
| `.split`, `.framed` | `.split--video` | Imagen + texto; `.framed` crea su propio contexto de apilamiento. |
| `.video-frame`, `.video__play` | — | Video vertical 9:16 de Inicio. |
| `.cta-band` | `--volunteer` (roja), `--support` (clara) | Una sola acción principal por banda. |
| `.contact`, `.social-link` | — | Datos, redes y mapa. |
| `.site-footer` | — | 4 columnas que se apilan. |
| `.form`, `.field`, `.form-success` | `.field--check`, `.form__row--2`, `.is-sent` | Formularios de 1 columna en móvil. |
| `.steps` / `.step-card` | — | Pasos del trámite y del voluntariado. |
| `.checklist`, `.feature-list` | `.checklist--2` | Listas con viñeta propia. |
| `.gallery-grid`, `.gallery-item` | — | Galería de comunidad y campañas. |
| `.faq` | — | `<details>`/`<summary>` con «+» propio. |
| `.info-card`, `.alert-emergency`, `.copybox`, `.badge`, `.quote`, `.prose` | `.badge--inst`, `.badge--comm` | Bloques de apoyo. |
| `.reveal` | `.is-visible` | Aparición al hacer scroll. |

`.card--service` y `.grid--services` se retiraron en el commit `9747ebd` (reemplazados por tiles).

## Comportamiento JavaScript (`assets/js/main.js`)

Un IIFE sin dependencias. Cada bloque va dentro de `run(nombre, fn)`, que lo envuelve en `try/catch`: un
fallo aislado no puede dejar invisible el contenido (`.js .reveal` arranca con `opacity: 0`). La clase
`.js` la añade un `<script>` en línea en el `<head>` antes de pintar.

| Bloque | Qué hace |
|---|---|
| `fechas` | Escribe el año en `#year` y recalcula los elementos con `data-years-since="2003"` (y su `data-count` si es un contador). El HTML trae el valor de respaldo. |
| `topbar` | Mide la altura de la topbar y la guarda en `--topbar-h` (para el `scroll-padding-top` de las anclas). Se recalcula en `load`, `resize` y cuando cargan las fuentes. |
| `navbar-scroll` | Añade `.is-scrolled` a la cabecera tras 24 px de scroll (listener pasivo + `requestAnimationFrame`). |
| `menu` | Menú móvil accesible: `aria-expanded`, foco al primer enlace al abrir, trampa de foco con Tab, cierre con Esc, con el scrim o al pulsar un enlace, bloqueo del scroll del body, devolución del foco al cerrar y reinicio al pasar a escritorio. |
| `reveal` | `IntersectionObserver` (umbral 0,12) que añade `.is-visible` una sola vez; respeta `data-reveal-delay`. Con `prefers-reduced-motion` o sin soporte, muestra todo de inmediato. |
| `contadores` | Anima `.stat__num[data-count]` en 1,1 s con easing cúbico. El `0` se escribe **al arrancar** la animación, nunca antes. `data-plain="true"` y movimiento reducido muestran el valor final. |
| `video` | Botón de reproducir sobre el video de Inicio; se oculta en el evento `play` y reaparece en `pause` y `ended` o si `play()` es rechazado. |
| `tiles` | Crea un único `<dialog class="modal">`. Al pulsar un tile copia su icono, título y un **clon** de `.tile__detail`. Cierra con la X, clic en el fondo o Esc. Sin soporte de `<dialog>` añade `.no-dialog` y el detalle se ve en línea. |
| `formularios` | Para cada `form[data-whatsapp]`: arma el mensaje y abre WhatsApp (detalle abajo). |

### Formularios hacia WhatsApp

Atributos del formulario: `data-whatsapp` (número, `573103997890`), `data-asunto` (primera línea del
mensaje) y `data-success` (id del bloque de éxito).

| Formulario | Página | Campos |
|---|---|---|
| Voluntariado (`data-asunto="Inscripción de voluntario"`) | `voluntariado.html#formulario` | Nombre*, documento*, fecha de nacimiento*, teléfono*, correo*, dirección o barrio, ocupación, disponibilidad (fines de semana / entre semana / tiempo completo / por definir), motivación*, experiencia previa, autorización de datos* |
| Contacto (`id="form-contacto"`, `data-asunto="Mensaje de contacto"`) | `contacto.html` | Nombre*, correo*, teléfono, asunto (Información / Certificado o compra de equipos / Voluntariado / Donaciones / Prevención / Otro), mensaje*, autorización de datos* |

`*` = obligatorio (`required` en el HTML).

Reglas del envío:

1. Cada línea es «etiqueta: valor», tomando el texto del `<label>`. Los campos vacíos se omiten.
2. La casilla de autorización se incluye como «…: Sí», como evidencia del consentimiento (Ley 1581 de
   2012).
3. El texto se corta a 1500 caracteres para no exceder la URL de `wa.me`.
4. Se llama `window.open(url, '_blank')` **sin** el token `noopener` y se anula `win.opener` a mano
   (con `noopener`, `window.open` devuelve `null` siempre).
5. Si la ventana no se abre de verdad, se navega a WhatsApp en la misma pestaña en vez de fingir el envío.
6. Si se abrió, se oculta el formulario (`.is-sent`) y se muestra y enfoca el bloque de éxito.

No hay validación propia más allá de la del navegador, ni anti-spam, ni registro en servidor.

## Accesibilidad

Verificado en el código:

- Skip link, landmarks (`header`, `nav`, `main#main`, `footer`), un solo `h1`, títulos del pie como `h3`.
- Foco visible global: `outline: 3px solid var(--color-focus); outline-offset: 2px`, con paridad entre
  `:hover` y `:focus-visible` en los componentes interactivos.
- Iconos SVG decorativos con `aria-hidden`; botones solo-icono con `aria-label`; tiles con
  `aria-haspopup="dialog"` y el título dentro de un `h3`.
- Objetivos táctiles de al menos 44 px (barra de emergencias, toggle, cierre del menú, redes).
- `prefers-reduced-motion`: desactiva animaciones, contadores, transformaciones de hover y escalados.
- Los `transform` de hover van dentro de `@media (hover: hover)` para que no se queden pegados en táctil.
- El panel móvil cerrado lleva `visibility: hidden` para que no reciba foco con Tab.

Pendiente: subtítulos o transcripción del video (WCAG 1.2.2, no se cumple hoy).

## Rendimiento y media

- Imagen del hero con `fetchpriority="high"` y un `<link rel="preload">` cuyo `imagesrcset` y
  `imagesizes` **replican** los del `<img>` (si no, se descarga dos veces).
- Resto de imágenes con `loading="lazy"`, `decoding="async"` y `width`/`height` para evitar saltos.
- Video con `preload="none"`, póster de Cloudinary y reproducción al pulsar.
- `preconnect` a `res.cloudinary.com` y a Google Fonts.
- JS con `defer`. Objetivo declarado en `CONTEXTO-DESARROLLO.md`: Lighthouse móvil ≥ 90 en rendimiento y
  100 en accesibilidad. No hay mediciones guardadas en el repo: **Por confirmar**.

Patrones de URL e inventario de medios en [06](06-medios-cloudinary.md).

## SEO

- `<title>` y `description` únicos por página. `canonical` y `og:url` apuntan a
  `https://bomberosrestrepo.org/...` (41 referencias absolutas en `web/`).
- Open Graph y Twitter (`summary_large_image`). La imagen es `foto-grupal` recortada a 1200×630 por
  Cloudinary, salvo en Certificado y ventas (`flyer-certificado-seguridad-humana`).
- JSON-LD: Organización en 10 páginas, `Service` en Certificado y ventas, `FAQPage` en Prevención.
- `sitemap.xml`: las 9 páginas públicas con `lastmod` 2026-08-02. Usa URLs con `.html`.
- `robots.txt`: **hoy bloquea todo** (`Disallow: /`) y tiene la línea `Sitemap:` comentada. Es parte
  del bloqueo de indexación temporal ([05](05-despliegue-y-operacion.md#bloqueo-de-indexación-temporal)).
- Favicon y `apple-touch-icon` desde Cloudinary (`loogo-bomberos-sin-fondo`); Caddy redirige
  `/favicon.ico` a la misma imagen.

## Cómo hacer cambios frecuentes

**Cambiar algo de la cabecera, el menú, el pie o el JSON-LD.** Está repetido en cada página: hay que
editar las 10 páginas de contenido (y revisar la 404). Buscar el texto en `web/*.html` antes de dar el
cambio por hecho.

**Añadir una página nueva.**

1. Copiar una página interna parecida (por ejemplo `servicios.html`) para heredar `<head>`, topbar,
   menú, pie y JSON-LD.
2. Ajustar `title`, `description`, `canonical`, `og:*`, el `h1`, las migas y el `aria-current`.
3. Añadir el enlace en el menú o en el pie de **todas** las páginas.
4. Añadirla a `sitemap.xml`.
5. Mientras exista el bloqueo temporal, ejecutar `python scripts/noindex_temporal.py poner` (añade el
   `noindex` a las páginas que no lo tengan) y comprobar con `estado`.
6. No usar `scripts/build_pages.mjs`: está obsoleto (ver [09](09-pendientes-y-riesgos.md)).

**Tocar `styles.css` o `main.js`.** Subir `?v=N` en todas las páginas que lo cargan (las 11 para el CSS,
10 para el JS).

**Volver a un menú horizontal en PC.** Envolver el bloque del panel de `styles.css` en su media query,
añadir el estilo horizontal para el resto y poner la misma media query en `MOBILE_NAV` de `main.js`.

## Diferencias con `CONTEXTO-DESARROLLO.md` y el plan

- `CONTEXTO-DESARROLLO.md` §1 describe `main.js` como «navbar, menú móvil, contadores, reveal, video,
  formularios»: falta el bloque `tiles` (ventana de detalle), añadido después de esa actualización.
- `CONTEXTO-DESARROLLO.md` §3 indica pesos de fuente menores que los que carga el HTML.
- El plan pedía **lightbox** accesible en la galería; las imágenes de la galería abren en una pestaña nueva.
- El plan pedía **AOS**; se usa un `IntersectionObserver` propio.
- El plan pedía páginas `/gracias/`; el éxito se muestra en la misma página.
- El plan fijaba `--container-xl: 1200px`; el código usa 1140 px.
