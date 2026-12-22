# 003 · Web pública y portal en un solo Django — Tareas

| | |
|---|---|
| **Estado** | **Fases 1 y 2 terminadas** el 17 de diciembre de 2026. **Prueba en Railway** desde el 21 de diciembre (T340 y T341 hechas); falta que el usuario la pruebe (T342). **En construcción** desde el 16 de diciembre de 2026: el 15 de diciembre, con la demo ya hecha, el usuario pidió el panel para administrar la página y fijó el orden (primero la spec 004, luego esta). |
| **Spec** | [spec.md](spec.md) · **Plan** [plan.md](plan.md) |
| **Rama** | `unificacion-django` |

- Prioridades: **P0** = sin esto no hay unificación · **P1** = mejora clara, no bloquea el corte ·
  **P2** = después.
- Las órdenes se ejecutan desde `portal/` con `DEBUG=1 .venv/Scripts/python.exe manage.py …`
  (Python 3.13; nunca `py`).
- Si al implementar algo contradice la spec o el plan, **se para y se corrige el documento primero**.
- Nada se despliega ni se fusiona en `main` o en `portal-certificados` sin OK del usuario.

```
T300 → T301 → T302 ─→ Fase 1: T310 → T311 → T312 → T313 → T314 → T315 → T316 → T317 → T318 → T319 → T320
                      Fase 2: T330 → T331 → T332 → T333 → T334 → T335 → T336 → T337 → T338 → T339
                      Fase 3: T340 → T341 → T342
                      Fase 4 (después de la demo): T350 → T351 → T352 → T353
                      Fase 5: T360 → T361
```

---

## Fase 0 · Decisiones y línea base

- [x] **T300 · P0** — El usuario aprueba la spec y responde PA-1 a PA-10 (o acepta las recomendadas).
  - Archivos: `spec.md` (estado y decisiones).
  - Verificación: decisiones anotadas en spec §7.
  - Resultado: PA-1, PA-2, PA-3 y PA-8 decididas el 7-dic; la orden de construir llegó el 15-dic. PA-4
    a PA-7, PA-9 y PA-10 van con la respuesta recomendada (spec §7.2); PA-4 y PA-9 piden OK aparte.
- [x] **T301 · P0** — Línea base de la web estática en `main` (53abc24):
  - `texto_visible.mjs` (nuevo): `innerText` normalizado, `id` y `href` de las 11 páginas;
  - arnés responsive de 88 combinaciones;
  - `perf.mjs` de Inicio.
  - Archivos: `scripts/auditoria/texto_visible.mjs`; salida en `specs/003-unificacion-django/linea-base/`.
  - Verificación: 11 archivos de texto y un resumen con las medidas de la spec 001.
  - Resultado (16-dic, contra `main` 3cc5977, que ya trae el menú con accesos): 11 volcados en
    `linea-base/texto/`. `texto_visible.mjs` apaga el JavaScript de la página (el año, los contadores y
    el *reveal* no cambian el texto) y anota texto visible, todos los nodos de texto (también los
    `.tile__detail` ocultos), `id`, enlaces (los del mismo sitio como ruta absoluta), imágenes,
    metadatos, formularios y JSON-LD normalizado. Arnés y `perf.mjs`: ver `linea-base/README.md`.
- [x] **T302 · P0** — Fusionar en la rama el último `portal-certificados` (al 7-dic: `0015b57`, ya con el
  freno en `/gestion/login/`) y el último `main` (al 7-dic: `3cc5977`, menú hamburguesa con accesos).
  - Verificación: `manage.py test` en verde, sin conflictos.
  - Resultado (16-dic): fusionados `portal-certificados` 6640389 (con la spec 004 desplegada) y `main`
    3cc5977, sin conflictos; `Ran 112 tests … OK`.

## Fase 1 · Paridad (contenido fijo en plantillas)

- [x] **T310 · P0** — App `sitio`: `apps.py`, `urls.py`, vista genérica por slug con lista blanca y
  301 de `/index.html`.
  - Verificación: prueba de humo, 10 rutas en 200.
  - Resultado (16-dic): `portal/sitio/` con `apps.py`, `urls.py` y una vista por slug con lista blanca
    (`PAGINAS`); `/index.html` → 301 a `/`. Prueba `RutasDeLaWeb`: 10 rutas en 200, una sola `<h1>`.
