# 003 · Web pública y portal en un solo Django, con contenido editable — Spec

| | |
|---|---|
| **Estado** | **Aprobada, implementación en espera.** El 7 de diciembre de 2026 el usuario decidió PA-1, PA-2 y PA-3 (§7.1) y pidió empezar a construir **después de la demo**. Hasta su aviso no se escribe código. |
| **Fecha** | 7 de diciembre de 2026 |
| **Pieza** | Sitio web público (`web/`, estático con Caddy) + portal de certificados (`portal/`, Django) |
| **Rama** | `unificacion-django`, sacada de `portal-certificados` (dd45f98). Worktree `.claude/worktrees/unificacion-django` |
| **Documentos** | [plan.md](plan.md) · [tasks.md](tasks.md) |
| **Depende de** | Spec 001 (rediseño, en `main`) y spec 002 (certificado bomberil, en `portal-certificados`) |

---

## 1. Problema

Hoy el proyecto son **dos aplicaciones separadas** que el usuario percibe como una sola:

| | Web pública | Portal de certificados |
|---|---|---|
| Qué es | 11 páginas HTML fijas en `web/` | Django en `portal/` |
| Dónde corre | Servicio Railway `BOMBEROS-RESTREPO` (Caddy), rama `main` | Servicio Railway `portal-certificados`, rama `portal-certificados`, volumen `portal-datos` |
| URL provisional | `bomberos-restrepo-production.up.railway.app` | `portal-certificados-production.up.railway.app` |
| Panel | **No tiene.** Cambiar un texto, un teléfono o un flyer exige editar HTML y desplegar. | Sí, en `/gestion/` (usuarios, certificados, certificados bomberiles, registros) |

Consecuencias medidas en el código:

- **Los datos de la entidad están copiados a mano por todas partes.** El teléfono «310 399 7890» aparece
  45 veces, `tel:+573103997890` 26, la dirección 28, el NIT 24, Facebook 24, Instagram 23; además viven
  en `settings.ENTIDAD` del portal y en el JSON-LD de cada página. Cambiar el teléfono es tocar 10
  archivos y desplegar, con riesgo de dejar uno viejo.
- **El contenido que más cambia no lo puede tocar la entidad**: 35 tarjetas de servicio con su ventana
  de detalle, 7 publicaciones de comunidad, 14 imágenes de galería y flyers, 9 consejos de prevención y
  4 preguntas frecuentes. El flyer de extintores tiene fecha vencida (05/2025) y nadie de la entidad
  puede cambiarlo.
- **Dos despliegues, dos URL, dos configuraciones de indexación.** La web enlaza al portal por un
  subdominio que todavía no existe (`certificados.bomberosrestrepo.org`), y el portal enlaza a la web por
  la variable `SITIO_WEB`.
- **El panel ya existe** y tiene usuarios, permisos, freno de intentos y despliegue probado. Lo que falta
  es que también administre la web.

## 2. Objetivo

Que **una sola aplicación Django** sirva la web pública, el portal de certificados, la consulta por
cédula y el panel. La web debe verse **exactamente igual que hoy**, y el personal de la entidad debe
poder cambiar desde `/gestion/`, sin tocar código, los datos de contacto, los servicios, las
publicaciones, las galerías, los flyers y las preguntas frecuentes.

## 3. Alcance

**Entra**

1. Portar las 11 páginas de `web/` a plantillas Django con **paridad visual 1:1**: mismo HTML útil, mismo
   CSS (`styles.css`), mismo JS (`main.js`), mismas direcciones (`/servicios.html`, etc.) y mismas anclas.
2. Mover el portal de establecimientos de `/` a una ruta propia (PA-1) con redirecciones desde las
   direcciones viejas. `/consulta/`, `/gestion/` y `/salud/` no cambian.
3. Modelos de contenido editables desde el panel (alcance en PA-3) con el contenido actual cargado de
   inicio, sin que la web cambie de aspecto el día del corte.
