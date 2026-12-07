# 01 · Visión y alcance

> Corte: 6 de diciembre de 2026. Fuentes: `PLAN-DE-ACCION.md` §1–2 y §11, `CONTEXTO-DESARROLLO.md` §1,
> y el código de `web/` y `portal/`.

## El problema

Antes del proyecto, el Cuerpo de Bomberos Voluntarios de Restrepo solo tenía presencia digital dispersa:
Facebook, Instagram y un WordPress antiguo y básico (`PLAN-DE-ACCION.md` §2.1). No había un sitio propio
que informara a la comunidad, captara voluntarios, facilitara donaciones, publicara prevención ni
explicara los trámites que la entidad cobra.

Además, la entidad se sostiene en parte con **servicios técnicos de pago**: la expedición del
certificado de seguridad humana y la venta y recarga de equipos. Hacerlos visibles y fáciles de
contratar es parte del propósito del sitio.

Un segundo problema apareció con el certificado: cada establecimiento tenía que volver a la estación
para recibirlo. El portal de certificados resuelve esa entrega.

## Objetivos

| # | Objetivo | Cómo lo cubre lo construido |
|---|---|---|
| 1 | **Informar** a la comunidad: quiénes somos, servicios, ubicación, contacto. | Páginas Inicio, Quiénes somos, Servicios y Contacto; barra de emergencias 119/123 en todas las páginas. |
| 2 | **Captar voluntarios.** Es la conversión principal del sitio. | CTA global «Ser voluntario» en la navegación; página Voluntariado con requisitos, proceso y formulario. |
| 3 | **Recibir apoyo y donaciones.** | Página Donaciones con en qué se invierte, formas de apoyar y canales (WhatsApp, correo, estación). Sin pasarela de pagos. |
| 4 | **Prevención y noticias.** | Página Prevención (consejos, flyers, campañas, preguntas frecuentes) y página Comunidad (actividades y galería). No hay blog dinámico. |
| 5 | **Promover los servicios de pago** que sostienen a la entidad. | Página Certificado y ventas (entra al menú como «Certificados»). |
| 6 | **Entregar el certificado sin volver a la estación.** | Portal de certificados en `portal/` (rama `portal-certificados`). |

Los objetivos 1 a 4 vienen del plan original; el 5 y el 6 se añadieron en agosto de 2026 al recibir el
material de la entidad.

No hay métricas de éxito definidas (visitas, postulaciones, certificados descargados). **Por confirmar**
con el dueño del proyecto si se quieren medir y cómo; hoy el sitio no tiene analítica.

## Públicos

| Público | Qué necesita | Dónde lo encuentra |
|---|---|---|
| Comunidad de Restrepo y su zona de influencia | Saber a quién llamar en una emergencia, quiénes son, cómo prevenir riesgos. | Barra de emergencias, Inicio, Prevención, Contacto. |
| Personas que quieren ser voluntarias | Requisitos, proceso y una forma fácil de postularse. | Voluntariado (formulario a WhatsApp). |
| Donantes (personas y empresas) | Por qué donar, en qué se usa, cómo hacerlo. | Donaciones. |
| Comercios, empresas y organizadores de eventos | Cómo obtener el certificado de seguridad humana y dónde comprar o recargar equipos. | Certificado y ventas. |
| Establecimientos ya certificados | Descargar su certificado vigente y los anteriores. | Portal de certificados. |
| Personal administrativo de la estación | Crear cuentas, subir certificados, restablecer contraseñas, ver quién descargó. | Panel `/gestion/` del portal. |
| La entidad (junta, representante legal) | Un sitio confiable, con datos correctos y sin compromisos legales que no puedan sostener. | Todo el sitio; cuestionario legal. |

## Alcance actual (construido)

**Sitio estático (`web/`, rama `main`)**

- 11 páginas: Inicio, Quiénes somos, Servicios, Certificado y ventas, Prevención, Comunidad,
  Voluntariado, Donaciones, Contacto, Política de datos y 404.
- Sistema de diseño propio derivado del logo (rojo, verde y dorado), accesibilidad AA como regla.
- Formularios de voluntariado y contacto que arman un mensaje y abren WhatsApp.
- SEO completo (títulos, Open Graph, JSON-LD, sitemap) apuntando al dominio definitivo, con un bloqueo
  de indexación temporal mientras no exista el dominio.
- Media servida desde Cloudinary.
- Despliegue en Railway con Caddy y cabeceras de seguridad.

**Portal de certificados (`portal/`, solo rama `portal-certificados`)**

- Panel administrativo para crear cuentas de establecimientos y subirles el certificado en la misma
  pantalla.