- [x] **T311 · P0** — Copiar `web/assets/css/styles.css` y `web/assets/js/main.js` a
  `portal/static/sitio/`, cargarlos con `{% static %}` y añadir la vista `/favicon.ico` → Cloudinary.
  - Verificación: `collectstatic` con manifest genera los nombres con hash.
  - Resultado: `portal/static/sitio/css/styles.css` y `js/main.js`; `collectstatic` con manifest da
    `styles.4aef7f4cde3f.css`. `/favicon.ico` responde **302** (no 301) a Cloudinary, para poder
    cambiar el logo sin que quede en la caché del navegador.
- [x] **T312 · P0** — `sitio/base.html`:
  - `<head>` con bloques y el script `.js` antes del CSS;
  - barra de emergencia, cabecera y menú con `aria-current` según el slug;
  - pie, JSON-LD de la organización (fijo por ahora) y `main.js` con `defer`.
  - Verificación: el HTML de la barra, el menú y el pie es igual al de `web/index.html`.
  - Resultado: `sitio/base.html` tomada de `servicios.html`, con bloques `precargas`, `jsonld` y
    `contenido`; `aria-current` por slug; año con `{% now %}`. La comparación de estructura (T333) da
    la barra, el menú y el pie idénticos a `web/`.
- [x] **T313 · P0** — Etiquetas `{% icono %}` (los ~42 SVG como parciales) y `{% cld %}`.
  - Verificación: cada icono renderiza el mismo SVG que hoy; pruebas de la etiqueta.
  - Resultado (Fase 2): `{% icono %}` lee un catálogo generado (`sitio/iconos.py`, 23 iconos reales, no
    ~42) en vez de un parcial por icono; el admin los ofrece en un desplegable. `{% cld %}` arma la URL
    con la transformación de siempre. `estructura_html.py` encontró y se corrigió un error del
    extractor: borraba `width` y `height` de los `<rect>` internos (2 iconos).
- [x] **T314 · P0** — Componentes: tarjeta (con `.tile__detail`), figura, publicación, consejo, preguntas
  frecuentes, migas, las dos bandas de llamado a la acción y la info-card.
  - Verificación: la tarjeta se abre en la ventana de detalle igual que hoy.
  - Resultado (Fase 2): componentes `tarjeta`, `publicacion`, `consejo`, `galeria` y `pregunta` en
    `sitio/templates/sitio/componentes/`. Las migas, las bandas y la info-card quedaron en la plantilla
    de cada página (son fijas, plan §5). El marcado de `.tile__detail` es idéntico: el arnés abre la
    ventana de detalle igual que en la web estática.
- [x] **T315 · P0** — Portar las 11 páginas, en este orden de entregas:
  1. Inicio;
  2. Quiénes somos y Servicios;
  3. Certificado y ventas;
  4. Prevención y Comunidad;
  5. Voluntariado, Donaciones y Contacto;
  6. Política de datos y 404.
  - Verificación: `texto_visible.mjs` sin diferencias por entrega.
  - Resultado: las 10 páginas y la 404 portadas. `texto_visible.mjs` contra la línea base: solo los
    cambios buscados (`/index.html` → `/`, portal en `/certificados/` y `/gestion/`, los 2 enlaces a
    `certificados.bomberosrestrepo.org` → `/certificados/` y `/consulta/`, y la 404 con estado 404 en
    vez de 200).
- [x] **T316 · P0** — El portal pasa a `/certificados/`:
  - `include()` con prefijo en `config/urls.py` y 301 desde las 4 rutas viejas;
  - revisar `LOGIN_URL`, `LOGOUT_REDIRECT_URL` y `aviso_credenciales`;
  - actualizar las pruebas del portal.
  - Coordinar con la sesión 002 antes de tocar `cuentas/admin.py`.
  - Verificación: las ≈74 pruebas en verde; el login funciona en la ruta nueva.
  - Resultado: portal bajo `certificados/` con `include(..., namespace="portal")`; 301 desde
    `mis-certificados/`, `certificado/<pk>/descargar/` y `cambiar-contrasena/` (con la cadena de
    consulta), 308 desde `salir/` (es POST). `aviso_credenciales` usa `reverse`, así que no hizo falta
    tocar `cuentas/admin.py`. 112 pruebas del portal en verde.
