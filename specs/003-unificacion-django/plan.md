# 003 · Web pública y portal en un solo Django — Plan

| | |
|---|---|
| **Spec** | [spec.md](spec.md) · **Tareas** [tasks.md](tasks.md) |
| **Rama** | `unificacion-django` (desde `portal-certificados` dd45f98) |
| **Supuestos** | Las respuestas recomendadas de spec §7. Si el usuario elige otra cosa, se corrige este plan antes de seguir. |

Mapa del punto de partida, verificado contra el código el 7 de diciembre de 2026: el portal tiene las
apps `cuentas`, `certificados` y `bomberil`, usa SQLite en `/data` (volumen `portal-datos`) y WhiteNoise
con `CompressedManifestStaticFilesStorage`. No define `MEDIA_ROOT` ni tiene `ImageField`, sirve el
inicio de sesión de establecimientos en `/` y un `robots.txt` con `Disallow: /`. La web son 11 HTML
estáticos que comparten cabecera, barra, menú y pie, con 35 tarjetas, unos 244 SVG en línea (42 formas)
y 20 recursos de Cloudinary.

---

## 1. Estrategia

1. **Paridad primero, contenido editable después.** En la Fase 1 las 11 páginas pasan a plantillas
   Django **con el contenido escrito en la plantilla**, tal cual. Así se demuestra que Django sirve una
   web idéntica antes de mover un solo texto a la base. En la Fase 2 se reemplaza el contenido fijo por
   el de los modelos, sección por sección, repitiendo la comprobación de paridad en cada paso.
2. **No se tocan las tablas del portal.** Todo lo nuevo va en una app nueva (`sitio`) con tablas
   propias. Volver atrás nunca exige deshacer migraciones de `cuentas`, `certificados` ni `bomberil`.
3. **El corte se hace en dos pasos** para que no haya ni un minuto con la web rota (§10).
4. **Se mide igual que en la spec 001**, con el mismo arnés y los mismos tamaños, y se suma una
   comparación de texto visible página por página.

## 2. Decisiones y su porqué