4. Subida de imágenes desde el panel (PA-2).
5. Un rol de **editor de contenido** separado del personal de certificados.
6. Indexación controlada por configuración: hoy todo sigue `noindex`; el día del dominio se abre la web
   pública y el portal, la consulta y el panel siguen cerrados.
7. Despliegue único: el servicio Django pasa a servir todo; el servicio Caddy queda como redirección
   hacia la URL nueva y después se retira.
8. Documentación: esta spec, `docs/`, `CONTEXTO-DESARROLLO.md`, README y memoria.

**No entra** (queda registrado)

- Rediseñar o cambiar textos de la web (eso es la spec 001 y la entidad).
- Unificar el CSS del portal (`portal.css`) con el de la web (`styles.css`): P2, PA-7.
- Guardar en el panel los formularios de contacto y voluntariado: siguen abriendo WhatsApp (PA-6).
- Direcciones «limpias» (`/servicios/` en vez de `/servicios.html`): P2, PA-10.
- Editor visual de páginas tipo Wagtail o constructor por bloques.
- Comprar o conectar el dominio `bomberosrestrepo.org`.

## 4. Historias de usuario y criterios de aceptación

### HU-1 · El visitante no nota el cambio

**Dado** que la web ya corre en Django, **cuando** un visitante abre cualquiera de las 11 páginas en
celular o PC, **entonces**:

- ve el mismo contenido, en el mismo orden y con el mismo diseño que en la web estática;
- funcionan el menú, la ventana de detalle de las tarjetas, los contadores, el video, los formularios
  por WhatsApp y el mapa;
- los enlaces viejos siguen funcionando, incluidas las anclas (`#consulta-cedula`, `#formulario`,
  `#faq`…);
- una dirección que no existe muestra la página 404 de la web, no la de Django.

### HU-2 · El personal cambia un dato de contacto una sola vez

**Dado** un usuario con rol de editor, **cuando** cambia el teléfono o el WhatsApp en
«Configuración del sitio» y guarda, **entonces** el cambio aparece en la barra de emergencia, el pie,
el bloque de contacto, los botones de WhatsApp y el JSON-LD de **todas** las páginas en menos de un
minuto, sin desplegar.

### HU-3 · El personal publica un servicio o un flyer

**Dado** un editor, **cuando** crea o edita una tarjeta de servicio (icono de una lista, nombre, texto,
puntos, imagen opcional y botón opcional) y la marca como visible, **entonces** aparece en su página en
la posición elegida, con su ventana de detalle, y en Inicio si la marca «mostrar en Inicio». La imagen
se sirve optimizada (formato y tamaño automáticos), igual que las de hoy.

**Y** si la desmarca como visible, desaparece sin borrarse.

### HU-4 · El personal publica en Comunidad y en las galerías

**Dado** un editor, **cuando** sube una publicación (título, texto, foto o video, etiqueta
«Institucional» o «Comunidad», fecha) o una imagen de galería, **entonces** aparece en Comunidad y, si
corresponde, entre las 3 publicaciones de Inicio, ordenada por fecha u orden manual.

### HU-5 · El personal edita las preguntas frecuentes y el SEO de cada página

**Dado** un editor, **cuando** cambia una pregunta frecuente, **entonces** cambian a la vez el
desplegable visible y el JSON-LD `FAQPage`, que no pueden quedar distintos. **Cuando** cambia el título o
la descripción de una página, **entonces** cambian `<title>`, `description`, `og:*` y `twitter:*`.

### HU-6 · Los roles no se mezclan

**Dado** un editor de contenido, **cuando** entra a `/gestion/`, **entonces** ve solo los modelos de
contenido, no los certificados, las cédulas ni los registros de consulta. **Y** el personal de
certificados no puede editar la web salvo que también tenga ese rol. El superusuario ve todo.

### HU-7 · Los establecimientos siguen entrando al portal