- Acceso del establecimiento con NIT o cédula, descarga del certificado vigente e historial.
- Archivos privados, bitácora de descargas, bloqueo por intentos fallidos en el login del portal.

## Fuera del alcance actual

Nada de esto existe hoy en el código:

- Blog o noticias dinámicas con panel de edición (Comunidad es una página estática).
- Backend para formularios: las postulaciones y mensajes no se guardan en base de datos ni llegan por
  correo.
- Pasarela de pagos para donaciones, certificados o equipos. No se publican precios.
- Página de términos y condiciones.
- Área privada para voluntarios, gestión de turnos o reportes.
- Modo oscuro en el sitio público (el portal sí respeta el tema oscuro del admin de Django).
- Analítica o píxeles de seguimiento.
- Recuperación de contraseña por correo y avisos de vencimiento en el portal.

## Hoja de ruta

**Plan original (`PLAN-DE-ACCION.md` §11, junio de 2026)**

- Fase 1: sitio informativo hecho en Django con Django Admin, formularios guardados en base de datos,
  despliegue en Render con Postgres.
- Fase 2: editor enriquecido, gestión de voluntarios, SMTP, media en la nube, Turnstile, analítica.
- Fase 3: API REST, donaciones en línea, área de voluntarios.

**Lo que pasó en realidad**

- Junio–agosto de 2026: se construyó primero un **sitio estático** en `web/`, con la estructura pensada
  para portarse 1:1 a plantillas Django (nombres de componentes del catálogo del plan).
- La media en la nube (Cloudinary), prevista para la Fase 2, se adelantó desde el primer día.
- Agosto de 2026: se construyó el **portal de certificados en Django** como servicio aparte, no como
  parte de un monolito.
- Diciembre de 2026: se adopta SDD; se crean `docs/` y `specs/`.

**Próximos pasos previstos**

- Portar el sitio estático a Django (indicado como fase siguiente en `CONTEXTO-DESARROLLO.md` y en las
  notas del proyecto). Cómo se relacionará con el portal (mismo proyecto Django o dos servicios):
  **Por confirmar**.
- Las iniciativas nuevas se definen en `specs/`. Al escribir este documento existen
  `001-rediseno-mobile-first` y `002-certificado-bomberil` (en redacción en paralelo); su contenido manda
  sobre esta sección.
- Desplegar el portal y conectar `certificados.bomberosrestrepo.org` cuando exista el dominio.

## Principios que no se negocian

Tomados de `CONTEXTO-DESARROLLO.md` §3 y §7 y verificados en el código:

- **Las líneas 119 y 123 siempre a la vista**, incluso con el menú móvil abierto.
- **Accesibilidad AA**: contraste, foco visible, un solo `h1`, nunca informar solo por color.
- **No inventar datos**: ni cifras de voluntarios ni número de emergencias. Lo que no está confirmado
  no se publica como hecho.
- **El sitio no es canal de emergencias**: los formularios y WhatsApp no reemplazan al 119/123.
- **Rendimiento**: imágenes optimizadas por Cloudinary, carga diferida, JavaScript mínimo.
- **Sin emojis como iconos**: una sola familia de iconos SVG (estilo Lucide).

## Diferencias con el plan de acción

| Tema | `PLAN-DE-ACCION.md` | Lo construido |
|---|---|---|
| Tecnología de la Fase 1 | Monolito Django con Admin | Sitio estático en `web/` + portal Django aparte solo para certificados |
| Mapa del sitio | `/noticias/`, `/galeria/`, `/servicios/<slug>/`, páginas `/gracias/` | `comunidad.html` reúne noticias y galería; no hay detalle de servicios; el éxito del formulario se muestra en la misma página; se añadieron `certificado-y-ventas.html` y `prevencion.html` |
| Menú | Inicio · Quiénes somos · Servicios · Voluntariado · Donaciones · Noticias · Galería · Contacto | Inicio · Quiénes somos · Servicios · Certificados · Prevención · Comunidad · Contacto + CTA «Ser voluntario» |
| Formularios | Guardan en base de datos y envían correo | Abren WhatsApp con el mensaje armado; no queda registro |
| Donaciones | Datos bancarios editables | Sin datos bancarios: se coordina por WhatsApp, correo o en la estación |
| Animaciones | Librería AOS | `IntersectionObserver` propio en `main.js` |
| Despliegue | Render + Postgres | Railway + Caddy (sitio); Railway + gunicorn + volumen (portal) |
| Sobretasa bomberil del 7 % | Se publicaba como dato de transparencia | Se retiró la cifra del 7 % (commit `c6a94db`); queda una mención genérica a la sobretasa en Quiénes somos |
| Datos de contacto | Dirección y teléfono de investigación | Reemplazados por los datos oficiales (ver [07](07-datos-de-la-entidad.md)) |
