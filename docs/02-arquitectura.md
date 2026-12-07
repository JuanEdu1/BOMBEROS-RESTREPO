# 02 · Arquitectura

> Corte: 6 de diciembre de 2026. Verificado contra `Dockerfile`, `Caddyfile`, `railway.json`,
> `portal/Dockerfile`, `portal/railway.json`, `portal/config/settings.py`, `web/` y `scripts/`.

## Vista general

El proyecto son **dos servicios independientes** que comparten repositorio, identidad visual y datos de
la entidad, más servicios externos para la media y los formularios.

```mermaid
flowchart LR
    subgraph Usuarios
        V["Visitante / comunidad"]
        E["Establecimiento certificado"]
        A["Personal administrativo"]
        D["Desarrollador"]
    end

    subgraph GitHub
        R[("Repo JuanEdu1/BOMBEROS-RESTREPO<br/>ramas main y portal-certificados")]
    end

    subgraph Railway
        S1["Servicio 1 · sitio estático<br/>imagen caddy:2-alpine<br/>sirve web/ en $PORT"]
        S2["Servicio 2 · portal Django<br/>python:3.13-slim + gunicorn + WhiteNoise<br/>Root Directory = portal"]
        DB[("Postgres opcional<br/>DATABASE_URL")]
        VOL[("Volumen /data<br/>PDF privados + SQLite si no hay Postgres")]
    end

    CL[("Cloudinary<br/>cloud dxpt1bcki · carpeta bomberos-restrepo")]
    GF["Google Fonts"]
    GM["Google Maps embed"]
    WA["WhatsApp wa.me/573103997890"]

    V -->|HTTPS · URL provisional de Railway| S1
    V -->|imágenes y video f_auto,q_auto| CL
    V --> GF
    V -->|mapa en Inicio y Contacto| GM
    V -->|formularios de voluntariado y contacto| WA
    E -->|NIT o cédula + contraseña| S2
    A -->|panel /gestion/| S2
    S2 --> DB
    S2 --> VOL
    S2 -.->|logo| CL
    R -->|push a main dispara el deploy| S1
    R -->|push a portal-certificados con cambios en portal/ dispara el deploy| S2
    D -->|scripts/subir_a_cloudinary.py| CL
```

## Componentes

| Componente | Tecnología | Dónde está | Responsabilidad |
|---|---|---|---|
| Sitio público | HTML + CSS + JavaScript vanilla, sin build | `web/` | Las 11 páginas, el sistema de diseño (`assets/css/styles.css`) y la interacción (`assets/js/main.js`). |
| Servidor del sitio | Caddy 2 en Docker | `Dockerfile`, `Caddyfile`, `railway.json` (raíz) | Servir `web/` en `$PORT`, compresión gzip/zstd, cabeceras de seguridad, caché de 24 h para assets, 404 propia, redirección de `/favicon.ico`. |
| Portal de certificados | Django 5.2, gunicorn, WhiteNoise, dj-database-url, psycopg 3, python-dotenv | `portal/` | Cuentas de establecimientos, certificados privados, descargas con bitácora, panel administrativo. |
| Base de datos del portal | Postgres (si se enlaza en Railway) o SQLite dentro de `DATA_DIR` | Variable `DATABASE_URL` | Cuentas, certificados, descargas, intentos fallidos. |
| Almacenamiento de certificados | Sistema de archivos en un volumen montado en `/data` | `CERTIFICADOS_ROOT = DATA_DIR/certificados` | PDF o imágenes de certificados, con nombre aleatorio y sin URL pública. |
| Media | Cloudinary | Cuenta `dxpt1bcki`, carpeta `bomberos-restrepo` | Fotos, flyers, logo y videos, entregados optimizados con `f_auto,q_auto`. |
| Subida de media | Script Python | `scripts/subir_a_cloudinary.py` | Subir la carpeta local `Contenido/` a Cloudinary y registrar las URLs en `cloudinary-urls.json` (no versionado). |
| Bloqueo de indexación | Script Python | `scripts/noindex_temporal.py` | Poner, quitar o consultar el `noindex` temporal de las páginas públicas. |
| Formularios | WhatsApp (`wa.me`) | `main.js`, bloque `formularios` | Armar el mensaje con los campos y abrir el chat de la estación. |
| Tipografías | Google Fonts (Archivo e Inter) | `<head>` de cada página y `portal/templates/base.html` | Carga no bloqueante en el sitio. Pendiente auto-alojarlas. |
| Mapa | Google Maps embebido (`iframe`) | `index.html` y `contacto.html` | Ubicación de la estación (lat 4.256225, lng -73.571052). |