**Dado** un establecimiento que guardó la dirección vieja del portal, **cuando** la abre, **entonces**
llega al inicio de sesión del portal en su ruta nueva (redirección permanente) o, si abre la raíz,
encuentra en la web un acceso visible «Portal de certificados». La consulta por cédula sigue en
`/consulta/` sin cambios.

### HU-8 · Google indexa solo lo que debe

**Dado** que el dominio aún no existe, **cuando** se despliega, **entonces** todo sigue con `noindex` y
`robots.txt` con `Disallow: /` como hoy. **Cuando** se active la indexación con un solo ajuste,
**entonces** las 9 páginas públicas quedan indexables y aparecen en `sitemap.xml`, y el portal, la
consulta, el panel, la política de datos y la 404 siguen fuera.

### HU-9 · Si algo sale mal en el corte, se vuelve atrás en minutos

**Dado** el despliegue del corte, **cuando** falla algo visible, **entonces** existe un procedimiento
escrito y probado para volver a la web estática en menos de 10 minutos sin perder datos del portal.

## 5. Requisitos no funcionales

| | |
|---|---|
| **RNF-1** | Paridad: mismas reglas de `CONTEXTO-DESARROLLO.md` §7 (un `h1`, foco visible, 44 px táctiles, z-index del `.topbar`, breakpoint 1280 duplicado con `MOBILE_NAV`, `run()` en main.js, script `.js` antes del CSS). |
| **RNF-2** | Rendimiento: el LCP de Inicio no empeora más de 10 % frente a la línea base (1,4 s en 4G lenta con CPU ×4) y el TTFB en caliente es menor de 400 ms. |
| **RNF-3** | Ninguna consulta a la base por cada visita a una página pública en caliente: el contenido se cachea y se invalida al guardar en el panel. |
| **RNF-4** | Dependencias nuevas mínimas: solo el SDK de Cloudinary si se aprueba PA-2 A. Nada de CMS. |
| **RNF-5** | Seguridad: se conservan las cabeceras del portal y se suman las que hoy pone Caddy (`Permissions-Policy`, redirección de `/favicon.ico`, caché larga de estáticos). El panel tiene freno de intentos (lo está haciendo la spec 002, T5/R3). |
| **RNF-6** | Los textos del panel van en español de Colombia, con ayudas que expliquen cada campo a alguien que no es técnico. |
| **RNF-7** | El contenido que escribe el editor se escapa: no se permite HTML libre. Solo negrita y saltos de línea con una marca simple. |
| **RNF-8** | Un solo origen de verdad: al terminar, `web/` deja de existir como fuente; las plantillas y `portal/static/sitio/` son la web. |

## 6. Criterios de éxito (medibles)

| CE | Criterio | Cómo se mide |
|---|---|---|
| **CE-01** | El texto visible de las 11 páginas es igual en Django y en la web estática. | Diff de texto normalizado por página = 0 (script en `scripts/auditoria/`). |
| **CE-02** | Mismas medidas que la línea base de la spec 001: 0 desbordes en 88 combinaciones, barra fija de 105 px en teléfono, CLS ≤ 0,02, flyers de 328 px a 360. | Arnés `scripts/auditoria/auditoria_responsive.mjs` contra Django local y contra la prueba en Railway. |
| **CE-03** | Todas las direcciones viejas responden: 10 páginas, `/index.html`, `/robots.txt`, `/sitemap.xml`, `/favicon.ico`, y las 5 rutas viejas del portal. Todas las anclas listadas en el plan existen. | Prueba automática de Django más `curl` contra la prueba en Railway. |
| **CE-04** | LCP de Inicio ≤ 1,55 s y TTFB en caliente < 400 ms. | `scripts/auditoria/perf.mjs`. |
| **CE-05** | Cambiar el WhatsApp en un solo lugar lo cambia en las 11 páginas y en el JSON-LD. | Prueba automática más una prueba manual en el panel. |
| **CE-06** | Un editor crea una tarjeta nueva con imagen en menos de 5 minutos, sin ayuda. | Prueba manual del usuario. |
| **CE-07** | Los permisos separan los roles: el editor no accede a los certificados y el personal de certificados no edita contenido. | Pruebas automáticas de permisos. |
| **CE-08** | La indexación se controla con un solo ajuste y respeta HU-8. | Pruebas automáticas en los dos modos. |
| **CE-09** | Las ≈74 pruebas actuales del portal más las nuevas pasan. | `manage.py test`. |
| **CE-10** | El corte se hace sin caída visible y la vuelta atrás está ensayada. | Registro en `tasks.md` Fase 5. |

