# 09 · Pendientes y riesgos

> Corte: 7 de diciembre de 2026. Consolida los pendientes de `CONTEXTO-DESARROLLO.md` §9,
> `portal/README.md` («Pendientes»), `PREGUNTAS-LEGALES-CLIENTE.md` y la spec
> `specs/002-certificado-bomberil/` (consulta del certificado bomberil por cédula), más los riesgos
> detectados al revisar el código para esta documentación.

## Pendientes con la entidad

### Contenido

| Pendiente | Impacto | Dónde se nota hoy |
|---|---|---|
| **Cifras de impacto** (voluntarios activos, emergencias por año) | Alto: la banda de cifras usa solo datos seguros (2003, años, 100 %, 24/7). | `index.html` (cifras) |
| **Lista oficial de servicios operativos** | Alto: los 9 publicados son un borrador. | `servicios.html`, Inicio |
| **Requisitos y proceso oficiales de voluntariado** | Alto: es la conversión principal del sitio. | `voluntariado.html` |
| **Datos bancarios** para donaciones (si se quieren publicar) | Medio: hoy se coordina por WhatsApp, correo o en la estación. | `donaciones.html` |
| **Horario de atención** administrativa | Medio | Contacto, política de datos, cuestionario 6.2 |
| **Palabra tapada en la visión** (se transcribió «prevención») | Bajo | `quienes-somos.html#vision` |
| Redacción exacta del **lema** | Bajo | Todo el sitio |
| Estructura del **equipo** (nombres, cargos, fotos) | Bajo | `quienes-somos.html#equipo` |
| **Historia** o línea de tiempo | Bajo | Quiénes somos |
| ¿Siguen vigentes los teléfonos del flyer de MatPel (310 575 0493 / 320 834 0595)? | Medio: se publican dentro de una imagen. | Prevención, Servicios |

### Medios

| Pendiente | Impacto |
|---|---|
| **Logo vectorial (SVG)** y versión monocromática | Medio: favicon e iconos se generan desde un PNG. |
| **Subtítulos o transcripción** de los videos | Alto en accesibilidad: hoy no se cumple WCAG 1.2.2. |
| Fotos sin marca de agua de la entrega de vehículos | Bajo |
| Fotos propias de la estación, operativos y retratos | Medio |
| Autorización de uso de imagen de las personas que aparecen (incluidos posibles menores) | Alto en lo legal (cuestionario 7.3). |

### Cuestionario legal (`PREGUNTAS-LEGALES-CLIENTE.md`)

Necesario para redactar los términos y condiciones y corregir la política de datos. Si ya se envió a la
entidad y qué respondió: **Por confirmar**. Las 9 preguntas prioritarias:

1. Representante legal y personería jurídica (1.1, 1.2).
2. Tarifa y vigencia del certificado (2.1, 2.2).
3. ¿Hay venta a distancia por WhatsApp? (3.1) — define si aplica el derecho de retracto (Ley 1480 de 2011).
4. Garantía de equipos y recargas (3.2).
5. Certificado de donación y Régimen Tributario Especial (4.1).
6. Edad mínima del voluntariado y si aceptan menores (5.1).
7. Correo y responsable de las PQRS (6.1).
8. Qué hacer con el mapa de Google y las cookies (7.1). Recomendación técnica: imagen estática con botón
   «Ver mapa».
9. ¿Reciben recursos públicos del municipio? (8.1) — si es así, probablemente aplica la Ley 1712 de 2014
   (transparencia).

Cada pregunta del cuestionario trae el supuesto que se usa si la entidad no responde.

La sección 9 del cuestionario (9.1 a 9.4) recoge las preguntas legales de la consulta por cédula; el
cierre pasó a ser la sección 10.

### Certificado bomberil por cédula (spec 002)

La función está construida en la rama `portal-certificados` **con los supuestos del borrador** (spec
§7), por decisión del usuario del 6 de diciembre de 2026. Las preguntas se llevan a una reunión con la
entidad. Si una respuesta difiere del supuesto, se corrige primero la spec y después el código.