- [x] **T317 · P0** — Enlaces cruzados:
  - `#descargar` y `#consulta-cedula` en certificado → `{% url %}`;
  - «Volver al sitio web» y el logo del portal → `/`;
  - el enlace a la política en `/consulta/` → `{% url %}`;
  - el grupo «Accesos» del menú (spec 001, T051): «Descargar certificados» → `{% url 'portal:login' %}`
    y «Panel administrativo» → `{% url 'admin:index' %}`;
  - retirar `SITIO_WEB`.
  - Verificación: ningún enlace a `certificados.bomberosrestrepo.org` ni a la URL estática.
  - Resultado: los enlaces de certificado van a `{% url %}`; «Volver al sitio web» → `/`; la política
    en `/consulta/` y en la solicitud → `{% url 'sitio:pagina' 'politica-de-datos' %}`; «Accesos» del
    menú con `{% url %}`; `SITIO_WEB` retirado de `settings.py` y de `.env.example`.
- [x] **T318 · P0** — Indexación: `SITIO_INDEXABLE` y `SITIO_URL_CANONICA`; `robots.txt` y
  `sitemap.xml` del sitio; el `robots` del portal sale.
  - Verificación: pruebas en los dos modos (HU-8).
  - Resultado: `SITIO_INDEXABLE` (por defecto 0) y `SITIO_URL_CANONICA`; `robots.txt` y `sitemap.xml`
    (9 páginas) servidos por `sitio`; el `robots` del portal salió. Prueba `Indexacion` en los dos
    modos.
- [x] **T319 · P0** — `handler404` y `handler500` con las plantillas del sitio, más el middleware de
  `Permissions-Policy`.
  - Verificación: una ruta inexistente da 404 con el diseño de la web; las cabeceras salen igual que en
    Caddy.
  - Resultado: `handler404`/`handler500` con las plantillas de la web y `PermissionsPolicyMiddleware`.
    Prueba `Cabeceras`: `Permissions-Policy` igual a la de Caddy, `X-Frame-Options: DENY`.
- [x] **T320 · P0** — Verificación de la Fase 1: CE-01, CE-02, CE-03 y CE-09 contra Django local.
  - Verificación: registro en la tabla de la Fase 6.
  - Resultado (16-dic): CE-01 y CE-03 sin diferencias fuera de las buscadas; CE-02 con el arnés en
    88/88 y el mismo resumen que la web estática (0 desbordes, barra de 105 px); CE-09: 136 pruebas en
    verde. Registro en la tabla de la Fase 6.
## Fase 2 · Contenido editable

- [x] **T330 · P0** — Modelos y migración `0001`:
  - P0: `ConfiguracionSitio`, `Tarjeta`, `Publicacion`, `ImagenGaleria`;
  - P1: `ImagenDestacada`, `Consejo`, `PreguntaFrecuente`, `Pagina`.
  - Verificación: `makemigrations --check` limpio; ninguna tabla del portal cambia.
  - Resultado: los 8 modelos en `sitio/models.py` y `0001_inicial`; `makemigrations --check` limpio;
    ninguna tabla del portal cambia. Se agregaron `medio` y `segundo` (cuadro de un video como imagen)
    y `get_absolute_url` para «Ver en la web».
- [x] **T331 · P0** — `scripts/extraer_contenido.py` (una sola vez) → `fixtures/contenido_inicial.json`,
  más la migración `0002`, que lo carga solo si las tablas están vacías.
  - Si el texto de las tarjetas de Inicio difiere del de Servicios, se agregan campos `*_inicio` y se
    anota en el plan.
  - Verificación: la migración es idempotente; los conteos coinciden (35 tarjetas, 7 publicaciones, 14
    imágenes de galería…).
  - Resultado: conteos reales de la web, no los estimados: **29 tarjetas** (no 35), **4 publicaciones**
    (no 7; las 3 de Inicio son 3 de las 4 de Comunidad, marcadas «mostrar en Inicio»), 14 imágenes de
    galería, 6 consejos, 4 preguntas, 9 imágenes destacadas, 10 páginas y la configuración. Campos
    `*_inicio` necesarios: `Tarjeta.nombre_inicio` (3 servicios) y `Consejo.texto_inicio` (3 consejos).
    Migración idempotente: probada en base nueva, revertida y aplicada otra vez sin duplicar.
