# 05 · Despliegue y operación

> Corte: 6 de diciembre de 2026. Verificado contra `Dockerfile`, `Caddyfile`, `railway.json`,
> `.dockerignore`, `.gitattributes`, `portal/Dockerfile`, `portal/railway.json`, `portal/.env.example`,
> `.env.example`, `web/robots.txt` y `scripts/noindex_temporal.py`.
>
> Las variables de entorno se documentan **solo por nombre**. Los valores viven en Railway y en archivos
> `.env` locales que no se versionan.

## Resumen

| Servicio | Código | Imagen | Healthcheck | Se despliega cuando… |
|---|---|---|---|---|
| Sitio estático | `web/` + `Caddyfile` | `caddy:2-alpine` (`Dockerfile` de la raíz) | `/` | Se hace push a `main` en GitHub (`JuanEdu1/BOMBEROS-RESTREPO`). |
| Portal de certificados | `portal/` | `python:3.13-slim` (`portal/Dockerfile`) | `/salud/` | Desplegado el 7 de diciembre de 2026 como servicio `portal-certificados`, desde la rama `portal-certificados`, con SQLite en el volumen `/data`. URL provisional `portal-certificados-production.up.railway.app`. Detalle en [04](04-portal-certificados.md#servicio-desplegado-7-de-diciembre-de-2026). |

Ambos usan `builder: DOCKERFILE` y reinicio `ON_FAILURE` con 3 reintentos (`railway.json`).
Railway termina TLS en el borde y reenvía a los contenedores por HTTP.

## Sitio estático

### Flujo de despliegue

1. Push a `main`.
2. Railway construye el `Dockerfile` de la raíz: copia `Caddyfile` a `/etc/caddy/Caddyfile` y `web/` a
   `/srv/`. El entrypoint por defecto de la imagen ejecuta `caddy run`.
3. Railway inyecta `PORT` y comprueba `/`.
4. Sin variables de entorno adicionales: el sitio no las necesita.

El `.dockerignore` de la raíz excluye `.git/`, `.env*`, `Contenido/`, `Conten_nuevo/`, `scripts/`,
`design/`, `cloudinary-urls.json` y los `.md`. **No excluye `portal/`**: en un `docker build` local se
envía al daemon (incluido `portal/.venv` si existe), aunque la imagen solo copia `web/`.

`.gitattributes` fuerza fin de línea LF en `Dockerfile` y `*.sh` (solo en la rama
`portal-certificados`); con CRLF, las continuaciones `\` del Dockerfile pueden fallar en Linux.

### Configuración de Caddy (`Caddyfile`)

| Directiva | Efecto |
|---|---|
| `admin off`, `auto_https off`, `persist_config off` | Sin API de administración, sin certificados propios (TLS lo pone Railway), sin estado persistente. |
| `:{$PORT:8080}` | Escucha en `$PORT`; 8080 si no está definida. |
| `root * /srv` + `file_server` | Sirve el contenido de `web/`. |
| `encode gzip zstd` | Compresión. |
| `import cabeceras-seguridad` | Cabeceras de seguridad (tabla abajo). |
| `redir /favicon.ico … 302` | Redirige a `loogo-bomberos-sin-fondo` en Cloudinary (64×64). |
| `@assets` + `Cache-Control "public, max-age=86400"` | CSS, JS, SVG, fuentes, imágenes y MP4 locales se cachean 24 h. |
| `handle_errors` | Ante un 404 reescribe a `/404.html`; también importa las cabeceras de seguridad. |
| `log` | Registro en consola (stdout). |

### Cabeceras de seguridad

| Cabecera | Sitio (Caddy) | Portal (Django) |
|---|---|---|
| `X-Content-Type-Options` | `nosniff` | `nosniff` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | `strict-origin-when-cross-origin` |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | Un año, con subdominios y preload (solo con `DEBUG` apagado) |
| `X-Frame-Options` | `SAMEORIGIN` | `DENY` |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), interest-cohort=()` | — |
| `Cross-Origin-Opener-Policy` | — | `same-origin` |
| `Server` | Se elimina | — |
| `Content-Security-Policy` | **No** | **No** |

Las cabeceras viven en un *snippet* `(cabeceras-seguridad)` que se importa **dos veces**: en el bloque
principal y dentro de `handle_errors`, porque las cabeceras del bloque principal no llegan a la página de
error (commit `71d4c2c`).

**CSP pendiente.** En el sitio exigiría *nonces* o hashes para tres elementos en línea: el `<script>` que
añade la clase `.js`, los bloques JSON-LD y el `onload="this.media='all'"` de las fuentes. Además, la
404 y algunos bloques usan atributos `style` en línea, y los mapas son `iframe` de Google.

### Página 404

`web/404.html` se sirve para cualquier ruta inexistente, incluidas rutas anidadas. Usa rutas absolutas
(`/assets/css/styles.css?v=3`, `/`, `/contacto.html`) para funcionar a cualquier profundidad, no carga
`main.js`, tiene `noindex` permanente y muestra las líneas 119 y 123.

### Cache busting

Caddy cachea CSS y JS 24 horas. Por eso todas las páginas enlazan `styles.css?v=N` y `main.js?v=N`
(hoy `N = 3`). **Al cambiar CSS o JS hay que subir N en todas las páginas**; si no, quien ya visitó el
sitio sigue viendo la versión anterior hasta un día después.

```bash
# ver qué versión usa cada página
grep -o 'styles.css?v=[0-9]*\|main.js?v=[0-9]*' web/*.html | sort | uniq -c
```

El HTML no tiene cabecera de caché explícita: Caddy responde con `ETag`/`Last-Modified` y el navegador
revalida.

## Bloqueo de indexación temporal

**Por qué existe.** Todo el SEO (41 referencias en `web/`: `canonical`, `og:url`, `sitemap.xml`,
`robots.txt`, JSON-LD) apunta a `https://bomberosrestrepo.org/`, que no estaba comprado a agosto de 2026.
Para que Google no indexe la URL provisional de Railway con un `canonical` a un dominio que no resuelve,
se puso un bloqueo temporal (commit `9ab90ee`). No afecta a los visitantes: el sitio funciona y se
comparte con normalidad.

**Estado verificado el 2026-12-06** (`python scripts/noindex_temporal.py estado`):

```
Con noindex temporal (9): certificado-y-ventas.html, comunidad.html, contacto.html, donaciones.html,
                          index.html, prevencion.html, quienes-somos.html, servicios.html, voluntariado.html
Sin noindex temporal (0): ninguna
robots.txt: Disallow (bloqueado)
```

**Qué compone el bloqueo**

1. `<meta name="robots" content="noindex, follow">` con un comentario `TEMPORAL` encima, antes del
   `<title>` de las 9 páginas públicas. `politica-de-datos.html` y `404.html` tienen su propio `noindex`
   permanente y el script no las toca.
2. `web/robots.txt` con `Disallow: /` y la línea `Sitemap:` comentada.

**El script** `scripts/noindex_temporal.py` tiene tres modos: `estado`, `poner` (añade el bloque a las
páginas que no tengan etiqueta robots) y `quitar` (borra el bloque exacto). **No modifica
`robots.txt`**: eso se hace a mano.

### Checklist para conectar el dominio

1. Comprar `bomberosrestrepo.org`.
2. Railway → servicio del sitio → Settings → Networking → Custom Domain → `bomberosrestrepo.org`.
3. Crear en el DNS del registrador el registro que indique Railway (CNAME; para el dominio raíz,
   ALIAS/ANAME si el proveedor lo ofrece, o `www` por CNAME con redirección del raíz a `www`).
4. Esperar la propagación; Railway emite el certificado TLS.
5. Retirar el bloqueo:

   ```bash
   python scripts/noindex_temporal.py quitar
   # editar web/robots.txt: "Disallow: /" → "Allow: /" y descomentar la línea Sitemap:
   python scripts/noindex_temporal.py estado     # debe decir 0 con noindex y robots "Allow"
   ```

6. Actualizar el comentario de `robots.txt` y el `lastmod` de `sitemap.xml`.
7. Push a `main` y comprobar en producción `https://bomberosrestrepo.org/robots.txt`.
8. Dar de alta el sitio en Google Search Console y enviar el sitemap (**Por confirmar** quién tendrá la
   cuenta).

Si se decide **otro dominio**, hay que cambiarlo en `web/robots.txt`, `web/sitemap.xml`, el `canonical`,
`og:url` y JSON-LD de cada página, `SITIO_WEB` del portal y el enlace al portal de
`certificado-y-ventas.html`.

## Portal de certificados

Pasos completos en [04](04-portal-certificados.md#despliegue-en-railway) y en `portal/README.md`. Lo
operativo:

- Root Directory `portal`; volumen en `/data`; Postgres recomendado.
- El arranque ejecuta `migrate`, `clearsessions` (borra las sesiones vencidas, incluidas las de la
  consulta por cédula) y `crear_admin` antes de gunicorn.
- Healthcheck `/salud/`, exento de la redirección a HTTPS.
- Tras el primer despliegue, **borrar `ADMIN_PASSWORD`**.
- Respaldos del volumen y de la base: **no hay**. Definir el procedimiento antes de cargar
  establecimientos reales.

## Variables de entorno (solo nombres)

| Variable | Servicio | Obligatoria | Notas |
|---|---|---|---|
| `PORT` | Sitio y portal | La pone Railway | Caddy: 8080 por defecto. Gunicorn: 8080 por defecto. |
| `SECRET_KEY` | Portal | Sí (producción) | Generar con `python -c "import secrets; print(secrets.token_urlsafe(64))"`. |
| `ALLOWED_HOSTS` | Portal | Sí (producción) | Lista separada por comas. En Railway debe incluir `healthcheck.railway.app` (si no, el healthcheck recibe 400). |
| `CSRF_TRUSTED_ORIGINS` | Portal | Recomendada | Con `https://`. |
| `RAILWAY_PUBLIC_DOMAIN` | Portal | La pone Railway | Se añade sola a los hosts permitidos. |
| `DATABASE_URL` | Portal | No | La inyecta Railway al enlazar Postgres. |
| `DATA_DIR` | Portal | Sí en Railway | `/data` (ya viene en la imagen). |
| `ADMIN_DOCUMENTO` | Portal | Primer arranque | Documento del superusuario administrativo. |
| `ADMIN_PASSWORD` | Portal | Primer arranque | Borrar después (se reaplica en cada arranque). |
| `ADMIN_NOMBRE` | Portal | No | Nombre visible de la cuenta administrativa. |
| `DEBUG` | Portal | No | `0` en producción. |
| `ADMIN_URL` | Portal | No | Ruta del panel (`gestion/`). |
| `SITIO_WEB` | Portal | No | Enlace «Volver al sitio web». |
| `CERTIFICADO_MAX_MB` | Portal | No | 15 por defecto. |
| `LOGIN_MAX_INTENTOS`, `LOGIN_VENTANA_MINUTOS` | Portal | No | 8 y 15 por defecto. |
| `BOMBERIL_MAX_CONSULTAS`, `BOMBERIL_VENTANA_MINUTOS` | Portal | No | Freno de la consulta por cédula: 20 consultas cada 15 minutos por IP. |
| `BOMBERIL_RESULTADOS_MINUTOS` | Portal | No | Duración de los resultados en la sesión (15). |
| `BOMBERIL_RETENCION_DIAS` | Portal | No | Días que se guarda el registro de consultas (90). |
| `BOMBERIL_MAX_SOLICITUDES`, `BOMBERIL_SOLICITUDES_VENTANA_MINUTOS` | Portal | No | Freno de la solicitud del certificado: 5 por hora por IP. |
| `BOMBERIL_SOLICITUDES_RETENCION_DIAS` | Portal | No | Días que se guardan las solicitudes cerradas (180). |
| `SECURE_SSL_REDIRECT` | Portal | No | Activa por defecto en producción. |
| `WEB_CONCURRENCY` | Portal | No | Workers de gunicorn (2). |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`, `CLOUDINARY_FOLDER` | Script de subida (local) | Sí para subir media | En el `.env` de la raíz. No se usan en ningún despliegue. |

Plantillas: `.env.example` (raíz, Cloudinary) y `portal/.env.example` (portal). Ningún `.env` real se ha
versionado nunca (verificado en el historial de git).

## Verificación local

**Sitio sin Docker (rápido):** `cd web && python -m http.server 5500`. No reproduce cabeceras, caché ni
la 404.

**Sitio con Docker:**

```bash
docker build -t bomberos-restrepo .
docker run --rm -e PORT=8080 -p 8080:8080 bomberos-restrepo
# abrir http://localhost:8080/
```

**Sitio con el binario de Caddy, sin Docker** (lo que se usó para verificar el commit `71d4c2c`):

1. Descargar Caddy 2 y validar: `caddy validate --config Caddyfile --adapter caddyfile`.
2. Copiar el `Caddyfile` a una carpeta temporal cambiando solo `root * /srv` por la ruta local de `web/`.
3. En PowerShell, definir el puerto **en la misma llamada** que arranca Caddy:
   `$env:PORT = "8080"; Start-Process caddy -ArgumentList 'run','--config','<copia>','--adapter','caddyfile'`.
4. Comprobar con `curl.exe -i` (no con `Invoke-WebRequest`, que en PowerShell 5.1 no muestra el cuerpo de
   las respuestas de error): una página, un asset, una ruta inexistente (404 propia con cabeceras) y
   `/favicon.ico` (302).

**Portal:** ver [04](04-portal-certificados.md#correr-en-local).

## Tareas de operación frecuentes

| Tarea | Pasos |
|---|---|
| Publicar un cambio en el sitio | Commit en una rama → revisar → fusionar en `main` → push. Railway despliega solo. |
| Cambiar CSS o JS | Subir `?v=N` en todas las páginas en el mismo commit. |
| Añadir una página | Ver [03](03-sitio-web.md#cómo-hacer-cambios-frecuentes). |
| Subir una foto o video | Ver [06](06-medios-cloudinary.md#cómo-añadir-un-medio-nuevo). |
| Cambiar un dato de la entidad | Ver [07](07-datos-de-la-entidad.md#dónde-vive-cada-dato-en-el-código). |
| Conectar el dominio | Checklist de arriba. |
| Alta o renovación de certificados | Manual en `portal/README.md` («Uso diario del personal administrativo»). |
| Respaldo del portal | **No definido.** Pendiente. |

No hay monitoreo, alertas ni analítica configurados en el repositorio.