| Pregunta | Supuesto con el que se construyó | Qué cambia si la respuesta es otra |
|---|---|---|
| **PA-1** ¿Qué es el «certificado bomberil»? | Certificados de personas (cursos y capacitaciones), distintos del de seguridad humana. | Mucho: si es el de seguridad humana consultado por cédula (o ambos), hay que replantear las cuentas y contraseñas de establecimientos (`plan.md` §12). |
| **PA-2** ¿Basta la cédula sola? | Sí, con freno por IP, campo trampa y registro de consultas. | Se añade un segundo dato en el formulario; el punto de extensión está en `bomberil/views.py` (`consultar`). |
| **PA-3** ¿La entidad recoge la autorización del titular? | Sí: casilla obligatoria en el panel. Se recomienda sumarla al formato de inscripción de los cursos. | Si no la recoge, no se debería publicar nada hasta tenerla. |
| **PA-4** ¿Hace falta la carga masiva? | No por ahora: «Grabar y añadir otro». | Fase P2 (T-12 a T-14). |
| **PA-5** ¿Los certificados vencen? | Cada curso define su vigencia en meses, o ninguna. | Solo datos en el panel. |
| **PA-6** ¿Lista fija de cursos? | Sí, administrada en el panel. | Pasar a texto libre. |
| **PA-7** ¿Cómo lo llama la entidad? | «Certificado bomberil». | Cambiar textos. |
| **PA-8** ¿Cuánto se guardan los registros de consultas? | 90 días (`BOMBERIL_RETENCION_DIAS`). | Una variable de entorno. |

También queda por medir con una persona del personal cuánto tarda en cargar 30 certificados (CE-4 de
la spec).

### Solicitud del certificado (spec 004)

Construida el 16 de diciembre de 2026 con las decisiones del usuario (datos que se piden y aviso por
WhatsApp desde el panel) y estos supuestos, que hay que confirmar con la entidad:

| Pregunta | Supuesto | Qué cambia si la respuesta es otra |
|---|---|---|
| **PA-3** ¿Cuánto se guardan las solicitudes cerradas? | 180 días (`BOMBERIL_SOLICITUDES_RETENCION_DIAS`). | Una variable de entorno. |
| **PA-4** ¿Pedir el certificado tiene costo? | La página no cobra; si hay costo, el personal lo informa por WhatsApp. | Texto de la confirmación, o un flujo de pago (fuera del alcance). |
| **PA-5** ¿En cuánto tiempo responde la estación? | La confirmación no promete plazo. | Texto de la confirmación. |
| **PA-6** ¿Los establecimientos piden por aquí? | No: solo personas y cursos. | Otro formulario en el portal de establecimientos. |
| **PA-7** Política de datos | Finalidad nueva redactada en `web/politica-de-datos.html` de la rama del portal. | Revisión legal (T6, T17). |

## Pendientes técnicos

Ordenados por prioridad sugerida.