| | Decisión | Por qué | Spec |
|---|---|---|---|
| **D1** | App nueva `portal/sitio/`: vistas, modelos, plantillas, etiquetas y admin de la web. | Separa la web del portal; un solo lugar que revisar. | §3.1 |
| **D2** | Direcciones idénticas: `/`, `/quienes-somos.html`, …; `/index.html` redirige con 301 a `/`. | Cero enlaces rotos, incluidos los compartidos por WhatsApp. | HU-1, PA-10 |
| **D3** | El portal pasa a `/certificados/` con `include()` en `config/urls.py`. Las rutas viejas redirigen con 301. Los nombres de URL (`portal:login`…) no cambian. | No hay que tocar `certificados/urls.py` ni las vistas: cambia solo el prefijo. | HU-7, PA-1 |
| **D4** | `styles.css` y `main.js` se **copian** a `portal/static/sitio/` y se cargan con `{% static %}`. `web/` se borra recién en el corte (§10). | El hash de WhiteNoise reemplaza `?v=N`, y mientras no haya corte, `main` sigue sirviendo la web. | RNF-8 |
| **D5** | `sitio/base.html` propia, distinta de `templates/base.html` del portal. | Son dos diseños (styles.css y portal.css). Unificarlos es P2. | PA-7 |
| **D6** | Iconos: un catálogo generado desde `web/` (`sitio/iconos.py`, 23 iconos) y la etiqueta `{% icono "nombre" 20 %}`; en el admin, un desplegable con sus nombres. *(Ajuste del 16-dic: un diccionario en vez de un parcial por icono; los iconos reales eran 23, no ~42.)* | Nadie tiene que pegar SVG; el marcado queda igual al de hoy. | HU-3 |
| **D7** | Imágenes: se guarda el `public_id` de Cloudinary y la URL la arma `{% cld %}` con las mismas transformaciones de hoy. El admin sube el archivo a Cloudinary. | Se conservan `f_auto,q_auto`, `srcset`, el recorte `g_auto` y el peso actual. El volumen solo guarda la base. | PA-2 |
| **D8** | Texto del editor: se escapa siempre; el filtro `texto_simple` solo convierte `**negrita**`, `_{2}` en subíndice y los saltos de línea. | No se permite HTML libre, pero se respeta el formato que ya usan las tarjetas (`<strong>`, CO<sub>2</sub>). | RNF-7 |
| **D9** | Caché de página completa en `FileBasedCache` sobre `DATA_DIR/cache/paginas` (1 hora), que se vacía con señales al guardar o borrar contenido. *(Ajuste del 16-dic: un decorador propio en vez de `cache_page`, para no mandar `max-age` al navegador; la clave lleva `SITIO_INDEXABLE`, la URL canónica y `RAILWAY_DEPLOYMENT_ID`, para que tras desplegar ninguna página guardada apunte a un CSS con otro hash; con `DEBUG` no se guarda.)* | Gunicorn corre 2 procesos: una caché en memoria no se invalidaría en el otro. En disco la comparten. | RNF-3, HU-2 |
| **D10** | SQLite en modo WAL con `transaction_mode="IMMEDIATE"` (Django 5.2). | Con un editor escribiendo y visitantes leyendo se evitan los `database is locked`. | R2 |
| **D11** | `SITIO_INDEXABLE` (por defecto 0) controla el `noindex` y `robots.txt`; `SITIO_URL_CANONICA` (por defecto `https://bomberosrestrepo.org`) controla `canonical`, `og:url`, `sitemap` y JSON-LD. | Reemplaza `scripts/noindex_temporal.py`; abrir la indexación es una variable. | HU-8 |
| **D12** | `ConfiguracionSitio` reemplaza a `settings.ENTIDAD`. El procesador de contexto la lee de la base y, si la tabla todavía no existe, usa los valores de siempre (los `default` del modelo). *(Ajuste del 16-dic: sin caché propia, es una consulta de una fila; las páginas de la web ya van con la caché de D9. `settings.ENTIDAD` queda solo para el logo del portal.)* | Un solo lugar para teléfono, dirección, NIT y redes, también en el portal. | HU-2 |
| **D13** | Grupo «Editor de contenido» creado por migración de datos, con permisos solo sobre `sitio`. | No toca los roles del portal (`is_staff`, permisos de `bomberil`). | HU-6 |
| **D14** | Los formularios siguen abriendo WhatsApp desde `main.js`; ningún POST a Django desde la web. | Sin datos personales nuevos en la base; sin CSRF en páginas cacheadas. | PA-6 |
| **D15** | Las cabeceras que hoy pone Caddy pasan a Django: `Permissions-Policy` (middleware), `/favicon.ico` → Cloudinary (vista) y la 404 propia (`handler404`). `X-Frame-Options` queda en `DENY`. | El sitio no se enmarca a sí mismo; los iframes de Google Maps son de terceros y no les afecta. | RNF-5 |

## 3. Rutas finales

| Ruta | Qué sirve | Cambio |
|---|---|---|
| `/` | Inicio (`sitio:pagina`, slug `index`) | antes: login del portal |
| `/index.html` | 301 → `/` | nueva |
| `/quienes-somos.html` … `/politica-de-datos.html` | las 9 páginas restantes | iguales a hoy |
| `/robots.txt`, `/sitemap.xml` | según `SITIO_INDEXABLE` | `robots` antes era del portal |
| `/favicon.ico` | 301 → logo en Cloudinary | antes en Caddy |
| `/certificados/` | login de establecimientos (`portal:login`) | antes en `/` |
| `/certificados/mis-certificados/`, `…/certificado/<pk>/descargar/`, `…/cambiar-contrasena/`, `…/salir/` | portal | antes sin prefijo |
| `/mis-certificados/`, `/certificado/<pk>/descargar/`, `/cambiar-contrasena/`, `/salir/` | 301 → su ruta con prefijo | nuevas |
| `/consulta/`, `/consulta/resultados/`, `/consulta/certificado/<pk>/descargar/`, `/consulta/nueva/` | consulta por cédula (spec 002) | sin cambio |
| `/gestion/` (`ADMIN_URL`) | panel | sin cambio |
| `/salud/` | healthcheck sin base de datos | sin cambio |
| cualquier otra | 404 de la web (`sitio/404.html`) | antes en Caddy |

