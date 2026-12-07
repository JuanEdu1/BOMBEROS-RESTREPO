# Bomberos Voluntarios de Restrepo — Sitio web

Sitio del **Cuerpo de Bomberos Voluntarios de Restrepo (Meta, Colombia)**.
Fase actual: **landing page** estática en [`web/`](web/) (HTML/CSS/JS, sin build), pensada para portarse a Django (ver [`PLAN-DE-ACCION.md`](PLAN-DE-ACCION.md) y [`CONTEXTO-DESARROLLO.md`](CONTEXTO-DESARROLLO.md)).

Además hay un **portal de certificados** en [`portal/`](portal/) (Django): el personal administrativo crea la cuenta de cada establecimiento y le sube su certificado de seguridad humana, y el establecimiento entra con su NIT o cédula a descargarlo. Las personas que hicieron un curso consultan y descargan su certificado bomberil solo con su cédula, sin cuenta (`/consulta/`). Es un servicio aparte, con su propio despliegue — ver [`portal/README.md`](portal/README.md).

La media pesada (fotos y videos) se aloja en **Cloudinary**, no en el repositorio.

## Estructura

```
web/                 Sitio estático (lo que se publica)
  index.html
  quienes-somos · servicios · certificado-y-ventas · prevencion
  comunidad · voluntariado · donaciones · contacto · politica-de-datos
  404.html
  assets/css|js
  robots.txt · sitemap.xml
portal/              Portal de certificados (Django, servicio aparte)
  config · cuentas · certificados · bomberil · templates · static
  Dockerfile · railway.json
scripts/             Subida de media a Cloudinary
design/              Visualizador de paleta
Dockerfile · Caddyfile · railway.json   Despliegue del sitio estático
```

## Desarrollo local

```bash
cd web
python -m http.server 5500
# abrir http://127.0.0.1:5500/
```

## Despliegue en Railway

El repo incluye un **Dockerfile** que sirve `web/` con **Caddy** en el puerto que Railway provee (`$PORT`).

1. En [railway.app](https://railway.app): **New Project → Deploy from GitHub repo** → seleccionar este repositorio.
2. Railway detecta el `Dockerfile` (forzado en `railway.json`) y construye la imagen.
3. Al terminar, **Settings → Networking → Generate Domain** para obtener la URL pública.

No requiere variables de entorno para servir el sitio (la media se sirve desde Cloudinary por URL).
Para volver a subir media a Cloudinary se usan las credenciales del `.env` local (ver `.env.example`); ese `.env` **no** se versiona.

### Dominio propio (`bomberosrestrepo.org`)

Los `canonical`, `og:url`, `sitemap.xml` y `robots.txt` apuntan a `https://bomberosrestrepo.org/`.

> ⚠️ **Estado actual: el dominio todavía no está comprado.** El sitio se sirve en la URL provisional
> de Railway. Para que los buscadores no indexen esa dirección (que va a desaparecer, y cuyo
> `canonical` apunta a un dominio que aún no resuelve), hay puesto un **bloqueo temporal**:
> `Disallow: /` en `web/robots.txt` y `<meta name="robots" content="noindex, follow">` en las
> 9 páginas públicas. Esto **no afecta** a los visitantes: el sitio funciona con normalidad y se
> puede compartir por WhatsApp y redes sociales.

**Al conectar el dominio, hay que retirar ese bloqueo:**

```bash
python scripts/noindex_temporal.py quitar   # quita el meta noindex de las 9 páginas
# y en web/robots.txt: cambiar "Disallow: /" por "Allow: /" y descomentar la línea Sitemap:
python scripts/noindex_temporal.py estado   # confirma cómo queda
```

Para conectarlo en Railway:

1. Railway → **Settings → Networking → Custom Domain** → escribir `bomberosrestrepo.org`.
2. Railway entrega un destino `CNAME`; crearlo en el panel DNS del registrador.
   Para el dominio raíz (apex), usar el registro `ALIAS`/`ANAME` que ofrezca el proveedor,
   o apuntar `www` por CNAME y redirigir el apex a `www`.
3. Esperar la propagación DNS; Railway emite el certificado TLS automáticamente.

Si se decide publicar en otro dominio, hay que actualizarlo en `web/robots.txt`, `web/sitemap.xml`
y en el `canonical` + `og:url` de cada página HTML.

## Build local de la imagen (opcional)

```bash
docker build -t bomberos-restrepo .
docker run --rm -e PORT=8080 -p 8080:8080 bomberos-restrepo
# abrir http://localhost:8080/
```