- [x] **T332 · P0** — La configuración alimenta la barra, el pie, el contacto, los botones de WhatsApp,
  el JSON-LD y el `ENTIDAD` del portal, con reserva en `settings.ENTIDAD`.
  - Verificación: CE-05 (prueba automática).
  - Resultado: `config` y `anios_de_servicio` en todas las plantillas (`sitio/context_processors.py`);
    el `entidad` del portal sale de la configuración (`config/context.py`), con `settings.ENTIDAD` solo
    para el logo. Sin caché: es una consulta de una fila (las páginas de la web van con caché de
    página, T338). CE-05: `ConfiguracionEnTodaLaWeb` cambia el WhatsApp y el teléfono y revisa las 10
    páginas y el portal.
- [x] **T333 · P0** — Las plantillas leen de la base las tarjetas, publicaciones y galerías (P0) y los
  consejos, preguntas frecuentes, páginas e imágenes destacadas (P1).
  - Verificación: `texto_visible.mjs` sin diferencias después de cada grupo.
  - Resultado: las 10 plantillas leen de la base. `texto_visible.mjs` contra la Fase 1: una sola
    diferencia, la prevista (la 4.ª pregunta frecuente del JSON-LD es ahora igual al texto visible).
    `estructura_html.py` contra `web/`: idéntica salvo la ruta de `main.js`. En el camino se corrigió
    el enlace `tel:119` del consejo del enjambre (los consejos enlazan 119 y 123 como en la web).
- [x] **T334 · P0** — Filtro `texto_simple`: escape, `**negrita**`, `_{x}` y saltos de línea.
  - Verificación: pruebas con `<script>`, comillas y marcas anidadas.
  - Resultado: `TextoSimple` prueba `<script>`, comillas, `&`, marcas anidadas (`**CO_{2}**`), marcas
    que intentan abrir HTML, `\n` → `<br>`, el enlace de 119/123 y el marcador `{whatsapp}`; también
    que el JSON-LD no cierre el `<script>`.
- [x] **T335 · P0** — Panel:
  - sección «Contenido de la web» con ayudas y miniaturas;
  - `orden` y `visible` editables desde la lista;
  - las filas únicas o fijas sin añadir ni borrar;
  - enlace «Ver en la web».
  - Verificación: recorrido manual en el panel y capturas.
  - Resultado: `sitio/admin.py`. Listas con icono, miniatura, `orden` y `visible` editables y «Ver»
    (ancla de la página); la configuración, las páginas y las imágenes destacadas sin añadir ni borrar;
    la configuración abre directo su formulario; los textos largos en cajas de varias líneas. Recorrido
    con capturas a 1280 px como editor (índice, tarjetas, una tarjeta, configuración, galería, páginas)
    y prueba `Panel` sobre las 7 listas y sus formularios.
- [x] **T336 · P0** — Subida a Cloudinary (PA-2 A): validación de tipo, tamaño y firma; carpeta
  `contenido/`; vista previa; campo desactivado si falta `CLOUDINARY_URL`.
  - Verificación: pruebas con el SDK simulado y una subida real en la prueba (T342).
  - Resultado: `sitio/forms.py` y `sitio/cloudinary.py`: «Subir imagen» (JPG, PNG o WebP por la firma,
    no por el nombre; ≤ 10 MB) a `bomberos-restrepo/contenido/`; solo se sube si el resto del
    formulario está bien; se rechaza una cuenta de Cloudinary distinta de la de la web; sin
    `CLOUDINARY_URL` el campo se desactiva con aviso y se puede escribir el nombre. `cloudinary` en
    `requirements.txt`. Pruebas `SubidaDeImagenes` con el SDK simulado; la subida real queda para T342.
- [x] **T337 · P0** — Migración `0003`, grupo «Editor de contenido».
  - Verificación: CE-07 (pruebas de permisos); las cuentas de editor no salen como establecimientos.
  - Resultado: `0003_grupo_editor` crea «Editor de contenido» con 26 permisos (ver, añadir, cambiar y
    borrar en las 5 listas; ver y cambiar en las 3 filas fijas). Las cuentas de editor se marcan como
    personal administrativo (ver plan §9). Pruebas `EditorDeContenido` y `PersonalDeCertificados`
    (CE-07).
