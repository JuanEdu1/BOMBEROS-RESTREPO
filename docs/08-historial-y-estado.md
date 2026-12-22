# 08 · Historial y estado

> Corte: 6 de diciembre de 2026. Fuente: `git log --all`, `git branch -a`,
> `git log main..portal-certificados` y `git diff main..portal-certificados`. Hora de los commits:
> Colombia (UTC−5).

## Ramas

> **Al 21 de diciembre de 2026** (la tabla de abajo conserva el corte del 6 de diciembre):
>
> | Rama | Último commit | Estado |
> |---|---|---|
> | `main` | `3cc5977` | Sitio publicado; el push despliega. |
> | `portal-certificados` | `5b981ed` | Portal publicado con las specs 002, 004 y 005; incluye `main` hasta el 16 de diciembre. |
> | `unificacion-django` | `5e9460e` (subida; worktree `.claude/worktrees/unificacion-django`) | Spec 003, Fases 1 y 2, con la spec 005 ya fusionada; 183 pruebas. Sin servicio que la publique. |
>
> Detalle y siguiente paso en [00 · Empezar aquí](00-empezar-aqui.md).

| Rama | Último commit | Fecha | Estado |
|---|---|---|---|
| `main` (y `origin/main`) | `9747ebd` Tarjetas de servicios: tiles compactos con ventana de detalle | 2026-08-02 | Rama principal. El push a `main` despliega el sitio en Railway. |
| `portal-certificados` (y `origin/portal-certificados`) | `9c31e6d` Cuestionario legal para la entidad, previo a términos y condiciones | 2026-08-03 | Dos commits por delante de `main`, ninguno por detrás. Sin fusionar. Rama de trabajo actual. |

Las ramas locales coinciden con las remotas (comprobado con `git ls-remote` el 2026-12-06). Entre el
3 de agosto y el 6 de diciembre de 2026 **no hay commits**.

## Cronología por hitos

### Hito 1 · Primera versión del sitio (29–30 de junio de 2026)

| Commit | Fecha | Qué cambió |
|---|---|---|
| `1cd90f8` | 2026-06-29 | **Landing page + despliegue en Railway con Caddy.** Sitio estático en `web/`, accesible y responsive, media en Cloudinary, mapa real y `geo` en JSON-LD. Dockerfile, Caddyfile, `railway.json`, `.dockerignore`. `PLAN-DE-ACCION.md`, `CONTEXTO-DESARROLLO.md`, `README.md` y el script de subida a Cloudinary. |
| `c6a94db` | 2026-06-30 | Menú: evita el salto de línea de «Quiénes somos» y sube el punto de corte del menú a 1080 px (luego pasó a 1280 px). **Quita la mención de la sobretasa del 7 %.** |
| `981784e` | 2026-06-30 | **Páginas internas**: quiénes somos, servicios, voluntariado, donaciones, prevención, comunidad, contacto, política de datos. Generadas con un shell común (`scripts/build_pages.mjs`). Componentes nuevos (page-hero, migas, formularios, pasos, checklist, galería, FAQ, copybox, prose). Formularios por WhatsApp. |
| `b647ad5` | 2026-06-30 | CSS: escala vertical más compacta en escritorio (`--space-7/8/9` → 40/52/72) y títulos más contenidos; corrige el teléfono invisible en bandas CTA claras. |
| `5982b8f` | 2026-06-30 | Quita la foto de fondo del banner de las 8 páginas internas: queda la franja navy con chevrons. |

### Pausa (julio de 2026)

Sin commits. La entidad entregó en julio los flyers nuevos y los datos legales (según
`CONTEXTO-DESARROLLO.md` §4 y §5).

### Hito 2 · Datos reales, correcciones y endurecimiento del despliegue (2 de agosto de 2026)

