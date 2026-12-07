# Contexto de Desarrollo — Sitio web Bomberos Restrepo

> Documento **operativo** para construir la web. Complementa a `PLAN-DE-ACCION.md` (estrategia).
> Aquí está lo que se necesita para escribir código: marca, tokens, URLs de media reales,
> contenido confirmado y decisiones de implementación.
>
> Última actualización: **6 de diciembre de 2026** (rediseño mobile-first, spec
> `specs/001-rediseno-mobile-first/`: barra de emergencia en una fila, hero de Inicio con la foto
> arriba en teléfono, objetivos táctiles de 44px y capa táctil). Anterior: 2 de agosto de 2026
> (datos legales, misión/visión oficiales, flyers nuevos y página de certificado/ventas).
>
> Documentación consolidada del proyecto: `docs/`. Specs (SDD): `specs/`.

---

## 1. Qué se está construyendo

**Fase actual:** sitio estático completo del **Cuerpo de Bomberos Voluntarios Restrepo Meta** (Colombia).

- **Entrega:** `web/` (HTML + CSS + JS vanilla), sin build step, listo para abrir en navegador.
- **Portabilidad:** la estructura mapea 1:1 a plantillas Django de la Fase 1 (`base.html` + partials). Los nombres de componentes siguen el catálogo oficial (§5-A del plan): `emergency-bar`, `site-header`, `hero`, `btn`, `card`, `cta-band`, `stats-block`, `site-footer`.
- **Objetivo de conversión:** CTA primaria global → **"Ser voluntario"**. Donaciones y certificados se promueven por banda/footer/nav.

### Estructura de archivos
```
web/
├── index.html                  # Inicio
├── quienes-somos.html          # Misión, visión, principios, financiación, equipo
├── servicios.html              # 9 servicios operativos
├── certificado-y-ventas.html   # Certificado Ley 1575 + venta/recarga de equipos
├── prevencion.html             # Consejos + flyers + campañas + FAQ
├── comunidad.html              # Actividades + galería
├── voluntariado.html           # Requisitos, proceso y formulario
├── donaciones.html             # Por qué, en qué se invierte, canales
├── contacto.html               # Datos, formulario y mapa
├── politica-de-datos.html      # Ley 1581/2012 (noindex)
├── 404.html                    # Error con identidad + líneas de emergencia
├── robots.txt · sitemap.xml
└── assets/
    ├── css/styles.css          # Tokens + base + componentes + secciones
    └── js/main.js              # Navbar, menú móvil, contadores, reveal, video, formularios
```
No existe `assets/img/`: **toda la media viene de Cloudinary** por URL.

---

## 2. Marca y dirección visual

**Logo:** escudo cruz de Malta roja con escena del paisaje de Restrepo (cerros verdes, río, sol con rostro, cruz en cerro, casco bomberil rojo, laurel dorado, hidrante, hacha/escalera) y banda "2003". Texto "BOMBEROS" arriba / "RESTREPO" abajo.

**Dirección elegida:** **institucional cívico-moderno** con **hero editorial** (foto real del equipo). Confianza + cercanía; rojo aplicado con disciplina como elemento estructural.

**Detalles distintivos (anti-"AI slop"), anclados al contexto bomberil:**
- **Galón / chevron** rojo-dorado en diagonal (cinta reflectiva tipo *battenburg*) como acento de secciones y divisores. Periodo tokenizado en `--chevron-period`.
- **Cruz de Malta** del logo como motivo gráfico sutil (marca de agua del footer, `aria-hidden`).
- **Tipografía Archivo 800** en displays con tracking ajustado y *kickers* en mayúscula.
- **Año 2003 → años de servicio** como cifra-ancla real, calculada en runtime (ver §7).

---

## 3. Tokens (FUENTE DE VERDAD — del logo oficial)

> Copiar verbatim en `:root`. No usar HEX crudos en componentes.