- [x] **T338 · P0** — Caché de página en disco con invalidación por señales, y SQLite en WAL con
  `IMMEDIATE`.
  - Verificación: una visita en caliente hace 0 consultas (`assertNumQueries(0)`); guardar en el panel
    vacía la caché.
  - Resultado: caché `paginas` en disco (`DATA_DIR/cache/paginas`, 1 hora) por la vista de página; la
    clave lleva `SITIO_INDEXABLE`, la URL canónica y, como prefijo, `RAILWAY_DEPLOYMENT_ID`, para que
    tras desplegar ninguna página guardada apunte a un CSS que ya no existe. Con `DEBUG` no se guarda
    nada. Señales en los 8 modelos la vacían. SQLite con `journal_mode=WAL` y
    `transaction_mode=IMMEDIATE`. Pruebas `CacheDePaginas`: 0 consultas en caliente, guardar y borrar
    vacían, no se guardan 404.
- [x] **T339 · P0** — Verificación de la Fase 2: CE-01 a CE-05, CE-08 y CE-09 contra Django local.
  - Resultado (17-dic): CE-01 y CE-03 sin diferencias fuera de las previstas (texto y estructura);
    CE-02 en 88/88, igual a la estática; CE-04 en local, Inicio 1728 ms de LCP y CLS 0 (la estática da
    1576 ms: el LCP lo marca la foto de Cloudinary, y la medida que cuenta es la de T341); CE-05, CE-07
    y CE-08 con pruebas automáticas; CE-09: 176 pruebas en verde. Detalle en `linea-base/README.md`.

## Fase 3 · Prueba en Railway (PA-4)

- [x] **T340 · P0** — **Con OK del usuario**: crear el servicio temporal desde `unificacion-django` (raíz
  `/portal`), con volumen pequeño y variables (§10 del plan).
  - Verificación: el despliegue sale SUCCESS y `/salud/` responde 200.
  - Resultado (21-dic): servicio `web-unificada-prueba` en el mismo proyecto, en
    `https://web-unificada-prueba-production.up.railway.app`:
    - volumen propio de 1 GB en `/data`, región de producción, dormir sin tráfico;
    - `SECRET_KEY` y administrador propios, `CLOUDINARY_URL` y `SITIO_INDEXABLE=0`.
    El primer despliegue (`5e9460e`) salió SUCCESS y `/salud/` responde 200. Cada push a la rama lo
    redespliega; producción no cambia.
- [x] **T341 · P0** — Arnés, `perf.mjs`, `texto_visible.mjs` y `curl` de las rutas contra la URL de prueba
  (CE-02, CE-03, CE-04). Medir el arranque en frío (R8).
  - Resultado (21-dic):
    - **Rutas.** Las 9 páginas del sitemap y la política de datos dan 200, `/index.html` da 301 a `/` y
      la 404 tiene el diseño de la web. `/consulta/` y `/certificados/` dan 200 y las rutas viejas del
      portal redirigen. robots da `Disallow: /`, cada página lleva `noindex`, y la canónica apunta a
      `bomberosrestrepo.org`.
    - **CE-01 y CE-03 (texto).** El volcado de las 11 páginas es idéntico al de la Fase 2 en local.
    - **CE-02 (arnés).** 88/88, igual a local: 0 desbordes, barra de 105 px, el menú y las ventanas de
      detalle funcionan.
    - **CE-04 (LCP).** Medido contra la estática en Railway, 2 rondas, 360 px con 4G lenta y CPU ×4.
      Inicio: 1532 y 2092 ms (estática: 2496 y 1748). Certificado: 708 y 848 ms (688 y 716). Comunidad:
      624 ms (620). Iguales dentro del ruido de la red; el LCP de Inicio lo marca la foto de Cloudinary.
    - **Panel en el servidor.** Se entra con el administrador de prueba. Las 7 listas de la web y los
      datos de contacto abren, y la subida a Cloudinary está habilitada. Un cambio en una pregunta
      frecuente se vio en Prevención en 6 de 6 peticiones seguidas (dos procesos de Gunicorn: la caché
      en disco se vacía para los dos). Al deshacerlo, la pregunta quedó igual.
    - **Arranque en frío (R8).** PENDIENTE.
