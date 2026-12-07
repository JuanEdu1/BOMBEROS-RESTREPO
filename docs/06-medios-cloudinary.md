# 06 · Medios en Cloudinary

> Corte: 6 de diciembre de 2026. Verificado contra `scripts/subir_a_cloudinary.py`,
> `scripts/requirements.txt`, `.env.example`, las URLs presentes en `web/*.html`, `Caddyfile`,
> `portal/config/settings.py` y la lista de `public_id` del archivo local `cloudinary-urls.json`
> (no versionado).

## Por qué Cloudinary

Fotos, flyers, logo y videos **no se guardan en el repositorio ni los sirve Caddy**. Están en Cloudinary,
que además los entrega optimizados según el dispositivo mediante parámetros en la URL. Esto mantiene el
repo liviano y adelantó la «media en la nube» que el plan dejaba para la Fase 2.

## Configuración

| Dato | Valor |
|---|---|
| Cloud name | `dxpt1bcki` |
| Carpeta | `bomberos-restrepo` |
| Credenciales | En el `.env` de la raíz (no versionado): `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`, `CLOUDINARY_FOLDER`. Plantilla en `.env.example`. |
| Dependencias del script | `scripts/requirements.txt`: `cloudinary>=1.40`, `python-dotenv>=1.0` |

> En el panel de Cloudinary, el *Key Name* («Root») **no** es el cloud name. Confundirlos produce el
> error `Invalid cloud_name`.

Ni el sitio ni el portal necesitan credenciales de Cloudinary: solo consumen URLs públicas. Las
credenciales solo hacen falta para subir.

Quién administra la cuenta de Cloudinary, con qué correo y qué plan tiene: **Por confirmar**.

## Script de subida: `scripts/subir_a_cloudinary.py`

```bash
python -m pip install -r scripts/requirements.txt
python scripts/subir_a_cloudinary.py            # sube todo Contenido/
python scripts/subir_a_cloudinary.py imagen     # solo imágenes
python scripts/subir_a_cloudinary.py video      # solo videos
```

Usar `python` (3.13), no `py` (en este equipo `py` apunta a un 3.14 con pip roto).

Qué hace:

1. Carga el `.env` de la raíz y valida que existan las tres credenciales; si falta alguna, se detiene
   indicando cuál.
2. Recorre los archivos de la carpeta local `Contenido/` (no versionada). Detecta imagen o video por
   extensión (imágenes: jpg, jpeg, png, webp, gif, avif, svg, bmp, tiff; videos: mp4, mov, avi, mkv,
   webm, m4v, wmv, flv). Omite el resto.
3. Convierte el nombre del archivo en *slug*: sin tildes ni ñ, en minúscula, espacios y signos a guiones
   (`Acompañamiento Primera Carrera.jpg` → `acompanamiento-primera-carrera`). Si dos archivos dan el mismo
   slug, añade `-2`, `-3`…
4. Sube el **original**, sin comprimir, a `bomberos-restrepo/<slug>` con `overwrite=True`: volver a subir
   un archivo con el mismo nombre reemplaza la versión en Cloudinary.
5. Fusiona el resultado en `cloudinary-urls.json` (raíz, en `.gitignore`) con `archivo`, `tipo`,
   `public_id`, `url_original`, `url_optimizada`, `bytes` y `formato`. Un intento fallido no pisa una URL
   buena de una corrida anterior (corregido en el commit `59eb8ba`).

`Conten_nuevo/` (imágenes recibidas por WhatsApp) también está en `.gitignore` y `.dockerignore`; el
script no la lee.

## Patrones de URL

| Uso | Patrón |
|---|---|
| Imagen | `https://res.cloudinary.com/dxpt1bcki/image/upload/f_auto,q_auto,w_{ancho}/v1/bomberos-restrepo/{slug}` |
| Imagen recortada (galería, OG) | Añadir `ar_1:1,c_fill,g_auto` o `w_1200,h_630,c_fill,g_auto` |
| Video | `https://res.cloudinary.com/dxpt1bcki/video/upload/f_auto,q_auto/v1/bomberos-restrepo/{slug}.mp4` |
| Fotograma de video como imagen | `https://res.cloudinary.com/dxpt1bcki/video/upload/f_auto,q_auto,w_{ancho},so_{segundo}/v1/bomberos-restrepo/{slug}.jpg` |
| Favicon | `…/image/upload/f_auto,q_auto,w_64,h_64,c_fit/v1/bomberos-restrepo/loogo-bomberos-sin-fondo` |
| Apple touch icon | `…/image/upload/f_auto,q_auto,w_180,h_180,c_fit,b_white/v1/bomberos-restrepo/loogo-bomberos-sin-fondo` |

`f_auto` sirve el mejor formato que acepte el navegador (WebP o AVIF en imágenes) y `q_auto` comprime sin
pérdida visible.

## Inventario de medios

Hay **26 recursos** en `bomberos-restrepo/` según `cloudinary-urls.json`: 23 imágenes y 3 videos. El
sitio usa 20.

### En uso