Anclas que deben seguir existiendo (CE-03): en quiénes somos `#mision #vision #lema #naturaleza
#principios #financiacion #equipo`; en certificado `#certificado #verificacion #tramite #descargar
#consulta-cedula #ventas #transparencia`; en prevención `#campanas #faq`; en voluntariado `#proceso
#formulario`; en Inicio `#inicio #servicios #quienes-somos #video #voluntariado #comunidad #prevencion
#contacto`.

## 4. Archivos afectados

**Nuevos**

```
portal/sitio/
  apps.py · urls.py · views.py · models.py · admin.py · forms.py · signals.py · middleware.py
  cloudinary.py                    subida y armado de URLs (D7)
  context_processors.py            configuración del sitio (D12)
  templatetags/sitio.py            icono, cld, texto_simple, json_ld
  migrations/0001_inicial.py · 0002_contenido_inicial.py · 0003_grupo_editor.py
  fixtures/contenido_inicial.json  contenido actual extraído de web/
  templates/sitio/base.html · 404.html · 500.html
  templates/sitio/paginas/<slug>.html     (11)
  templates/sitio/componentes/*.html      tarjeta, figura, publicacion, consejo, faq, migas,
                                          cta_voluntariado, cta_apoyo, info_card, jsonld_org
  iconos.py                               catálogo de iconos generado (D6)
  tests.py                                rutas, paridad, permisos, indexación, caché, texto_simple
portal/static/sitio/css/styles.css · js/main.js    copia de web/assets (D4)
scripts/auditoria/texto_visible.mjs                comparación de texto, ids y enlaces (CE-01, CE-03)
scripts/auditoria/estructura_html.py               comparación de etiquetas, clases, atributos y SVG
scripts/extraer_contenido.py                       una sola vez: web/*.html → fixture
```

**Cambian**

| Archivo | Cambio | Coordinación |
|---|---|---|
| `portal/config/settings.py` | `sitio` en `INSTALLED_APPS`, `CACHES`, SQLite WAL, `SITIO_*`, `CLOUDINARY_URL`, procesador de contexto, middleware, `LOGIN_URL` sin cambio de nombre | la sesión 002 no lo toca |
| `portal/config/urls.py` | `sitio.urls` en la raíz, portal bajo `certificados/`, redirecciones, `handler404/500` | ídem |
| `portal/templates/base.html` | logo y «Volver al sitio web» → `/`; datos desde la configuración | ídem |
| `portal/templates/bomberil/consulta.html` | enlace a la política → `{% url %}` | avisar a la sesión 002 |
| `portal/cuentas/admin.py` | `aviso_credenciales`: la URL entregada pasa a `/certificados/` | **la sesión 002 lo está editando**: esperar su commit |
| `portal/requirements.txt` | `cloudinary` (si PA-2 A) | — |
| `portal/.env.example`, `portal/README.md` | variables nuevas; `SITIO_WEB` sale | — |
| `Dockerfile`, `Caddyfile`, `railway.json` (raíz) | en el corte, paso B: Caddy solo redirige | §10 |

**Se borran en el corte**: `web/` (paso B), `scripts/noindex_temporal.py`, `scripts/build_pages.mjs` (ya
desactualizado: dirección vieja y sin el ítem «Certificados»).

## 5. Modelo de datos (app `sitio`)

Todos llevan `orden` (entero) y `visible` (sí/no) cuando son listas, y `actualizado_en`.