| Commit | Hora | Qué cambió |
|---|---|---|
| `59eb8ba` | 19:47 | Ignora `Conten_nuevo/` en git y Docker; el script de subida ya no pisa URLs buenas con intentos fallidos. |
| `0488155` | 19:48 | **Corrige el menú móvil** (la topbar pasa a `--z-overlay`; el scrim tapaba el panel), los contadores (el 0 se escribe al iniciar la animación), el video y los formularios (el consentimiento entra en el mensaje). `run()` con try/catch por bloque. Paridad hover/foco en 13 componentes, `minmax(0,1fr)`, iconos sociales de 44 px. **Punto de corte del menú a 1280 px.** |
| `55e02a2` | 19:49 | **Datos oficiales de la entidad** en las 10 páginas: NIT, razón social, dirección Calle 10 #2A, teléfono 310 399 7890, correo. Misión y visión 2030 oficiales, principios Honor-Abnegación-Disciplina. **Nueva página `certificado-y-ventas.html`** (entra al menú como «Certificados»). Flyers nuevos en Prevención. **`404.html`**. Retira 27 marcas «en confirmación» visibles. Años de servicio calculados en tiempo de ejecución. JSON-LD idéntico y completo, `FAQPage`, `Service`. |
| `63ac01c` | 19:49 | Caddy: **cabeceras de seguridad** (HSTS, X-Frame-Options, Permissions-Policy), `handle_errors` con la 404 propia, redirección de `/favicon.ico`. Sitemap con la página nueva y `lastmod`. README con los pasos del dominio. |
| `e758e11` | 19:49 | Actualiza `CONTEXTO-DESARROLLO.md` (datos confirmados, catálogo de 14 slugs nuevos, decisiones técnicas, pendientes). |
| `71d4c2c` | 20:01 | Caddy: las cabeceras de seguridad también en la página de error (snippet importado en los dos bloques). Verificado con Caddy 2.11.4. |
| `1d996d2` | 20:23 | **Corrige el envío de formularios**: `window.open(..., 'noopener')` devuelve `null` siempre y el sitio sacaba al visitante. Botón del pie de servicios a ancho completo en móvil. |
| `9ab90ee` | 21:47 | **Bloqueo de indexación temporal**: `Disallow: /` y `noindex, follow` en las 9 páginas públicas; script `scripts/noindex_temporal.py`. |
| `9747ebd` | 22:26 | **Tiles compactos con ventana de detalle** (`<dialog>`) en 35 tarjetas de Inicio, Servicios, Certificados, Donaciones y Quiénes somos. Retira `.card--service` y `.grid--services`. Sube los assets a `?v=3`. |

### Hito 3 · Portal de certificados y cuestionario legal (3 de agosto de 2026, solo en `portal-certificados`)

| Commit | Hora | Qué cambió |
|---|---|---|
| `463212d` | 01:58 | **Portal de certificados** en `portal/` (Django): panel administrativo, alta de cuenta y certificado en una pantalla, acceso por NIT o cédula, archivos privados, bitácora de descargas, bloqueo tras 8 intentos. 27 pruebas, Dockerfile y `railway.json`. Bloque `#descargar` en `certificado-y-ventas.html`. Añade `.gitattributes`, entradas nuevas en `.gitignore`, sección 8-bis en `CONTEXTO-DESARROLLO.md` y mención en `README.md`. |
| `9c31e6d` | 01:59 | `PREGUNTAS-LEGALES-CLIENTE.md`: mensaje corto de 9 preguntas para WhatsApp y cuestionario completo, cada pregunta con el supuesto que se escribe si la entidad no responde. |

### Hito 4 · Adopción de SDD (6 de diciembre de 2026, sin commit al momento de escribir)

Se crean `docs/` (esta documentación) y `specs/` (especificaciones). Nada de esto está commiteado aún.

### Hito 5 · Certificado bomberil por cédula (7 de diciembre de 2026, rama `portal-certificados`)

Añadido el 7 de diciembre de 2026; el resto de este documento conserva el corte del 6.

| Commit | Hora | Qué cambió |
|---|---|---|
| `3c9a758` | 00:28 | `specs/002-certificado-bomberil/reunion.html`: guía para la reunión con la entidad, usable en celular y PC. |
| `a2d6261` | 00:39 | Spec, plan y tareas de la 002, y `specs/README.md`. |
| `af7c137` | 00:43 | **App `portal/bomberil/`**: cursos y certificados en el panel, consulta en `/consulta/` solo con el documento y sin cuenta, descarga autorizada por la sesión, freno por IP, campo trampa, revisión del contenido del archivo y registros con purga a 90 días. 47 pruebas nuevas (74 en total). `clearsessions` en el arranque. Tarjeta en el login del portal, bloque `#consulta-cedula` en `certificado-y-ventas.html`, finalidad nueva en `politica-de-datos.html` y sección 9 del cuestionario legal. |
| `a3475e3` | 00:43 | Fusión de `main` (hasta `8910534`, rediseño mobile-first y esta carpeta `docs/`) en `portal-certificados`, sin conflictos. |

## Qué hay en `portal-certificados` que no está en `main`

`git diff --stat main..portal-certificados`: 51 archivos, 3718 inserciones, 1 borrado.

| Ruta | Cambio |
|---|---|
| `portal/` (45 archivos) | Aplicación Django completa: `config/`, `cuentas/`, `certificados/` (con migraciones y pruebas), `templates/`, `static/portal/css/portal.css`, `Dockerfile`, `railway.json`, `requirements.txt`, `.env.example`, `.dockerignore`, `README.md`, `manage.py`. |
| `web/certificado-y-ventas.html` | +17 líneas: bloque `#descargar` con el botón a `https://certificados.bomberosrestrepo.org/`. |
| `PREGUNTAS-LEGALES-CLIENTE.md` | Archivo nuevo (266 líneas). |
| `CONTEXTO-DESARROLLO.md` | +28 líneas: sección 8-bis (portal) y pendientes técnicos del portal. |
| `README.md` | Mención del portal y estructura actualizada. |
| `.gitignore` | `*.sqlite3` y `portal/.data/`. |
| `.gitattributes` | Archivo nuevo: LF obligatorio en `Dockerfile` y `*.sh`. |

