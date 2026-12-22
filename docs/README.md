# Documentación del proyecto: sitio web y portal de certificados

**Cuerpo de Bomberos Voluntarios de Restrepo (Meta, Colombia)**

> **¿Retoma el trabajo?** Empiece por [00 · Empezar aquí](00-empezar-aqui.md): estado al 21 de diciembre
> de 2026, ramas, siguiente paso y reglas de trabajo.
>
> Documentación consolidada con corte al **6 de diciembre de 2026**.
> Último commit del repositorio: **3 de agosto de 2026** (`9c31e6d`, rama `portal-certificados`).
>
> **Actualización del 7 de diciembre de 2026** (rama `portal-certificados`): [04](04-portal-certificados.md),
> [05](05-despliegue-y-operacion.md), [08](08-historial-y-estado.md) y
> [09](09-pendientes-y-riesgos.md) incluyen la consulta del certificado bomberil por cédula (spec
> [`002-certificado-bomberil`](../specs/002-certificado-bomberil/)). El resto conserva el corte del 6.
>
> **Fuente de verdad:** el código. Esta carpeta se escribió leyendo el código y contrastándolo con
> los documentos anteriores (`README.md`, `CONTEXTO-DESARROLLO.md`, `PLAN-DE-ACCION.md`,
> `PREGUNTAS-LEGALES-CLIENTE.md`, `portal/README.md`). Cuando un documento anterior dice otra cosa
> que el código, aquí se indica. Lo que no se pudo confirmar va marcado como **Por confirmar**.

---

## Resumen ejecutivo

**Qué es.** El sitio web institucional del Cuerpo de Bomberos Voluntarios de Restrepo, una entidad sin
ánimo de lucro fundada en 2003. Tiene dos piezas:

1. **Sitio público** (`web/`): 11 páginas estáticas (HTML, CSS y JavaScript sin dependencias) que
   informan a la comunidad, captan voluntarios, orientan a donantes, publican prevención y promueven
   los **servicios de pago que sostienen a la entidad**: el certificado de seguridad humana
   (Ley 1575 de 2012, art. 42) y la venta y recarga de extintores y otros equipos.
2. **Portal de certificados** (`portal/`): una aplicación Django aparte. El personal administrativo crea
   la cuenta de cada establecimiento y le sube su certificado; el establecimiento entra con su NIT o
   cédula y lo descarga cuando quiera.

Fotos y videos viven en **Cloudinary**, no en el repositorio. El sitio se despliega en **Railway** con
**Caddy** cada vez que se hace push a `main`.

**Para quién.** Habitantes de Restrepo y su zona de influencia, personas que quieren ser voluntarias,
donantes, comercios y empresas que necesitan el certificado o comprar equipos, y el personal
administrativo de la estación.

**Estado actual.**