| Modelo | Campos | Prioridad | Notas |
|---|---|---|---|
| `ConfiguracionSitio` (una sola fila) | nombre corto, nombre legal, NIT, año de fundación, teléfono visible, teléfono E.164, WhatsApp E.164, correo, dirección (2 líneas), municipio, departamento, latitud, longitud, URL del mapa, Facebook, Instagram, horario (opcional), lema, imagen OG por defecto y su alt | P0 | No se puede crear otra ni borrar. Alimenta la barra, el pie, el contacto, el JSON-LD de la organización y el `ENTIDAD` del portal. *(Construida con lo que la web usa hoy: nombre, razón social, NIT, año, teléfono, WhatsApp, correo, dirección, barrio, coordenadas, mapa y redes; el E.164 se calcula. Horario, lema e imagen OG por defecto quedan fuera: la web no los muestra desde la configuración.)* |
| `Tarjeta` | grupo (servicios, naturaleza, principios, financiación, ventas, donaciones), icono, destacada, nombre, nombre en Inicio (opcional), mostrar en Inicio, entrada, puntos (uno por línea), imagen, recorte (afiche 3:4 o foto 3:2), alt, texto y URL del botón, estilo del botón | P0 | Las 29 de hoy (el plan estimaba 35). En Inicio el botón es siempre «Ver todos los servicios». Si al extraer aparece texto distinto entre Inicio y Servicios, se agregan campos `*_inicio` opcionales (T331). |
| `Publicacion` | título, texto, tipo de medio (foto o video), recurso, alt, etiqueta (institucional o comunidad), fecha (opcional), mostrar en Inicio | P0 | 4 en Comunidad (sin enlace); 3 de ellas marcadas «mostrar en Inicio» (enlazadas, con fecha). |
| `ImagenGaleria` | galería (campañas o comunidad), recurso, tipo, alt, etiqueta accesible | P0 | 6 en prevención y 8 en comunidad. |
| `ImagenDestacada` (filas fijas) | lugar (lista cerrada: 9), recurso, alt, insignia (texto, opcional) | P1 | Las 9 imágenes `framed` de las secciones partidas, como el afiche del certificado. No se crean ni se borran; solo se cambian. |
| `Consejo` | icono, título, texto, texto en Inicio (opcional), mostrar en Inicio | P1 | 3 en Inicio y 6 en prevención. |
| `PreguntaFrecuente` | pregunta, respuesta | P1 | Una sola fuente para el `<details>` y el JSON-LD. La 4.ª hoy difiere entre los dos; se iguala al texto visible. |
| `Pagina` (filas fijas) | slug, título, descripción, título OG, descripción OG, imagen OG y alt, texto de migas, prioridad en el sitemap | P1 | 11 filas. `lastmod` sale de `actualizado_en` del contenido de esa página. |

Quedan **fijos en plantilla**: estructura del menú y del pie, héroes (con su `preload`/`srcset`), las 4
cifras (no se inventan; los años se calculan), misión, visión y lema, la política de datos, los pasos de
trámite y de voluntariado, las listas de verificación y requisitos, los títulos de sección, los
formularios y la 404. Editar esos textos es la tarea P2 T374.

## 6. Plantillas

- `sitio/base.html`: `<html lang="es-CO">`; el `<script>` que añade `.js` **antes** del CSS; bloques
  `title`, `meta_description`, `canonical`, `og`, `robots`, `extra_head`, `jsonld_extra`, `migas`,
  `contenido`. `aria-current="page"` sale de `pagina.slug`. `main.js` con `defer` al final.
- La vista genérica recibe el slug desde una **lista blanca** (las 10 páginas), carga la `Pagina` y el
  contenido de esa página en una sola pasada (`prefetch` por grupo) y renderiza
  `sitio/paginas/<slug>.html`.
- Componentes con `{% include … with … only %}`: el marcado de `.tile-item > .tile` con su
  `.tile__detail` oculto se respeta **exacto**, porque `main.js` lo clona en el `<dialog>`.
  `data-reveal-delay` sale de `forloop.counter0` (0/40/80…).
- JSON-LD con `json.dumps` escapando `<`, `>` y `&`, nunca concatenando texto.
- `wa.me/?text=` con `urlencode`.
- Los estilos en línea de la 404 se conservan en v1 (paridad); pasarlos a clases es la T114 de la spec 001.