| Slug | Tipo | Dónde se usa |
|---|---|---|
| `foto-grupal` | imagen | Hero de Inicio (LCP), `og:image` de casi todas las páginas, `image` del JSON-LD, otras secciones. |
| `loogo-bomberos-sin-fondo` | imagen | Logo de cabecera y pie, favicon, 404, redirección de `/favicon.ico` en Caddy, logo del portal. El slug con doble «o» es correcto. |
| `logo-bomberos` | imagen | `logo` del JSON-LD (logo con fondo blanco). |
| `23-anos-de-bomberos` | imagen | Inicio, Quiénes somos, Voluntariado, Donaciones, Comunidad. |
| `acompanamiento-primera-carrera-de-la-mujer-mujer` | imagen | Inicio, Quiénes somos, Comunidad. |
| `campana-certificado-bomberil` | video (≈5 MB) | **Único video que se reproduce**: sección de video de Inicio (`preload="none"`, póster). Sus fotogramas se usan como imagen en Quiénes somos y Comunidad. |
| `actividad-personas-con-discapacidad-en-bomberos` | video (≈25 MB) | Solo como fotograma (`.jpg`) en Inicio, Quiénes somos y Comunidad. |
| `celebracion-23-anos-de-bomberos` | video (≈66 MB) | Solo como fotograma en la galería de Comunidad. |
| `flyer-extintor-al-dia` | imagen | Prevención (destacado), Certificado y ventas. |
| `flyer-botiquin-tabla-fel` | imagen | Prevención (destacado), Certificado y ventas, Inicio, Servicios. |
| `flyer-incendios-forestales` | imagen | Prevención (campañas), Inicio, Servicios. |
| `flyer-golpes-de-calor` | imagen | Prevención (campañas). |
| `flyer-accidentes-de-transito-choque` | imagen | Prevención (campañas), Inicio, Servicios. |
| `flyer-accidentes-de-transito-fotos` | imagen | Prevención (campañas), Certificado y ventas. |
| `flyer-seguridad-escolar` | imagen | Prevención (campañas), Inicio, Servicios. |
| `flyer-matpel-cuartos-de-aseo` | imagen | Prevención (campañas), Servicios. Muestra teléfonos no verificados (ver abajo). |
| `flyer-certificado-seguridad-humana` | imagen | Certificado y ventas (y su `og:image`), Servicios. |
| `flyer-venta-recarga-extintores` | imagen | Certificado y ventas. |
| `importancia-del-extintor-flayer` | imagen | Certificado y ventas (tile «Asesoría profesional»), galería de Comunidad. |
| `importancia-del-botiquin-flayer` | imagen | Certificado y ventas (tile «Botiquines»), galería de Comunidad. |

### Sin uso en el sitio

| Slug | Motivo |
|---|---|
| `logo-bomberos-hd` | Reserva en alta resolución. |
| `acompanamiento-entrega-de-vehiculos-acompanamiento-grupal` | Tiene marca de agua («Alcalde»). |
| `acompanamiento-entrega-de-vehiculos-acompanamiento` | Tiene marca de agua. |
| `flyer-certificado-prevencion` | Sirvió para confirmar la dirección de la estación. |
| `flyer-visita-tecnica` | Su lista de inspección ya está transcrita como texto. |
| `flyer-servicios-disponibles` | Su lista de ventas ya está transcrita como texto. |

## Reglas de uso en el HTML

- **Imagen LCP (hero):** `fetchpriority="high"` y un `<link rel="preload" as="image">` cuyo
  `imagesrcset`/`imagesizes` sea **idéntico** al `srcset`/`sizes` del `<img>`. Si difieren, el navegador
  descarga dos variantes.
- **Resto de imágenes:** `loading="lazy"`, `decoding="async"`, `width` y `height` reales, `srcset` y
  `sizes` cuando la imagen cambia de tamaño entre dispositivos.
- **Video:** `preload="none"`, `playsinline`, póster de Cloudinary y reproducción al pulsar.
- **Texto alternativo** descriptivo en cada imagen con contenido; `alt=""` y `aria-hidden` en las
  decorativas (el logo de la cabecera va con `alt=""` porque el enlace ya tiene `aria-label`).
- `preconnect` a `https://res.cloudinary.com` en cada página.
- No incrustar texto importante solo dentro de una imagen: los flyers se acompañan de su contenido en
  texto.

## Cómo añadir un medio nuevo

1. Copiar el archivo a `Contenido/` con un nombre descriptivo (el nombre se convierte en el slug).
2. `python scripts/subir_a_cloudinary.py imagen` (o `video`).
3. Tomar el `public_id` de `cloudinary-urls.json` y construir la URL con el patrón de arriba.
4. Si es una foto con personas identificables, confirmar antes que hay autorización de uso de imagen
   (pregunta 7.3 del cuestionario legal).
5. Actualizar la tabla de inventario de este documento.

Para reemplazar una imagen manteniendo la URL, subir un archivo con el mismo nombre (se sobrescribe).
Ojo: Cloudinary y los navegadores pueden servir la versión anterior un tiempo por caché.

## Pendientes

- **Logo vectorial (SVG)** y versión monocromática para el pie y fondos oscuros.
- **Fotos sin marca de agua** de la entrega de vehículos.
- **Subtítulos o transcripción** de los videos (WCAG 1.2.2).
- **Fotos propias** de la estación, operativos y retratos del equipo.
- **Copia de seguridad** de los originales: hoy viven en la carpeta local `Contenido/` y en Cloudinary.
  Si se pierde la cuenta de Cloudinary, desaparece toda la media del sitio. Dónde más hay copia:
  **Por confirmar**.

## Inconsistencias detectadas

- `CONTEXTO-DESARROLLO.md` (líneas 113–114) dice que `importancia-del-extintor-flayer` e
  `importancia-del-botiquin-flayer` están «reemplazados, sin uso». **Siguen en uso** en
  `certificado-y-ventas.html` (líneas 473–475 y 535–537) y en la galería de `comunidad.html`
  (líneas 296–303).
- El flyer viejo del extintor muestra en la etiqueta del extintor «Próxima revisión 05/2025», una fecha
  ya pasada en una pieza cuyo mensaje es «tener al día tu extintor». Ninguno de los dos flyers viejos
  muestra un teléfono (revisado sobre los originales de `Contenido/`).
- El flyer de MatPel muestra los teléfonos 310 575 0493 y 320 834 0595, no verificados con la entidad.
  No se publican como texto, pero sí dentro de la imagen.