| Token | Valor | Uso |
|---|---|---|
| `--color-primary` | `#E71118` | Rojo bomberil. Botón primario, barra emergencia. |
| `--color-primary-hover` | `#B00D12` | Hover/active + enlaces rojos sobre blanco (AA 7.21:1). |
| `--color-secondary` | `#327D44` | Verde de los cerros. Botón secundario, checks. |
| `--color-secondary-hover` | `#2A6B3A` | Hover secundario. |
| `--color-accent` | `#F2A900` | Dorado del laurel. SOLO acento/destacados sobre fondo oscuro. |
| `--color-accent-deep` | `#9A6900` | Dorado oscurecido: iconos/texto sobre crema (AA). |
| `--color-bg` | `#FFFFFF` | Fondo. |
| `--color-surface` | `#F5F6F7` | Tarjetas, secciones alternas. |
| `--color-surface-2` | `#ECEEF0` | Superficie elevada / inputs. |
| `--color-border` | `#D9DCE0` | Bordes. |
| `--color-border-strong` | `#CDD2D8` | Borde de tarjeta en hover. |
| `--color-tint-red` | `#FCE7E8` | Fondo suave de iconos y avisos rojos. |
| `--color-tint-red-border` | `#F6C9CB` | Borde de esos avisos. |
| `--color-tint-gold` | `#FDF1D6` | Fondo suave de iconos dorados. |
| `--color-text` | `#1A1A1A` | Texto principal (17.4:1). |
| `--color-text-muted` | `#4A4F55` | Secundario/captions (8.27:1). |
| `--color-ink` | `#15171A` | Bandas oscuras (footer). |
| `--color-navy` | `#1B2A4A` | Navy de los uniformes (page-hero, foco). |
| `--color-focus` | `var(--color-navy)` | Anillo de foco (NO rojo). |
| `--color-error` | `#B00020` | Validación de formularios (distinto del rojo de marca). |

- **Fuentes:** display `Archivo` (600–800), cuerpo `Inter` (400/500/600). `font-display: swap`.
- **Espaciado:** escala 4/8 (`--space-1..9`), **recomprimida en ≥1024px** (`--space-7/8/9` bajan a 40/52/72). **Radios:** sm4/md8/lg12/xl16/2xl24/pill999.
- **Motion:** `--ease-out: cubic-bezier(.16,1,.3,1)`; `--dur-fast150 / base220 / slow300`. Reveal de scroll ≤500ms.
- **Contenedor:** `--container-xl: 1140px`. Gutter 16px móvil / 32px ≥1024.
- **Z-index:** `--z-sticky:20`, `--z-overlay:40`, `--z-modal:100`. ⚠ `.topbar` usa `--z-overlay` (ver §7).
- **Regla crítica:** nunca informar solo por color. Éxito/alerta/error = icono SVG + texto.
- **No hay modo oscuro** en esta fase (el preview de `design/paleta-de-colores.html` no se portó).

---

## 4. Media real (Cloudinary — `cloud_name: dxpt1bcki`)

Todo el material institucional está en Cloudinary (`bomberos-restrepo/`), entregado con `f_auto,q_auto`.
Patrón imagen: `https://res.cloudinary.com/dxpt1bcki/image/upload/f_auto,q_auto,w_{W}/v1/bomberos-restrepo/{slug}`
Patrón video: `https://res.cloudinary.com/dxpt1bcki/video/upload/f_auto,q_auto/v1/bomberos-restrepo/{slug}`
Póster de video: mismo patrón `video/upload/…,so_{seg}/…{slug}.jpg`

### Institucional

| Slug (`bomberos-restrepo/…`) | Tipo | Uso |
|---|---|---|
| `foto-grupal` | img | **Hero** de Inicio + teaser equipo + `og:image` global. |
| `loogo-bomberos-sin-fondo` | img | Logo navbar/footer/favicon (doble "o" en el slug, es correcto). |
| `logo-bomberos` | img | Logo con fondo blanco. Usado en `logo` del JSON-LD. |
| `logo-bomberos-hd` | img | Logo en alta resolución (reserva; aún sin uso en la web). |
| `23-anos-de-bomberos` | img | Quiénes somos, voluntariado, donaciones, comunidad. |
| `acompanamiento-primera-carrera-de-la-mujer-mujer` | img | Comunidad. |
| `acompanamiento-entrega-de-vehiculos-acompanamiento-grupal` | img | ⚠ marca de agua "Alcalde". Sin uso actual. |
| `acompanamiento-entrega-de-vehiculos-acompanamiento` | img | ⚠ marca de agua. Sin uso actual. |
| `importancia-del-extintor-flayer` | img | Flyer viejo, **reemplazado**. Sin uso. |
| `importancia-del-botiquin-flayer` | img | Flyer viejo, **reemplazado**. Sin uso. |
| `campana-certificado-bomberil` | video (5 MB) | **Sección video** de Inicio. `preload="none"` + póster. |
| `actividad-personas-con-discapacidad-en-bomberos` | video (25 MB) | Póster en tarjetas de comunidad. |
| `celebracion-23-anos-de-bomberos` | video (66 MB) | Póster en galería de comunidad. |