Ganchos de `main.js` que las plantillas no pueden romper: `#year`, `[data-years-since]`, `#topbar`,
`#site-header`, `.nav[data-open]`, `#navToggle`, `#navMenu`, `#navClose`, `#navScrim`, `.reveal` y
`data-reveal-delay`, `.stat__num[data-count|data-suffix|data-plain]`, `#video .video__el`, `#videoPlay`,
`.tile-item .tile .tile__icon(--accent) .tile__label .tile__detail`, `form[data-whatsapp][data-asunto]
[data-success]`. Desde el 7-dic el menú es hamburguesa en todos los anchos (`MOBILE_NAV = 'all'`) y su
panel incluye el grupo «Accesos» (`.nav__access`), que en Django enlaza con `{% url %}`.

## 7. Panel (`/gestion/`)

- Sección «Contenido de la web» con nombres y ayudas en español. Ejemplo: «Puntos: uno por línea.
  Escriba \*\*así\*\* para poner negrita».
- Listas con miniatura, `orden` y `visible` editables desde la lista, filtro por grupo o página y un
  enlace «Ver en la web» a la página y ancla de cada elemento.
- `ConfiguracionSitio`, `Pagina` e `ImagenDestacada` sin «añadir» ni «borrar».
- Campo de imagen: **subir archivo** (JPG, PNG o WebP, ≤ 10 MB, se valida la firma) o **escribir un
  `public_id` existente**. Se sube a `bomberos-restrepo/contenido/` y se muestra la vista previa. Sin
  `CLOUDINARY_URL` configurada, el campo de subida se desactiva con un aviso y el resto funciona.
- Video: en v1 solo por `public_id` (los 2 videos actuales). Subir video desde el panel es la P2 T373.

## 8. Indexación y SEO

| `SITIO_INDEXABLE` | Páginas públicas | `robots.txt` | `sitemap.xml` |
|---|---|---|---|
| `0` (hoy) | `noindex, follow` | `User-agent: *` / `Disallow: /` | se sirve, pero sin línea `Sitemap:` en robots |
| `1` (con dominio) | indexables | `Disallow:` `/certificados/`, `/consulta/`, `/gestion/`, `/salud/` + `Sitemap:` | las 9 páginas públicas |

`politica-de-datos.html` y la 404 llevan siempre `noindex`. El portal y la consulta llevan siempre
`noindex, nofollow` (su `base.html` ya lo hace).

## 9. Seguridad y roles

- Se conservan todas las cabeceras del portal (HSTS, cookies seguras, COOP, nosniff, Referrer-Policy).
- **HSTS lleva `preload` + `includeSubDomains`**: antes de conectar el dominio raíz hay que confirmar que
  todos sus subdominios irán por HTTPS (R7).
- El freno de intentos en `/gestion/login/` lo implementa la sesión 002 (T5/R3). Es requisito del corte,
  porque se suman cuentas de editor.
- Las cuentas de editor son `Usuario` con `is_staff`, el grupo «Editor de contenido» y
  `es_administrativo` marcado. *(Ajuste del 16-dic: el plan decía «sin `es_administrativo`», pero ese
  campo no da ningún permiso; solo separa al personal de los establecimientos. Sin él, el editor
  saldría como establecimiento, que es justo el riesgo R6.)* Se comprueba que no aparezcan en las
  listas de establecimientos (R6).
- `CLOUDINARY_URL` solo como variable de Railway, nunca en el repositorio ni en `.env.example` con valor.

## 10. Despliegue

**Prueba (PA-4, con OK del usuario).** Servicio temporal en el mismo proyecto de Railway:

- rama `unificacion-django`, raíz `/portal`;
- volumen propio pequeño y `DEBUG=0`;
- `SECRET_KEY` nueva y `ALLOWED_HOSTS` con `healthcheck.railway.app` y su dominio;
- `CLOUDINARY_URL`, `SITIO_INDEXABLE=0` y `ADMIN_*` para crear el superusuario.

El contenido entra solo por la migración `0002`. El usuario lo prueba en el celular y en el panel. Se
borra después del corte.

**Corte (después de la demo y con OK).**

- **Paso A**: se fusiona `portal-certificados` en la rama, se fusiona la rama en `main` **sin tocar
  `web/` ni Caddy**, y el servicio `portal-certificados` pasa a desplegar desde `main` (raíz `/portal`,
  watch `/portal/**`). Se ajustan las variables (`SITIO_URL_CANONICA`, `CLOUDINARY_URL`; `SITIO_WEB`
  sale) y se verifica con el arnés. En este punto las dos URL funcionan: la estática y la nueva.
