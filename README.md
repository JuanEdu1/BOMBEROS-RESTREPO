# Bomberos Voluntarios de Restrepo — Sitio web

Sitio del **Cuerpo de Bomberos Voluntarios de Restrepo (Meta, Colombia)**.
Fase actual: **landing page** estática en [`web/`](web/) (HTML/CSS/JS, sin build), pensada para portarse a Django (ver [`PLAN-DE-ACCION.md`](PLAN-DE-ACCION.md) y [`CONTEXTO-DESARROLLO.md`](CONTEXTO-DESARROLLO.md)).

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
scripts/             Subida de media a Cloudinary
design/              Visualizador de paleta
Dockerfile · Caddyfile · railway.json   Despliegue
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
Mientras el dominio no esté apuntado, el sitio se sirve en la URL `*.up.railway.app` y esas etiquetas
señalan a un dominio que aún no responde. Para conectarlo:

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