### Flyers (entregados en julio de 2026)

| Slug | Uso |
|---|---|
| `flyer-extintor-al-dia` | prevención — bloque destacado (reemplaza el flyer viejo) |
| `flyer-botiquin-tabla-fel` | prevención — bloque destacado (reemplaza el flyer viejo) |
| `flyer-incendios-forestales` | prevención — galería de campañas |
| `flyer-golpes-de-calor` | prevención — galería de campañas |
| `flyer-accidentes-de-transito-choque` | prevención — galería de campañas |
| `flyer-seguridad-escolar` | prevención — galería de campañas |
| `flyer-matpel-cuartos-de-aseo` | prevención — galería de campañas |
| `flyer-accidentes-de-transito-fotos` | prevención — galería de campañas |
| `flyer-certificado-seguridad-humana` | certificado-y-ventas — hero de sección + `og:image` |
| `flyer-venta-recarga-extintores` | certificado-y-ventas — transparencia |
| `flyer-certificado-prevencion` | sin uso (confirma la dirección de la estación) |
| `flyer-visita-tecnica` | sin uso (checklist de inspección, ya transcrito a texto) |
| `flyer-servicios-disponibles` | sin uso (listado de ventas, ya transcrito a texto) |

⚠ Los flyers publicados muestran **310 399 7890** (correcto) salvo el de MatPel, que muestra
**310 575 0493 / 320 834 0595** — números no verificados, no se publican como texto en la web.

**Reglas media:** hero `fetchpriority="high"` con `imagesrcset` en el `<link rel=preload>` **igual** al `srcset` del `<img>` (si no, se descarga dos veces); resto `loading="lazy"` + `width/height` (CLS<0.1). Videos `preload="none"`, click-to-play con póster. Hero overlay doble para AA.

**Subir media nueva:** copiar a `Contenido/` con nombre descriptivo (el script *slugifica* el nombre del archivo) y ejecutar `python scripts/subir_a_cloudinary.py imagen|video` con `python` (3.13), **no** con `py`. `cloudinary-urls.json` acumula resultados y ya no se pisa con entradas fallidas. `Contenido/` y `Conten_nuevo/` están en `.gitignore` y `.dockerignore`.

---

## 5. Contenido confirmado (datos reales)

### Identidad y contacto — FUENTE DE VERDAD

- **Nombre legal:** Cuerpo de Bomberos Voluntarios Restrepo Meta.
- **Nombre de uso:** Cuerpo de Bomberos Voluntarios de Restrepo.
- **NIT:** **822006554-8**.
- **Naturaleza:** entidad sin ánimo de lucro, conformada por voluntarios. **Fundación:** 2003.
- **Dirección:** **Calle 10 #2A, barrio La Plazuela**, Restrepo, Meta. (Confirmada por el flyer del certificado; reemplaza la anterior "Cl. 10 #250 a 2-56".)
- **Teléfono / WhatsApp:** **310 399 7890** → `tel:+573103997890` · `https://wa.me/573103997890`.
- **Correo:** **bomberosrestrepo@hotmail.es**.
- **Emergencias (siempre visibles):** **119** Bomberos · **123** Emergencias.
- **Redes:** Facebook `bomberos.restrepometa` · Instagram `@bomberosrestrepometa`.
- **Coordenadas:** 4.256225, -73.571052 (verificadas contra el iframe de Google Maps).
- **Lema:** *"Estuviésemos muertos si solo sirviéramos a nosotros mismos, pero vivimos para servir a los demás"*.
- **Cifras (stats):** `2003` fundación · años de servicio (calculados) · `100%` voluntarios · `24/7` disponibilidad. **No inventar** voluntarios activos ni nº de emergencias.

> ⚠ El **310 311 8280** que aparecía antes en toda la web fue retirado: no se pudo confirmar a quién pertenece. Solo sobrevive dentro de imágenes de flyers antiguos.

### Misión (texto oficial, verbatim)

> El Cuerpo de Bomberos Voluntarios de Restrepo, Meta, es una institución de servicio público, integrada por personal voluntario capacitado y comprometido con la protección de la vida, los bienes y el medio ambiente. Nuestra misión es prevenir, atender y mitigar situaciones de emergencia, incendios, rescates, incidentes con materiales peligrosos, desastres naturales y demás eventos que representen riesgo para la comunidad, actuando con oportunidad, eficiencia, profesionalismo y vocación de servicio, en cumplimiento de los principios de Honor, Abnegación y Disciplina, contribuyendo al bienestar y la seguridad de los habitantes del municipio de Restrepo y su área de influencia.