- **Paso B**: un commit en `main` borra `web/` y deja el `Caddyfile` en
  `redir https://<url-django>{uri} 302`. Se usa 302 y no 301 para poder volver atrás sin que los
  navegadores guarden la redirección. A las dos semanas estables pasa a 301.
- **Vuelta atrás** (HU-9, menos de 10 min):
  - el servicio Caddy hace *Rollback* al despliegue estático anterior;
  - el servicio Django vuelve a la rama `portal-certificados`.
  - Las tablas nuevas de `sitio` se quedan en la base sin molestar, porque el código viejo no las lee.
  - Se ensaya una vez en la prueba.

El servicio Django tiene «dormir sin tráfico» activo como el estático. Si arrancar en frío tarda más de 5
s, se decide con el usuario si se apaga (R8).

## 11. Verificación

1. `scripts/auditoria/texto_visible.mjs`: por CDP, abre cada página en la web estática (línea base) y en
   Django. Compara el `innerText` normalizado, la lista de `id` y la lista de `href`. Para CE-01 y CE-03,
   el diff debe salir vacío.
2. El arnés de la spec 001 (88 combinaciones) contra Django local y contra la prueba (CE-02). `perf.mjs`
   contra la prueba (CE-04).
3. `manage.py test`: las ≈74 pruebas del portal (con las rutas nuevas) y pruebas de `sitio`:
   - cada ruta y cada redirección;
   - la 404;
   - robots y sitemap en los dos modos;
   - el cambio de WhatsApp propagado (CE-05);
   - los permisos (CE-07);
   - el escape de `texto_simple`;
   - la invalidación de la caché.
4. Prueba manual del usuario en celular y en el panel (CE-06).

## 12. Riesgos

| | Riesgo | Mitigación |
|---|---|---|
| R1 | `web/` en `main` cambia mientras se porta y las plantillas quedan atrás. | Congelar `web/` salvo urgencias; `texto_visible.mjs` contra `main` antes del corte detecta la diferencia. |
| R2 | `database is locked` con editor y visitantes a la vez. | D10 (WAL + IMMEDIATE) y caché de página (D9). |
| R3 | La caché no se invalida en el otro proceso de gunicorn. | D9: caché en disco compartida. Prueba de invalidación. |
| R4 | Durante el corte, Caddy redirige antes de que Django sirva la web. | Corte en dos pasos (§10). |
| R5 | Un 301 queda guardado en los navegadores y estorba una vuelta atrás. | 302 las dos primeras semanas. |
| R6 | Las cuentas de editor aparecen como establecimientos. | Revisar filtros y listas de `UsuarioAdmin`; prueba. |
| R7 | HSTS `preload` + `includeSubDomains` compromete todo el dominio a HTTPS. | Revisarlo antes de conectar el dominio. |
| R8 | El arranque en frío de Django tras dormir es más lento que el de Caddy. | Medirlo en la prueba y decidir con el usuario. |
| R9 | Fuga de `CLOUDINARY_URL`. | Solo en Railway; nunca en el repositorio ni en los logs. |
| R10 | XSS desde el panel. | D8: escape siempre y marcas mínimas; pruebas. |
| R11 | Choques con la sesión 002, que sigue trabajando en `portal-certificados`. | Fusionar su rama en la nuestra (sin rebase) y avisar antes de tocar los archivos de §4 que comparte. |
| R12 | Coste del servicio de prueba. | Volumen mínimo; se borra tras el corte. |
| R13 | La base guarda ahora también el contenido de la web y no tiene copias. | PA-9: copias programadas de Railway antes del corte. |

## 13. Esfuerzo estimado

| Fase | Horas |
|---|---|
| 0 · Línea base y coordinación | 1–2 |
| 1 · Paridad | 8–10 |
| 2 · Contenido editable | 10–12 |
| 3 · Prueba en Railway | 1 + la prueba del usuario |
| 4 · Corte | 1–2 |
| 5 · Documentación | 2 |