## Flujos principales

### Visita al sitio

1. El navegador pide la página a Caddy (servicio 1).
2. Caddy devuelve el HTML; CSS y JS van versionados con `?v=N` y se cachean 24 h.
3. Las imágenes y el video se piden directamente a Cloudinary con transformaciones en la URL
   (`f_auto,q_auto,w_…`).
4. `main.js` añade la interacción: menú móvil, contadores, aparición al hacer scroll, ventana de detalle
   de los tiles, video y formularios.

### Formulario de voluntariado o contacto

1. El visitante llena el formulario y marca la autorización de datos.
2. `main.js` arma un texto con el asunto, cada campo con su etiqueta y la autorización («…: Sí»).
3. Abre `https://wa.me/573103997890?text=…` en una pestaña nueva y muestra el bloque de éxito.
4. Si el navegador bloquea la ventana emergente, navega a WhatsApp en la misma pestaña.
5. El envío real lo hace el visitante en WhatsApp. **No queda copia en ningún servidor del proyecto.**

### Entrega del certificado

```mermaid
sequenceDiagram
    actor Adm as Personal administrativo
    actor Est as Establecimiento
    participant P as Portal Django
    participant BD as Base de datos
    participant Vol as Volumen /data

    Adm->>P: /gestion/ · Añadir cuenta (NIT o cédula + datos + PDF)
    P->>BD: Crea Usuario (documento normalizado) y Certificado
    P->>Vol: Guarda el archivo como documento/uuid.pdf
    P-->>Adm: Aviso único con la página, el usuario y la contraseña generada
    Adm-->>Est: Entrega las credenciales en persona, por teléfono o WhatsApp
    Est->>P: Página de inicio · entra con NIT o cédula + contraseña
    P->>BD: Verifica intentos fallidos y credenciales
    P-->>Est: /mis-certificados/ · vigente destacado + historial
    Est->>P: /certificado/ID/descargar/
    P->>BD: Comprueba que el certificado es suyo y registra la descarga
    P->>Vol: Lee el archivo
    P-->>Est: Descarga como certificado-establecimiento-año.pdf
```

### Publicación de media nueva

1. Se copia el archivo a la carpeta local `Contenido/` (no versionada) con un nombre descriptivo.
2. `python scripts/subir_a_cloudinary.py imagen` (o `video`) lo sube a `bomberos-restrepo/<slug>`.
3. Se usa la URL de entrega en el HTML. Detalle en [06](06-medios-cloudinary.md).

## Estructura del repositorio

```
BOMBEROS-RESTREPO/
├── web/                         Sitio estático (lo que sirve Caddy)
│   ├── index.html … 404.html    11 páginas
│   ├── assets/css/styles.css    Tokens + componentes (981 líneas)
│   ├── assets/js/main.js        Interacción (354 líneas)
│   ├── robots.txt · sitemap.xml
├── portal/                      Portal Django (solo en la rama portal-certificados)
│   ├── config/                  settings, urls, wsgi, context processor
│   ├── cuentas/                 Usuario por documento, backend de login, admin de cuentas
│   ├── certificados/            Certificado, descargas, almacenamiento privado, vistas
│   ├── templates/ · static/     Plantillas del portal y branding del admin
│   ├── Dockerfile · railway.json · requirements.txt · .env.example
├── scripts/
│   ├── subir_a_cloudinary.py    Subida de media
│   ├── noindex_temporal.py      Bloqueo de indexación temporal
│   ├── build_pages.mjs          OBSOLETO (ver 09 y 10)
│   └── requirements.txt         cloudinary, python-dotenv
├── design/paleta-de-colores.html   Visualizador de paleta (artefacto de junio de 2026)
├── Dockerfile · Caddyfile · railway.json · .dockerignore   Despliegue del sitio
├── .gitignore · .gitattributes · .env.example
├── README.md · CONTEXTO-DESARROLLO.md · PLAN-DE-ACCION.md · PREGUNTAS-LEGALES-CLIENTE.md
├── docs/                        Esta documentación
└── specs/                       Especificaciones SDD
```