### Visión 2030 (texto oficial, verbatim)

> Para el año 2030, el Cuerpo de Bomberos Voluntarios de Restrepo, Meta, será una institución líder a nivel regional en la gestión integral del riesgo, la atención de emergencias y la formación bomberil, reconocida por sus altos estándares de calidad, excelencia operativa y compromiso con la comunidad.
>
> Nos consolidaremos como un referente en educación y capacitación, promoviendo el desarrollo permanente de competencias técnicas, tácticas y humanas de nuestro personal y de la comunidad, mediante procesos formativos innovadores, certificables y alineados con las necesidades del servicio y las exigencias del Sistema Nacional de Bomberos de Colombia.
>
> Con infraestructura adecuada, talento humano altamente calificado y una cultura institucional basada en el Honor, la Abnegación y la Disciplina, contribuiremos al fortalecimiento de la seguridad, la prevención y la resiliencia de nuestro municipio y la región.

⚠ En la captura original, una palabra del último párrafo queda tapada por un botón: se transcribió como
"la seguridad, la **prevención** y la resiliencia". **Confirmar con la entidad.**

**Principios:** Honor · Abnegación · Disciplina (reemplazan la lista de 5 valores borrador).

### Servicios operativos (borrador, confirmar con la entidad)

Incendios estructurales · incendios forestales · atención prehospitalaria/primeros auxilios · rescate vehicular · rescate en alturas y espacios confinados · MatPel · control de enjambres/fauna · prevención y capacitación comunitaria · inspecciones técnicas de seguridad.

### Línea de servicios técnicos (confirmada por flyers)

- **Certificado de seguridad humana y prevención contra incendios**, Ley 1575 de 2012, artículo 42.
  Trámite: acercarse a la estación → radicar solicitud escrita de visita e inspección → recibir la visita
  con acompañamiento del personal → obtener el certificado.
  Se verifica: extintores operativos, salidas de emergencia, rutas de evacuación, sistema contra incendios,
  botiquines, señalización, instalaciones eléctricas y condiciones generales.
- **Venta y recarga de equipos:** extintores certificados, recargas, camillas y tabla FEL, señalización,
  botiquines, flotadores para piscinas, kit de carreteras. Con asesoría profesional.
- **Sin precios publicados**: todo el flujo va a WhatsApp/correo.

---

## 6. Estructura de las páginas

**Inicio:** emergency-bar → header → hero → stats → servicios (+ pie a certificados) → quiénes somos → video → CTA voluntariado → comunidad → prevención → CTA donaciones → ubicación/contacto → footer.

**Navegación (7 ítems + CTA):** Inicio · Quiénes somos · Servicios · Certificados · Prevención · Comunidad · Contacto + CTA "Ser voluntario". Voluntariado, Donaciones y Política de datos viven en el footer.

**Footer (4 columnas):** identidad+lema / navegación (8 enlaces) / contacto (dirección, tel, correo, emergencias, política) / redes + CTA. Franja legal: `© <año> Cuerpo de Bomberos Voluntarios Restrepo Meta · NIT 822006554-8`.

**Anclas por página (deep-linking):** quienes-somos (`#mision`, `#vision`, `#lema`, `#naturaleza`, `#principios`, `#financiacion`, `#equipo`), certificado-y-ventas (`#certificado`, `#verificacion`, `#tramite`, `#ventas`, `#transparencia`), prevencion (`#campanas`, `#faq`), voluntariado (`#proceso`, `#formulario`).

---

## 7. Reglas de implementación (no negociables)

