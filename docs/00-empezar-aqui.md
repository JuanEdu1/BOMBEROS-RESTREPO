# 00 · Empezar aquí — estado y siguiente paso

> Corte: **21 de diciembre de 2026**. Documento de traspaso entre sesiones de trabajo: qué está publicado,
> dónde está cada cosa, qué sigue y qué reglas no se negocian. Se actualiza al cerrar cada sesión; el
> detalle vive en los demás documentos de `docs/` y en `specs/`.

## En seis líneas

1. El **sitio web** (estático, `web/`) y el **portal de certificados** (Django, `portal/`) están publicados
   en Railway, en direcciones provisionales y sin dominio propio.
2. El portal ya tiene la **consulta del certificado bomberil por cédula** (spec 002), la **solicitud del
   certificado** cuando no aparece (spec 004) y el **panel rediseñado** en `/gestion/` (spec 005).
3. La **unificación** (spec 003: la web servida por el mismo Django y su contenido editable desde el
   panel) tiene las Fases 1 y 2 terminadas y ya incluye el panel nuevo, en la rama `unificacion-django`
   (subida, 183 pruebas en verde). Ningún servicio la publica todavía.
4. **Siguiente paso de la 003:** con OK del usuario, el servicio de prueba en Railway (T340). **La meta
   de producción es esta versión unificada**, con el dominio `bomberosrestrepo.org`.
5. **En curso en otra sesión:** spec 006, «clave dinámica» para descargar el certificado bomberil (rama
   `clave-dinamica`; ver «Trabajo en paralelo»).
6. Siguen abiertos: cambiar la clave provisional del panel, activar copias de seguridad y confirmar
   supuestos con la entidad.

## Qué está publicado

| Servicio | Dirección | Se despliega con | Último despliegue |
|---|---|---|---|
| Sitio web (Caddy) | <https://bomberos-restrepo-production.up.railway.app/> | push a `main` | `3cc5977` (menú con accesos al portal y al panel) |
| Portal (Django) | <https://portal-certificados-production.up.railway.app/> | push a `portal-certificados` que toque `portal/**` | `46f87b1` (spec 005), despliegue `1dd07212`, 17 de diciembre de 2026, SUCCESS |

Rutas del portal: `/` (establecimientos), `/consulta/` (certificado por cédula), `/consulta/solicitar/`
(solicitud), `/gestion/` (panel), `/salud/` (healthcheck de Railway). Las dos direcciones respondían 200 el
21 de diciembre de 2026.

Datos en producción el 17 de diciembre de 2026: 0 certificados bomberiles, 0 de establecimientos, 0
solicitudes y 18 consultas en 30 días. Los datos de la demo se borraron (spec 002, T-18).

## Ramas

| Rama | Último commit | Dónde | Estado |
|---|---|---|---|
| `main` | `3cc5977` | remoto y local | Sitio publicado. **Un push aquí despliega el sitio.** |
| `portal-certificados` | `420c6a0` | remoto = local (checkout principal) | Portal publicado. Incluye `main` hasta el 16 de diciembre. **Un push que toque `portal/` despliega el portal**; si solo toca `docs/` o `specs/`, Railway lo salta. |
| `unificacion-django` | `5e9460e` | remoto = local, worktree `.claude/worktrees/unificacion-django` | Spec 003, Fases 1 y 2, más la spec 005 (`22a8eba`) y los accesos de la web en la portada del panel (`5e9460e`, 21 de diciembre de 2026, 183 pruebas en verde). Ningún servicio la despliega. |
| `clave-dinamica` | `420c6a0` al crearse | solo local, worktree `.claude/worktrees/clave-dinamica` | Spec 006 (clave dinámica), en construcción en otra sesión desde el 21 de diciembre de 2026. Sacada de `origin/portal-certificados`. |