| Pieza | Estado | Detalle |
|---|---|---|
| Sitio estático (`web/`) | Construido, en `main` | 11 páginas, desplegado en la URL provisional de Railway (la URL exacta no está en el repo: **Por confirmar**). |
| Dominio `bomberosrestrepo.org` | No comprado a agosto de 2026 | Estado actual **Por confirmar**. El código sigue preparado para ese dominio. |
| Bloqueo de indexación temporal | Activo | Verificado el 2026-12-06: `noindex` en las 9 páginas públicas y `Disallow: /` en `robots.txt`. Mientras siga, el sitio no aparece en Google. |
| Portal de certificados (`portal/`) | Construido y probado, **solo en la rama `portal-certificados`** | Portal de establecimientos y, desde el 7 de diciembre de 2026, consulta del certificado bomberil por cédula (construida con supuestos pendientes de confirmar con la entidad). Desde el 16 de diciembre, también la solicitud del certificado cuando no aparece (spec 004). Desde el 17 de diciembre, el panel tiene apariencia propia (spec 005). 118 pruebas automáticas pasan (ejecutadas el 2026-12-17). No está fusionado en `main`. Desplegado en Railway el 7 de diciembre de 2026 desde esa rama, en la URL provisional `portal-certificados-production.up.railway.app` ([04](04-portal-certificados.md#servicio-desplegado-7-de-diciembre-de-2026)). |
| Formularios (voluntariado y contacto) | Funcionan por WhatsApp | No hay backend: no queda registro en base de datos. |
| Términos y condiciones | No existen | Se espera la respuesta de la entidad al cuestionario legal (`PREGUNTAS-LEGALES-CLIENTE.md`). Si ya se envió o se respondió: **Por confirmar**. |
| Política de datos | Texto modelo | Pendiente de revisión legal; no menciona WhatsApp ni el portal. |
| Fase siguiente | Prevista | Portar el sitio a Django y trabajar con SDD desde `specs/`. |

**Lo más urgente.**

1. Comprar el dominio, conectarlo en Railway y retirar el bloqueo de indexación
   ([05](05-despliegue-y-operacion.md#bloqueo-de-indexación-temporal)).
2. Decidir cuándo fusionar `portal-certificados` en `main`: al fusionar, los botones «Entrar al portal
   de certificados» y «Consultar mi certificado» quedan publicados apuntando a un subdominio que
   todavía no existe ([09](09-pendientes-y-riesgos.md)).
3. Obtener de la entidad las respuestas pendientes (cuestionario legal, cifras, servicios oficiales,
   requisitos de voluntariado, datos de donación, horario, logo SVG).
4. Antes de abrir el portal a establecimientos reales: respaldos del volumen `/data` y cambiar la
   contraseña provisional del panel. El bloqueo de intentos en `/gestion/` ya está (7 de diciembre de
   2026) y `ADMIN_PASSWORD` ya se vació en Railway.

---

## Índice

| Documento | Contenido |
|---|---|
| [00 · Empezar aquí](00-empezar-aqui.md) | Traspaso entre sesiones: qué está publicado, ramas, siguiente paso, decisiones pendientes y reglas. |
| [01 · Visión y alcance](01-vision-y-alcance.md) | Problema, objetivos, públicos, qué está dentro y fuera del alcance, hoja de ruta. |
| [02 · Arquitectura](02-arquitectura.md) | Sitio estático, portal Django, Cloudinary, Caddy y Railway, con diagramas Mermaid. |
| [03 · Sitio web](03-sitio-web.md) | Cada página y su propósito, sistema de diseño, componentes, JavaScript, accesibilidad y SEO. |
| [04 · Portal de certificados](04-portal-certificados.md) | Modelos, roles, flujos, URLs, seguridad, cómo correrlo y desplegarlo. |
| [05 · Despliegue y operación](05-despliegue-y-operacion.md) | Railway, Caddy, cabeceras, 404, cache busting, noindex, variables de entorno (solo nombres). |
| [06 · Medios en Cloudinary](06-medios-cloudinary.md) | Cuenta, script de subida, patrones de URL e inventario de medios. |
| [07 · Datos de la entidad](07-datos-de-la-entidad.md) | Ficha oficial, textos institucionales, servicios y datos que no deben reaparecer. |
| [08 · Historial y estado](08-historial-y-estado.md) | Cronología de commits por hitos y qué hay en `portal-certificados` que no está en `main`. |
| [09 · Pendientes y riesgos](09-pendientes-y-riesgos.md) | Lo que falta con la entidad y en lo técnico, y los riesgos detectados. |
| [10 · Gotchas técnicos](10-gotchas-tecnicos.md) | Trampas ya resueltas que no hay que reintroducir. |

---

## Especificaciones (SDD)

El proyecto pasa a trabajar con **spec-driven development**. La carpeta [`../specs/`](../specs/) guarda
las iniciativas: cada una en `specs/NNN-nombre-corto/` con `spec.md` (qué y por qué, criterios de
aceptación), `plan.md` (cómo) y `tasks.md` (tareas chequeables). El flujo se explica en
[`specs/README.md`](../specs/README.md).

Iniciativas creadas al momento de escribir este documento (en redacción, en paralelo):

- [`specs/001-rediseno-mobile-first/`](../specs/001-rediseno-mobile-first/)
- [`specs/002-certificado-bomberil/`](../specs/002-certificado-bomberil/)
- [`specs/003-unificacion-django/`](../specs/003-unificacion-django/) (rama `unificacion-django`)
- [`specs/004-solicitud-certificado/`](../specs/004-solicitud-certificado/)
- [`specs/005-apariencia-panel/`](../specs/005-apariencia-panel/)

Regla de trabajo: un cambio no trivial empieza con su spec en `specs/`; al cerrarlo se marcan las tareas
y se actualiza esta carpeta `docs/`.

---

## Otros documentos del repositorio

| Documento | Para qué sirve | Vigencia |
|---|---|---|
| [`../README.md`](../README.md) | Arranque rápido, despliegue y dominio. | Al día en lo esencial. En `main` no menciona el portal (eso solo está en la rama `portal-certificados`). |
| [`../CONTEXTO-DESARROLLO.md`](../CONTEXTO-DESARROLLO.md) | Documento operativo: marca, tokens, medios, contenido confirmado, reglas. | Actualizado el 2 de agosto de 2026. Tiene detalles desfasados (ver [08](08-historial-y-estado.md#documentos-desfasados-frente-al-código)). |
| [`../PLAN-DE-ACCION.md`](../PLAN-DE-ACCION.md) | Estrategia original (29 de junio de 2026). | **Histórico.** Lo construido difiere bastante (ver [01](01-vision-y-alcance.md#diferencias-con-el-plan-de-acción) y [02](02-arquitectura.md#diferencias-con-el-plan-de-acción)). Contiene datos de contacto incorrectos. |
| [`../PREGUNTAS-LEGALES-CLIENTE.md`](../PREGUNTAS-LEGALES-CLIENTE.md) | Cuestionario para la entidad antes de redactar términos y condiciones. | Vigente. Solo en la rama `portal-certificados`. |
| [`../portal/README.md`](../portal/README.md) | Manual del portal: uso diario, desarrollo local y despliegue. | Vigente salvo el número de pruebas (dice 25; son 27). |

Jerarquía cuando haya contradicción: **código > `docs/` > `CONTEXTO-DESARROLLO.md` > `PLAN-DE-ACCION.md`**.

---

## Cómo mantener esta carpeta

- Actualiza el documento afectado en el mismo cambio que toca el código.
- Cambia la fecha de corte de este README cuando hagas una revisión general.
- No escribas aquí valores secretos: las variables de entorno se documentan **solo por nombre**.
- Si un dato de la entidad cambia, primero actualiza [07](07-datos-de-la-entidad.md) y después sigue
  su lista de archivos a tocar.