Carpetas locales que existen en el equipo de trabajo pero **no** se versionan (`.gitignore`):
`Contenido/` y `Conten_nuevo/` (originales de la media), `cloudinary-urls.json`, `.env`,
`portal/.venv/`, `portal/.data/`.

## Decisiones de arquitectura

Resumen de las decisiones que explican el código. Cada una indica de dónde sale.

| # | Decisión | Por qué | Consecuencia |
|---|---|---|---|
| D1 | Sitio estático sin build ni framework | Publicar rápido, sin servidor de aplicación, con estructura portable a Django (`CONTEXTO-DESARROLLO.md` §1). | Cada página repite cabecera, menú, pie y JSON-LD: un cambio global se hace en las 11 páginas. |
| D2 | Media en Cloudinary, nada de imágenes en el repo | Repo liviano y optimización automática por URL (`PLAN-DE-ACCION.md` §7.9). | Dependencia de la cuenta de Cloudinary; no existe `web/assets/img/`. |
| D3 | Formularios por WhatsApp | No hay backend en el sitio estático; WhatsApp es el canal real de la estación. | No queda registro; la política de datos debe mencionarlo (pendiente). |
| D4 | Portal como servicio Django aparte | Necesita sesión, base de datos y archivos privados; el sitio estático no los tiene. | Dos despliegues, dos dominios (`bomberosrestrepo.org` y `certificados.bomberosrestrepo.org`). |
| D5 | SEO apuntando ya al dominio definitivo + `noindex` temporal | Evita reescribir 41 referencias y revertirlas después (commit `9ab90ee`). | El sitio no aparece en buscadores hasta conectar el dominio y retirar el bloqueo. |
| D6 | Certificados fuera de STATIC/MEDIA, sin URL | Los PDF son de cada establecimiento; solo deben salir por una vista que valida la sesión. | `AlmacenamientoPrivado.url()` lanza una excepción a propósito. |
| D7 | Un solo `settings.py` con interruptores por variable de entorno | En desarrollo basta `DEBUG=1`; en producción todo lo sensible llega por entorno. | Sin `SECRET_KEY` ni `ALLOWED_HOSTS` y con `DEBUG` apagado, el arranque falla a propósito. |
| D8 | Contador de intentos fallidos en base de datos | Con varios workers de gunicorn, la caché local de cada proceso no comparte el contador. | Tabla `IntentoFallido`, con limpieza oportunista. |
| D9 | Contenedor del portal como root | El volumen de Railway se monta con dueño root. | Documentado en `portal/Dockerfile`; revisar si Railway cambia ese comportamiento. |
| D10 | TLS terminado en el borde de Railway | Railway reenvía por HTTP. | Caddy con `auto_https off`; Django con `SECURE_PROXY_SSL_HEADER` y el healthcheck exento de la redirección a HTTPS. |

## Dominios previstos

| Dominio | Servicio | Estado |
|---|---|---|
| `bomberosrestrepo.org` | Sitio estático | No comprado a agosto de 2026. Hoy: **Por confirmar**. Lo usan `canonical`, `og:url`, `sitemap.xml`, `robots.txt` y el JSON-LD (41 referencias en `web/`). |
| `certificados.bomberosrestrepo.org` | Portal | No existe. Lo usan el botón de `web/certificado-y-ventas.html` (rama `portal-certificados`) y `portal/.env.example`. |
| `*.up.railway.app` | Ambos | URL provisional de Railway. El portal la añade sola a `ALLOWED_HOSTS` mediante `RAILWAY_PUBLIC_DOMAIN`. |

## Diferencias con el plan de acción

- El plan describía un **monolito Django** con apps `accounts`, `core`, `services`, `team`, `news`,
  `volunteers`, `donations` y `gallery`, un modelo `SiteConfig` editable y tokens de color inyectados
  desde la base de datos. Nada de eso existe: el sitio es estático y el único Django es el portal, con
  las apps `cuentas` y `certificados`.
- El plan preveía **Render + Postgres**; se usa **Railway** (Caddy para el sitio, gunicorn para el portal).
- El plan preveía **fuentes auto-alojadas** y AOS local; el sitio carga las fuentes desde Google Fonts y
  no usa AOS.
- El plan preveía **formularios guardados en base de datos con correo y honeypot**; hoy van a WhatsApp,
  sin anti-spam.
- La media en la nube estaba en la Fase 2; se adelantó a la base desde el primer commit.