En el checkout principal hay un cambio del usuario sin confirmar: una «N» suelta antes del título de
`specs/002-certificado-bomberil/plan.md`. No se incluye en ningún commit ni se revierte sin preguntar.

## Siguiente paso, en orden

### Trabajo en paralelo (21 de diciembre de 2026)

Otra sesión trabaja a la vez. Según sus mensajes de coordinación:

- **Spec 006, «clave dinámica».** Para descargar el certificado bomberil, la persona pone su cédula y
  una **clave que genera el personal en el panel** y le manda por WhatsApp. La clave dura **72 horas** y
  sirve para varias descargas; si se genera otra, la anterior deja de servir. Rama `clave-dinamica`,
  worktree `.claude/worktrees/clave-dinamica`, sacada de `origin/portal-certificados` en `420c6a0`. Al
  escribir esto la carpeta `specs/006-…` aún no existía en esa rama.
- **Dominio.** El usuario está comprando `bomberosrestrepo.org` en Cloudflare. La meta de producción es
  la **versión unificada** (spec 003), no el portal y el sitio por separado.

Antes de seguir, revisar `git worktree list`, `git log --all --oneline -15` y `specs/` en cada rama para
no duplicar ni pisar ese trabajo. Si la 006 entra en `portal-certificados`, habrá que traerla también a
`unificacion-django` antes del corte.

### Spec 003

Hechos el 21 de diciembre de 2026 por otra sesión: la spec 005 ya está en `unificacion-django`
(`22a8eba`, fusión sin conflictos) y la portada del panel ofrece los accesos de la web; la sección
«Contenido de la web» va después de las cuentas en la navegación (`5e9460e`, 183 pruebas). Las pruebas
del worktree se corren con el Python del checkout principal (el worktree no tiene `.venv`):
`DEBUG=1 ../../../portal/.venv/Scripts/python.exe manage.py test` desde `portal/`.

1. **Revisar con capturas** los formularios de la app `sitio` (imágenes, listas ordenables) con el tema
   del panel, en claro, oscuro y a 390 px, si no se hizo.
2. **Pedir OK** para crear el **servicio de prueba** en Railway (spec 003,
   T340). Luego T341 (arnés contra la URL de prueba) y T342 (el usuario lo prueba en el celular y crea una
   tarjeta con imagen).
3. Antes del corte (T350 y siguientes): **copias de seguridad** del volumen `portal-datos` (PA-9, función
   de pago de Railway; necesita OK) y la fusión final. El corte va en dos pasos con redirección (plan de la
   spec 003, §10).

## Decisiones que esperan al usuario

| Decisión | Dónde |
|---|---|
| OK para crear el servicio de prueba de `unificacion-django` | spec 003, T340 |
| OK para activar copias de seguridad (plan de pago de Railway) | spec 003, PA-9; [09](09-pendientes-y-riesgos.md), T4 |
| Conectar el dominio (el usuario lo estaba comprando en Cloudflare el 21 de diciembre de 2026); con la versión unificada el subdominio de T2 podría sobrar | [09](09-pendientes-y-riesgos.md), T1 y T2 |
| Cuándo fusionar en `main` (publica el sitio y la política de datos nueva) | [09](09-pendientes-y-riesgos.md), T3 |

## Pendientes con la entidad

- Supuestos de la solicitud (spec 004, PA-3 a PA-7): sin costo, sin plazo prometido, solo personas,
  retención de 180 días de las solicitudes cerradas y texto nuevo de la política de datos.