- **Accesibilidad AA:** skip-link `#main`; landmarks; un solo `h1`; jerarquía secuencial (los títulos del footer son `h3`); foco visible `outline:3px solid var(--color-focus); outline-offset:2px` **con paridad `:hover`/`:focus-visible`** en cada componente interactivo; iconos decorativos `aria-hidden`; `aria-label` en botones solo-icono y redes; `lang="es-CO"`; touch ≥44px (incluidos los iconos sociales del footer).
- **Menú móvil (crítico):** `.topbar` usa `z-index: var(--z-overlay)` **a propósito** — crea contexto de apilamiento y sin ello el `.nav__scrim` (z-39, hermano en la raíz) tapaba el panel e interceptaba los taps, impidiendo navegar y ocultando las líneas de emergencia. El panel cerrado lleva `visibility:hidden` con transición diferida para no ser tabulable. El toggle se oculta al abrir; cerrar es tarea del botón del panel (que sí está en la trampa de foco). **Menú hamburguesa en todos los anchos** (decisión del usuario, 7-dic-2026): el panel lateral es el único menú, también en PC; la cabecera solo lleva la marca y el botón «Menú» (texto visible desde 768px). `MOBILE_NAV = 'all'` en `main.js`; si vuelve el menú horizontal, poner la misma media query en el bloque del panel de `styles.css` y en `MOBILE_NAV`. El panel incluye el grupo **«Accesos»** (Descargar certificados → portal; Panel administrativo → `/gestion/`, `rel="nofollow"`) con las URL provisionales de Railway. Dentro del panel los `tel:` sí parten línea (`.nav__emergency a[href]`), porque la capa táctil los deja en `nowrap`.
- **JS defensivo:** cada bloque de `main.js` va dentro de `run(nombre, fn)` con try/catch, porque `.js .reveal { opacity:0 }` deja el contenido invisible si el script muere. Los contadores escriben `0` **solo al arrancar la animación**, nunca al registrarse.
- **Cifras que envejecen:** `data-years-since="2003"` en el HTML con el valor actual como respaldo; `main.js` recalcula al cargar (y actualiza `data-count` si es un contador).
- **Formularios (sin backend):** `data-whatsapp` + `data-asunto` + `data-success`. Al enviar se arma el mensaje y se abre `wa.me`. El **consentimiento se incluye en el mensaje** (evidencia Ley 1581/2012); si el pop-up se bloquea se navega en la misma pestaña en vez de mostrar un falso "enviado".
- **Performance:** Cloudinary `f_auto,q_auto` + `srcset/sizes` + `loading="lazy"`; `preconnect` a `res.cloudinary.com`; el preload del LCP replica el `srcset`. Videos `preload="none"`. JS vanilla con `defer`. Objetivo Lighthouse: Perf ≥90 móvil, A11y 100.
- **Cache busting:** `styles.css?v=N` y `main.js?v=N` en todas las páginas (Caddy cachea 24 h). **Subir N al tocar CSS o JS**, si no los visitantes recurrentes no ven el cambio hasta un día después.
- **Motion:** reveal on-scroll con IntersectionObserver (`once`, ≤500ms); `prefers-reduced-motion` desactiva animaciones, contadores y los `scale` de imágenes. Los `transform` de hover van dentro de `@media (hover: hover)` para que no se queden pegados en táctil.
- **Responsive:** mobile-first 375/768/1024/1280/1440, sin scroll horizontal; grids con `minmax(0, 1fr)` (con `1fr` a secas una palabra larga desborda la columna). Escala objetivo de breakpoints (spec 001, `plan.md` §3): **600 / 768 / 1024 / 1280**. Hoy conviven otros (559, 640, 700, 860, 900, 960, 980); consolidarlos es la tarea T200.
- **Barra superior en teléfono (spec 001):** bajo 1024px la `.emergency-bar` es **una sola fila** (`nowrap`, sin etiqueta ni separadores, 44px) y bajo 600px `--header-h` es 60px: barra fija total ≈ 105px. No volver a permitir que se parta en dos filas: además de comerse la pantalla, el salto de 1 a 2 filas al cargar la fuente Inter producía un CLS de 0,119.
- **Patrón icono + texto:** un párrafo con icono y texto mezclado con `<a>`/`<strong>` (`.hero__emergency`, `.services__foot-text`) va en **bloque con el icono en `position:absolute`**, nunca en `flex`/`inline-flex`: en flex cada trozo de texto se vuelve un ítem y la frase sale partida en columnas («Llama ya al │ 119 │ o al │ 123 │ .»).
- **Orden de las reglas móviles:** los bloques `@media (max-width: …)` del final de `styles.css` pisan a las reglas base con la misma especificidad. Ejemplo real: `.framed img { aspect-ratio: 16/10 }` (767px) pisaba a `.framed--poster img { aspect-ratio: auto }` y dejaba los flyers como miniaturas; la excepción del póster va **después** dentro del mismo bloque.
- **Hero de Inicio en teléfono (< 600px):** la foto va arriba, en flujo y en 16:10, y el texto debajo sobre fondo oscuro; desde 600px vuelve la foto de fondo con velo. Es el mismo `<img>`: no tocar `srcset`, `sizes` ni el preload por este cambio.
- **Capa táctil:** `-webkit-tap-highlight-color: transparent`, `touch-action: manipulation` en controles, `user-select: none` solo en botones/tiles, `:active` como respuesta al toque, y los `transform` de hover dentro de `@media (hover: hover) and (pointer: fine)`. **Nunca** desactivar el zoom en el meta viewport. Teléfonos en texto con `nowrap` (no en `.btn`, que bajo 600px sí puede bajar de línea).
- **Verificación responsive:** `scripts/auditoria/` (arnés por CDP; ver su README). El desborde real se lee en `innerWidth` mayor que el ancho emulado, no solo en `scrollWidth`.
- **SEO:** `<title>`/`description` únicos y dentro de límite; Open Graph + `twitter:image`; JSON-LD `NGO/FireStation/LocalBusiness` **idéntico y completo en todas las páginas** (incluye `legalName`, `taxID`, `email`); `FAQPage` en prevención; `Service` en certificado-y-ventas.
- **Sin emojis como iconos.** Una sola familia (Lucide SVG, trazo 2px, `currentColor`).