Desde el 7 de diciembre de 2026 la rama suma la spec 002 (hito 5): `portal/bomberil/`,
`portal/templates/bomberil/`, `specs/002-certificado-bomberil/`, el bloque `#consulta-cedula`, la
finalidad nueva de la política de datos y la sección 9 del cuestionario. Ya incluye todo `main`, así
que la fusión inversa no tiene conflictos pendientes. `git diff --stat origin/main..a3475e3` (justo
después de esa fusión): 69 archivos, 7119 inserciones, 1 borrado.

**Antes de fusionar en `main`** hay que tener en cuenta que el push a `main` despliega el sitio y que los
botones «Entrar al portal de certificados» y «Consultar mi certificado» quedarían publicados apuntando a
un subdominio que aún no existe. Opciones: desplegar primero el portal y conectar el subdominio, o
fusionar ocultando o adaptando esos bloques. Decisión: **Por confirmar**.

## Estado actual por área

| Área | Estado |
|---|---|
| Sitio público | Completo para una primera publicación. Contenido real salvo los pendientes de la entidad. |
| Publicación | En la URL provisional de Railway con bloqueo de indexación. |
| Dominio | No comprado a agosto de 2026; hoy **Por confirmar**. |
| Portal | Código terminado y probado (118/118 el 2026-12-17, con la solicitud del certificado de la spec 004 y la apariencia del panel de la spec 005), con la consulta del certificado bomberil por cédula construida sobre supuestos pendientes de confirmar con la entidad. Sin fusionar en `main`. Desplegado en Railway el 7 de diciembre de 2026 desde la rama `portal-certificados` (URL provisional); la solicitud del certificado salió el 16 de diciembre. |
| Legal | Política de datos como texto modelo; términos y condiciones a la espera del cuestionario. |
| Proceso | SDD en uso (specs 001 a 005). El porte del sitio a Django es la spec 003: Fases 1 y 2 hechas en `unificacion-django` (17 de diciembre de 2026; subida el 21 con la spec 005 fusionada); la Fase 3 (servicio de prueba) espera el OK del usuario. |

## Documentos desfasados frente al código

| Documento | Qué dice | Qué hay en el código |
|---|---|---|
| `portal/README.md` línea 89 y `CONTEXTO-DESARROLLO.md` línea 263 | 25 pruebas | 27 pruebas (y el commit `463212d` ya decía 27). **Corregido el 7 de diciembre de 2026**: los dos dicen ahora 74, con la consulta por cédula. |
| `CONTEXTO-DESARROLLO.md` líneas 113–114 | `importancia-del-extintor-flayer` e `importancia-del-botiquin-flayer` «sin uso» | Se usan en `certificado-y-ventas.html` y `comunidad.html`. |
| `CONTEXTO-DESARROLLO.md` línea 37 | `main.js`: navbar, menú, contadores, reveal, video, formularios | También el bloque `tiles` (ventana de detalle), añadido en `9747ebd`. |
| `CONTEXTO-DESARROLLO.md` línea 84 | Archivo 600–800, Inter 400/500/600 | El HTML carga Archivo 500–900 e Inter 400–700. |
| `README.md` línea 23 | `scripts/` = subida de media a Cloudinary | También `noindex_temporal.py` y el obsoleto `build_pages.mjs`. |
| `README.md` (rama `main`) | No menciona el portal | El portal solo existe en `portal-certificados`; coherente con su rama. |
| `PLAN-DE-ACCION.md` | Django monolítico, AOS, Render, fuentes auto-alojadas, formularios en BD, mapa de sitio distinto, dirección y teléfono incorrectos, sobretasa del 7 % | Ver [01](01-vision-y-alcance.md#diferencias-con-el-plan-de-acción), [02](02-arquitectura.md#diferencias-con-el-plan-de-acción) y [07](07-datos-de-la-entidad.md#datos-incorrectos-que-no-deben-reaparecer). |
| `design/paleta-de-colores.html` | Teléfono 310 311 8280, tokens de éxito/alerta, modo oscuro | Artefacto de junio de 2026; nada de eso está en el sitio. |
| `scripts/build_pages.mjs` | Genera las páginas internas | Obsoleto: lee fragmentos de una carpeta temporal de una sesión antigua que ya no existe, tiene el menú viejo (sin «Certificados») y los datos de contacto incorrectos. Las páginas se editan a mano desde agosto. |