- Supuestos de la consulta por cédula (spec 002, PA-1 a PA-8), autorización del titular incluida.
- Contenido, medios y cuestionario legal: [09](09-pendientes-y-riesgos.md#pendientes-con-la-entidad).

## Pendientes técnicos destacados

| Pendiente | Prioridad | Nota |
|---|---|---|
| Cambiar la **clave provisional** del superusuario del panel | Alta | Se le dio al usuario en el chat; no está en el repositorio ni debe estarlo. Se cambia en «Cambiar contraseña», arriba a la derecha del panel. |
| **Copias de seguridad** de la base del portal | Alta | Hoy no hay. |
| Borrado en lote: los **PDF quedan en el disco** | Alta | [09](09-pendientes-y-riesgos.md), T22; spec 002, T-19. |
| La actividad reciente de la portada del panel muestra «hace 1 día,12 horas» (sin espacio tras la coma) | Baja | Formato de `timesince` en `templates/admin/index.html`. |

La lista completa está en [09](09-pendientes-y-riesgos.md).

## Reglas de trabajo que no se negocian

- **Commit y push solo cuando el usuario lo pide.** Los commits llevan rutas explícitas, nunca
  `git add -A` ni `git add .`, y terminan con la línea `Co-Authored-By` que indique la sesión.
- **Un push a `portal-certificados` que toque `portal/` sale a producción; un push a `main` publica el
  sitio.** Ninguno de los dos sin OK.
- **El repositorio es público:** nada de claves, `SECRET_KEY`, `CLOUDINARY_URL` ni contraseñas en el
  código o en los documentos. Las variables secretas viven solo en Railway. `.env` no se versiona.
- **Specs primero** (`specs/NNN-nombre/{spec,plan,tasks}.md`); al cerrar, se marcan las tareas y se
  actualiza `docs/`. Solo el usuario aprueba specs y responde las preguntas abiertas.
- `python`, nunca `py`. Pruebas con el `.venv` del portal (Django 5.2): con el Django 5.0 del sistema
  fallan dos.
- Si se toca `web/styles.css`, se sube el `?v=` en las páginas (el siguiente es `?v=6`).

## Cómo verificar en este equipo (Windows)

- **Servidor local con una base de prueba:** `DATA_DIR=<carpeta temporal> DEBUG=1
  .venv/Scripts/python.exe manage.py runserver 127.0.0.1:8795` desde `portal/`, después de `migrate`. No
  usar la base del equipo para capturas. Comprobar que el puerto está libre con `netstat -ano` (en este
  Windows dos procesos pueden escuchar en el mismo puerto).
- **Capturas y medidas:** Chrome sin interfaz controlado por CDP desde Node 24 (`WebSocket` global):
  `Emulation.setDeviceMetricsOverride` para 1280 y 390 px, `Emulation.setEmulatedMedia` para el tema
  oscuro y `Page.captureScreenshot` con `captureBeyondViewport`. Medir el desborde con
  `document.documentElement.scrollWidth - innerWidth`.
- **Git Bash convierte rutas:** un argumento como `/gestion/` que se pasa a `node` se vuelve una ruta de
  Windows; anteponer `MSYS_NO_PATHCONV=1`.
- **DNS intermitente** con `*.up.railway.app`: si `curl` da `000`, correr `nslookup` del host y repetir.
- En producción, revisar en modo de solo lectura y cerrar la sesión al terminar.

## Mapa de documentos

| Para | Leer |
|---|---|
| Qué es el proyecto y su alcance | [01](01-vision-y-alcance.md), [02](02-arquitectura.md) |
| El sitio estático | [03](03-sitio-web.md) |
| El portal (modelos, URLs, panel, pruebas) | [04](04-portal-certificados.md) |
| Railway, variables, dominio | [05](05-despliegue-y-operacion.md) |
| Medios | [06](06-medios-cloudinary.md) |
| Datos oficiales de la entidad | [07](07-datos-de-la-entidad.md) |
| Historia por hitos | [08](08-historial-y-estado.md) |
| Pendientes y riesgos | [09](09-pendientes-y-riesgos.md) |
| Trampas técnicas conocidas | [10](10-gotchas-tecnicos.md) |
| Specs: 001 rediseño, 002 consulta por cédula, 003 unificación (en su rama), 004 solicitud, 005 apariencia del panel | [`specs/`](../specs/) |