---

## 8. Despliegue

`Dockerfile` (caddy:2-alpine) copia `web/` a `/srv`; `Caddyfile` sirve en `$PORT` con gzip/zstd, cabeceras de seguridad (nosniff, Referrer-Policy, HSTS, X-Frame-Options, Permissions-Policy), cache de 24 h para assets, redirección de `/favicon.ico` a Cloudinary y `handle_errors` → `404.html`. Railway construye con `railway.json`.

**Dominio:** todo el SEO apunta a `https://bomberosrestrepo.org/`, que **aún no está comprado**. El sitio vive en la URL `*.up.railway.app`.

Como el dominio definitivo ya está decidido, se optó por **no** reescribir las 41 referencias a la URL provisional (habría que revertirlas después y montar redirecciones). En su lugar hay un **bloqueo de indexación temporal**: `Disallow: /` en `robots.txt` + `<meta name="robots" content="noindex, follow">` en las 9 páginas públicas (`politica-de-datos` y `404` ya tenían el suyo). Así ningún buscador indexa una dirección que va a desaparecer, y el día que se conecte el dominio el SEO ya está correcto sin tocar nada más.

Se retira con `python scripts/noindex_temporal.py quitar` + devolver `Allow: /` y la línea `Sitemap:` en `robots.txt`. El script tiene un modo `estado` para ver cómo está.

**CSP:** no se aplicó todavía. Exigiría *nonces* o hashes para tres inline: el `<script>` que añade `.js`, los bloques JSON-LD y el `onload="this.media='all'"` de las fuentes.

---

## 9. Pendientes / a confirmar con la entidad

**Contenido**
- Palabra tapada en el último párrafo de la **visión** (se transcribió "prevención").
- **Lista oficial de servicios** operativos que presta la entidad (los 9 actuales son borrador).
- **Requisitos oficiales** de voluntariado y pasos del proceso (los actuales son borrador).
- **Cifras de impacto** reales (voluntarios activos, emergencias/año) para la banda de stats.
- **Horario de atención** administrativa de la estación.
- **Datos bancarios** de donación (hoy la página deriva a WhatsApp/correo/estación).
- Estructura del **equipo** (nombres, cargos, fotos) si se quiere la sección de miembros.
- Historia/timeline de la entidad.
- ¿A quién pertenece el **310 311 8280**? Retirado de la web por no estar confirmado.
- ¿Siguen vigentes los teléfonos del flyer de MatPel (310 575 0493 / 320 834 0595)?

**Assets**
- **Logo vectorial (SVG)** y versión monocromática para footer/dark.
- Fotos **sin marca de agua** de la entrega de vehículos.
- **Subtítulos o transcripción** de los videos (WCAG 1.2.2 — hoy no se cumple).
- Fotos propias de la estación, operativos y retratos del equipo.

**Técnico**
- **Comprar `bomberosrestrepo.org` y apuntarlo en Railway** (README §Dominio propio). Al hacerlo, retirar el bloqueo de indexación temporal — mientras siga puesto, el sitio no aparece en Google.
- Backend real de formularios (hoy van a WhatsApp, no queda registro en BD).
- CSP estricta con nonces.
- Revisión legal de `politica-de-datos.html` (es texto modelo).
- Auto-alojar las fuentes en vez de Google Fonts.