| # | Pendiente | Prioridad | Notas |
|---|---|---|---|
| T1 | Comprar `bomberosrestrepo.org`, conectarlo en Railway y retirar el bloqueo de indexación | Alta | Checklist en [05](05-despliegue-y-operacion.md#checklist-para-conectar-el-dominio). |
| T2 | Conectar `certificados.bomberosrestrepo.org` al portal | Alta | Depende de T1. El portal ya está desplegado (7 de diciembre de 2026, servicio `portal-certificados`, SQLite en el volumen `/data`, URL provisional de Railway). |
| T3 | Decidir cómo fusionar `portal-certificados` en `main` sin publicar un enlace roto | Alta | Ver [08](08-historial-y-estado.md#qué-hay-en-portal-certificados-que-no-está-en-main). |
| T4 | Respaldo periódico del volumen y la base del portal | Alta (antes de cargar datos reales) | Hoy no hay copia automática. |
| T5 | ~~Bloqueo por intentos fallidos también en el login del panel (`/gestion/login/`)~~ | **Hecho** (7 de diciembre de 2026) | `PanelLoginForm` con el mismo contador `IntentoFallido` que el portal; 7 pruebas. Ver R3. |
| T6 | Corregir la política de datos: WhatsApp (Meta, servidores fuera de Colombia), datos del portal (contacto, IP, navegador), mapas y fuentes de Google | Alta | Cuestionario 9.4. |
| T7 | Redactar y publicar términos y condiciones | Alta | Depende del cuestionario. |
| T8 | Sustituir los `iframe` de Google Maps por imagen + botón «Ver mapa» | Media | Cuestionario 7.1. |
| T9 | Backend real de formularios (registro en base de datos y aviso por correo) | Media | Probablemente con el porte a Django. |
| T10 | CSP estricta con *nonces* o hashes (sitio y portal) | Media | Ver [05](05-despliegue-y-operacion.md#cabeceras-de-seguridad). |
| T11 | Auto-alojar las fuentes (Archivo e Inter) | Media | Rendimiento y privacidad. |
| T12 | Subtítulos de video | Media | Depende de la entidad o de transcribirlos. |
| T13 | Eliminar o reescribir `scripts/build_pages.mjs` | Media | Obsoleto y con datos incorrectos. |
| T14 | Recuperación de contraseña por correo, avisos de vencimiento y carga masiva por CSV en el portal | Media | `portal/README.md`. La carga masiva de certificados bomberiles es la fase P2 de la spec 002 y depende de PA-4. |
| T15 | Páginas 404 y 500 propias en el portal | Baja | — |
| T16 | Actualizar los documentos desfasados (`CONTEXTO-DESARROLLO.md`, `portal/README.md`, `README.md`) | Baja | Lista en [08](08-historial-y-estado.md#documentos-desfasados-frente-al-código). |
| T17 | Revisión legal de `politica-de-datos.html` (hoy dice «texto modelo») | Alta | Junto con T6. |
| T18 | Excluir `portal/` del contexto de Docker del sitio (`.dockerignore` de la raíz) | Baja | Solo afecta a builds locales. |
| T19 | Portar el sitio a Django | **En construcción** | Spec 003 (rama `unificacion-django`): Fases 1 y 2 hechas el 17 de diciembre de 2026 y subidas el 21, con la spec 005 fusionada. Siguiente paso en [00](00-empezar-aqui.md#siguiente-paso-en-orden). |
| T20 | Aplicar las respuestas de la reunión (PA-1 a PA-8) a la spec 002 y después al código | Alta (antes de publicar la consulta) | Ver la tabla de la spec 002 arriba. |
| T21 | Construir la imagen Docker del portal con la consulta incluida | Media | No se pudo en el equipo de trabajo (Docker apagado); se simuló el arranque `migrate` → `clearsessions` → `crear_admin` sobre una carpeta de datos vacía. |
| T22 | Que el borrado en lote de certificados (y el de una cuenta, en cascada) borre también el PDF del disco | Alta (son datos personales) | Hoy solo el borrado uno por uno lo hace. Tarea T-19 de la spec 002. |
| T23 | Cambiar la clave provisional del superusuario del panel | Alta | La clave se entregó en el chat el 7 de diciembre de 2026 y seguía activa el 17. No se escribe en el repositorio. |

## Riesgos

Escala: **A** alto, **M** medio, **B** bajo.

| # | Riesgo | Prob. | Impacto | Mitigación propuesta |
|---|---|---|---|---|
| R1 | **El sitio no aparece en Google** mientras siga el bloqueo de indexación y no haya dominio. | A | A | T1. Mientras tanto, difundir el enlace por WhatsApp y redes. |
| R2 | **Enlaces rotos al portal** si se fusiona `portal-certificados` en `main` antes de que exista `certificados.bomberosrestrepo.org`: son dos botones en `certificado-y-ventas.html`, «Entrar al portal de certificados» (`#descargar`) y «Consultar mi certificado» (`#consulta-cedula`). | M | M | T2 antes de fusionar, o fusionar ocultando los dos bloques. |
| R3 | **Mitigado el 7 de diciembre de 2026.** El panel `/gestion/` no tenía freno a la fuerza bruta; ahora su login usa el mismo contador `IntentoFallido` que el portal (8 intentos en 15 minutos por documento o IP, compartidos entre los dos logins). Lo que queda: la ruta configurable (`ADMIN_URL`) solo oculta, y quien entre al panel puede abrir todos los certificados de personas, así que una clave débil del personal sigue siendo el punto flojo. | B | A | T5 (hecho). Contraseñas largas y distintas para cada persona del personal; no compartir la cuenta del superusuario. |
| R4 | **`ADMIN_PASSWORD` olvidada en Railway** restablece la contraseña del superusuario y sus permisos en cada despliegue o reinicio (`crear_admin` corre siempre). | M | A | Borrarla tras el primer arranque; añadirlo a la checklist de despliegue. |
| R5 | **Pérdida de certificados o de la base** del portal: sin respaldos; sin volumen se pierden en cada despliegue. | M | A | T4; verificar el volumen antes de cargar datos. |
| R6 | **Postulaciones y mensajes sin registro**: dependen de que el visitante envíe el WhatsApp y de que alguien lo lea; la evidencia del consentimiento queda solo en el chat. | A | M | T9. |
| R7 | **Política de datos que no refleja lo que hace el sistema**: dice que no se ceden datos a terceros, pero los formularios pasan por WhatsApp (Meta); no menciona los datos del portal de establecimientos (responsable, teléfono, correo, IP y navegador de cada descarga, conservados sin plazo). La consulta por cédula sí tiene su finalidad y su plazo de 90 días. | A | A | T6, T17. |
| R8 | **Afirmaciones publicadas sin confirmar** (convenio y recaudo municipal, constancia de donación, equipos certificados, formación gratuita, cobertura rural, turnos todos los días). Pueden generar compromisos que la entidad no pueda sostener. | M | M | Validar con la entidad o suavizar el texto (lista en [07](07-datos-de-la-entidad.md#afirmaciones-publicadas-que-no-están-en-la-ficha-confirmada)). |
| R9 | **Cookies de terceros sin aviso**: mapas de Google en Inicio y Contacto, y fuentes de Google en todas las páginas. | A | M | T8, T11, actualizar la política. |
| R10 | **Imágenes con personas identificables** (posibles menores) sin autorización confirmada. | M | A | Cuestionario 7.3; retirar lo que no tenga autorización. |
| R11 | **Accesibilidad**: video sin subtítulos (WCAG 1.2.2). | A | M | T12. |
| R12 | **Teléfonos no verificados dentro de imágenes** (flyer de MatPel) y fecha vencida en el flyer viejo del extintor («Próxima revisión 05/2025»). | M | B | Confirmar los números con la entidad; reemplazar el flyer viejo por `flyer-extintor-al-dia`. |
| R13 | **`scripts/build_pages.mjs` obsoleto**: tiene la dirección y el teléfono incorrectos, el menú sin «Certificados» y depende de una carpeta temporal de una sesión antigua. Si alguien lo adapta y lo ejecuta, reescribe las 8 páginas internas con contenido viejo. | B | A | T13. |
| R14 | **Regresiones por pasos manuales**: olvidar subir `?v=N`, cambiar el punto de corte del menú solo en CSS o solo en JS, o actualizar un dato en unas páginas y no en otras (los datos están repetidos decenas de veces). | M | M | Checklists de [05](05-despliegue-y-operacion.md) y [07](07-datos-de-la-entidad.md); a medio plazo, plantillas con el porte a Django. |
| R15 | **Sin CSP** en el sitio ni en el portal. | B | M | T10. |
| R16 | **Dependencia de Cloudinary**: si la cuenta se pierde o se supera la cuota del plan, desaparece toda la media. Los originales están en una carpeta local no versionada. Titular y plan de la cuenta: **Por confirmar**. | B | A | Documentar quién administra la cuenta; copia de los originales fuera del equipo de trabajo. |
| R17 | **Bloqueo por documento**: un tercero que conozca el NIT de un establecimiento puede bloquear su acceso al portal 15 minutos con 8 intentos fallidos; usuarios tras una misma IP se pueden bloquear entre sí. | B | B | Ajustar `LOGIN_MAX_INTENTOS`; contar por par documento+IP si se vuelve un problema. |
| R18 | **La contraseña generada viaja en un mensaje flash** de Django. Con el almacenamiento por defecto puede ir en la cookie `messages` (firmada, no cifrada) hasta mostrarse una vez. Va por HTTPS y al navegador del propio administrativo. | B | B | Aceptable; si se quiere, usar `SessionStorage` para los mensajes. |
| R19 | **Recursos públicos y Ley 1712 de 2014**: si la entidad recibe dinero del municipio, podría tener que publicar una sección de transparencia. | M | M | Cuestionario 8.1. |
| R20 | **Correo de Hotmail** como canal oficial: menos confianza y sin control del dominio. | B | B | Cuestionario 1.4; correo con el dominio cuando exista. |
| R21 | **Conocimiento concentrado y cuatro meses sin actividad** (agosto–diciembre de 2026). | M | M | Esta carpeta `docs/` y el flujo SDD de `specs/`. |
| R22 | **La consulta por cédula solo pide la cédula**: quien conozca la de otra persona puede descargar su certificado (nombre completo y curso). Es lo que se pidió, y hay consultas oficiales en Colombia que funcionan igual, pero el riesgo existe. | M | M | Freno por IP, campo trampa, registro de consultas y mismo mensaje con o sin registro. Si la entidad lo pide, segundo dato (PA-2, T20). |
| R23 | **Personas tras una misma IP**: los asistentes a un curso que consultan a la vez desde la misma red (la de una empresa o la de la estación) comparten el freno de 20 consultas cada 15 minutos. | M | B | `BOMBERIL_MAX_CONSULTAS` se ajusta por entorno; el aviso del freno da los canales de contacto. |
| R24 | **Certificados publicados sin autorización del titular** si la entidad no la recoge al inscribir (la casilla del panel solo deja constancia de que alguien la marcó). | M | A | PA-3: sumar la autorización al formato de inscripción de los cursos. |
| R25 | **Solicitudes falsas o en masa** desde el formulario público. | M | B | Freno de 5 por hora por IP, campo trampa, sin duplicados; el personal las marca «No encontrada». Spec 004. |

## Revisión de secretos

Revisión hecha el 2026-12-06 sobre todos los commits de todas las ramas:

- **No hay secretos reales versionados.** Nunca se commiteó un `.env` (solo `.env.example` y
  `portal/.env.example`, con valores de ejemplo o vacíos). `cloudinary-urls.json` tampoco se versionó.
- El `.env` de la raíz existe en el equipo de trabajo, está en `.gitignore` y no se leyó para esta
  documentación.
- Valores fijos que **no son secretos de producción** pero conviene conocer:
  - `portal/config/settings.py` línea 36: clave de desarrollo que solo se usa con `DEBUG=1` y sin
    `SECRET_KEY`. Con `DEBUG` apagado, la aplicación se niega a arrancar sin una clave real.
  - `portal/Dockerfile` línea 21: valores de usar y tirar para `SECRET_KEY` y `ALLOWED_HOSTS`, solo para
    ejecutar `collectstatic` durante la construcción de la imagen.
  - `portal/cuentas/tests.py`, `portal/certificados/tests.py` y `portal/bomberil/tests.py`: contraseñas
    de prueba.