- [ ] **T342 · P0** — El usuario lo prueba en el celular y crea una tarjeta con imagen desde el panel
  (CE-06).
  - Verificación: conformidad del usuario anotada.

## Fase 4 · Corte (después de la demo y con OK)

- [ ] **T350 · P0** — Copias programadas del volumen `portal-datos` activadas (PA-9); fusión final de
  `portal-certificados`; pruebas en verde.
  - Si la spec 006 (clave dinámica) ya entró en `portal-certificados`:
    - `templates/bomberil/consulta.html` puede tener un conflicto chico con el enlace a la política;
    - hay que portar a `portal/sitio/templates/sitio/paginas/` los textos que la 006 cambia en `web/`:
      - el párrafo de `#consulta-cedula` en `certificado-y-ventas.html` (cédula + clave por WhatsApp);
      - la finalidad de la consulta en `politica-de-datos.html` (clave temporal, registro de claves, la
        clave no queda legible).
    - Después de la fusión, `web/` ya no se usa: comparar con `git diff` lo que la 006 cambió allí.
- [ ] **T351 · P0** — **Paso A**:
  - fusionar en `main` sin tocar `web/` ni Caddy;
  - el servicio `portal-certificados` pasa a desplegar `main`;
  - ajustar las variables;
  - verificar.
- [ ] **T352 · P0** — **Paso B**: borrar `web/`, `noindex_temporal.py` y `build_pages.mjs`, y dejar Caddy
  con una redirección 302. Verificar y ensayar la vuelta atrás (CE-10).
- [ ] **T353 · P1** — A las 2 semanas estables: pasar a 301, borrar el servicio de prueba y avisar a la
  entidad de la URL nueva.

## Fase 5 · Documentación

- [ ] **T360 · P0** — Actualizar:
  - `CONTEXTO-DESARROLLO.md`: arquitectura, reglas de plantillas, el hash que reemplaza a `?v=N` y los
    gotchas nuevos;
  - `docs/02`, `03`, `04`, `05`, `06`, `08`, `09` y `10`;
  - `README.md`, `portal/README.md` y la memoria del proyecto.
- [ ] **T361 · P1** — `docs/11-guia-del-editor.md`: una guía corta para la entidad (cambiar el teléfono,
  subir un flyer, publicar en Comunidad, ocultar un servicio), con capturas.

## Fase 6 · Registro de verificación

| CE | Línea base | Fase 1 | Fase 2 | Prueba | ¿Cumple? |
|---|---|---|---|---|---|
| CE-01 texto visible | volcado de `main` 3cc5977 | solo cambios buscados | 1 cambio previsto (JSON-LD) | idéntico a la Fase 2 | |
| CE-02 arnés | 0 desbordes · 105 px · CLS 0 · 328 px | 88/88, igual | 88/88, igual | 88/88, igual | |
| CE-03 rutas y anclas | — | pruebas en verde | pruebas en verde | `curl` de las rutas OK | |
| CE-04 LCP / TTFB | 1,4 s / — (local: 1576 ms) | 1580 ms, CLS 0,078 | 1728 ms, CLS 0 | 1532–2092 ms, CLS 0 (estática 1748–2496) | |
| CE-05 WhatsApp en un lugar | — | — | prueba en verde | | |
| CE-06 tarjeta en < 5 min | — | — | — | | |
| CE-07 permisos | — | — | pruebas en verde | | |
| CE-08 indexación | — | pruebas en verde | pruebas en verde | | |
| CE-09 pruebas | ≈74 | 136 | 176 | 183 (con la spec 005) | |
| CE-10 corte y vuelta atrás | — | | | | |

---

## P2 · Después

- [ ] **T370** — Unificar el CSS del portal con el de la web (PA-7).
- [ ] **T371** — Direcciones limpias (`/servicios/`) con 301 desde `.html` (PA-10).
- [ ] **T372** — Guardar los formularios en el panel, con aviso legal (PA-6).
- [ ] **T373** — Subir video desde el panel.
- [ ] **T374** — Textos largos editables: misión, visión, política y textos de sección.