## 7. Preguntas abiertas

### 7.1 Decisiones del usuario (7 de diciembre de 2026)

| | Decisión |
|---|---|
| **PA-1** | El portal de establecimientos va en **`/certificados/`**. |
| **PA-2** | Las imágenes que suba el editor van a **Cloudinary**. |
| **PA-3** | En la v1 se edita **lo que cambia seguido**: configuración del sitio, servicios, publicaciones, galerías y flyers, consejos, preguntas frecuentes y SEO de cada página. |
| **PA-8** | La construcción **empieza después de la demo**, cuando el usuario avise. |

PA-4, PA-5, PA-6, PA-7, PA-9 y PA-10 siguen abiertas; mientras tanto se trabaja con la respuesta
recomendada. PA-4 (el servicio de prueba) y el corte necesitan el OK del usuario de todos modos.

### 7.2 Todas las preguntas

Cada una tiene una respuesta **recomendada**. Si el usuario no dice otra cosa, se construye con esa.

| | Pregunta | Opciones | Recomendada |
|---|---|---|---|
| **PA-1** | ¿Dónde vive el portal de establecimientos cuando la web ocupe `/`? | `/certificados/` · `/portal/` · subdominio aparte | **`/certificados/`**. Cuando exista el dominio, `certificados.bomberosrestrepo.org` redirige ahí. |
| **PA-2** | ¿Dónde se guardan las imágenes que suba el editor? | **A** Cloudinary (como hoy) · **B** el volumen de Railway | **A**: conserva formato y tamaño automáticos y el `srcset`, no llena el volumen y no hay que servir archivos. Requiere la variable `CLOUDINARY_URL` en Railway. |
| **PA-3** | ¿Qué se edita desde el panel en la primera versión? | Ver plan §5 | **Configuración del sitio, servicios (tarjetas), publicaciones, galerías y flyers, consejos, preguntas frecuentes y SEO de cada página.** Quedan fijos en plantilla: misión, visión, política de datos, pasos, listas y textos de sección. |
| **PA-4** | ¿Se prueba en Railway antes del corte? | Servicio temporal de prueba · directo al corte | **Servicio temporal** desde la rama, con su propio volumen. El usuario lo prueba en el celular y se borra tras el corte. |
| **PA-5** | ¿Quién de la entidad tendrá cuenta de editor? | — | Lo decide la entidad. Las cuentas se crean desde el panel con el rol «Editor de contenido». |
| **PA-6** | Formularios de contacto y voluntariado | Siguen por WhatsApp · guardarlos también en el panel | **Siguen por WhatsApp** en v1. Guardarlos implica datos personales y aviso legal (P2). |
| **PA-7** | ¿Un solo estilo para el portal y la web? | Ahora · después | **Después** (P2). En v1 cada uno conserva su CSS. |
| **PA-8** | ¿Cuándo se hace el corte? | — | **Después de la demo**, con la prueba (PA-4) aprobada por el usuario. |
| **PA-9** | Copias de seguridad de la base (ahora también guardará contenido) | Activar las de Railway · manual | **Activar las copias programadas de Railway** para el volumen `portal-datos`. |
| **PA-10** | ¿Direcciones limpias (`/servicios/`)? | Ahora · después | **Después.** En v1 se mantienen las `.html` para que no se rompa nada. |
