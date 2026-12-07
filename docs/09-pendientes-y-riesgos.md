# 09 · Pendientes y riesgos

> Corte: 6 de diciembre de 2026. Consolida los pendientes de `CONTEXTO-DESARROLLO.md` §9,
> `portal/README.md` («Pendientes») y `PREGUNTAS-LEGALES-CLIENTE.md`, más los riesgos detectados al
> revisar el código para esta documentación.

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

## Pendientes técnicos

Ordenados por prioridad sugerida.

| # | Pendiente | Prioridad | Notas |
|---|---|---|---|
| T1 | Comprar `bomberosrestrepo.org`, conectarlo en Railway y retirar el bloqueo de indexación | Alta | Checklist en [05](05-despliegue-y-operacion.md#checklist-para-conectar-el-dominio). |
| T2 | Desplegar el portal (servicio 2, volumen `/data`, Postgres) y conectar `certificados.bomberosrestrepo.org` | Alta | Depende de T1. |
| T3 | Decidir cómo fusionar `portal-certificados` en `main` sin publicar un enlace roto | Alta | Ver [08](08-historial-y-estado.md#qué-hay-en-portal-certificados-que-no-está-en-main). |
| T4 | Respaldo periódico del volumen y la base del portal | Alta (antes de cargar datos reales) | Hoy no hay copia automática. |
| T5 | Bloqueo por intentos fallidos también en el login del panel (`/gestion/login/`) | Alta (antes de abrir el portal) | Ver riesgo R3. |
| T6 | Corregir la política de datos: WhatsApp (Meta, servidores fuera de Colombia), datos del portal (contacto, IP, navegador), mapas y fuentes de Google | Alta | Cuestionario 9.4. |
| T7 | Redactar y publicar términos y condiciones | Alta | Depende del cuestionario. |
| T8 | Sustituir los `iframe` de Google Maps por imagen + botón «Ver mapa» | Media | Cuestionario 7.1. |
| T9 | Backend real de formularios (registro en base de datos y aviso por correo) | Media | Probablemente con el porte a Django. |
| T10 | CSP estricta con *nonces* o hashes (sitio y portal) | Media | Ver [05](05-despliegue-y-operacion.md#cabeceras-de-seguridad). |
| T11 | Auto-alojar las fuentes (Archivo e Inter) | Media | Rendimiento y privacidad. |
| T12 | Subtítulos de video | Media | Depende de la entidad o de transcribirlos. |
| T13 | Eliminar o reescribir `scripts/build_pages.mjs` | Media | Obsoleto y con datos incorrectos. |
| T14 | Recuperación de contraseña por correo, avisos de vencimiento y carga masiva por CSV en el portal | Media | `portal/README.md`. |
| T15 | Páginas 404 y 500 propias en el portal | Baja | — |
| T16 | Actualizar los documentos desfasados (`CONTEXTO-DESARROLLO.md`, `portal/README.md`, `README.md`) | Baja | Lista en [08](08-historial-y-estado.md#documentos-desfasados-frente-al-código). |
| T17 | Revisión legal de `politica-de-datos.html` (hoy dice «texto modelo») | Alta | Junto con T6. |
| T18 | Excluir `portal/` del contexto de Docker del sitio (`.dockerignore` de la raíz) | Baja | Solo afecta a builds locales. |
| T19 | Portar el sitio a Django | Fase siguiente | Definir en `specs/`. |

## Riesgos

Escala: **A** alto, **M** medio, **B** bajo.

| # | Riesgo | Prob. | Impacto | Mitigación propuesta |
|---|---|---|---|---|
| R1 | **El sitio no aparece en Google** mientras siga el bloqueo de indexación y no haya dominio. | A | A | T1. Mientras tanto, difundir el enlace por WhatsApp y redes. |
| R2 | **Enlace roto al portal** si se fusiona `portal-certificados` en `main` antes de que exista `certificados.bomberosrestrepo.org`. | M | M | T2 antes de fusionar, o fusionar ocultando el bloque `#descargar`. |
| R3 | **El panel `/gestion/` no tiene freno a la fuerza bruta.** El bloqueo de `IntentoFallido` solo está en la vista de login del portal; el login del admin de Django usa el mismo backend pero sin contador. La ruta configurable (`ADMIN_URL`) solo oculta. | M | A | T5 (por ejemplo, aplicar el mismo contador en el login del admin o usar `django-axes`), contraseñas largas para el personal. |
| R4 | **`ADMIN_PASSWORD` olvidada en Railway** restablece la contraseña del superusuario y sus permisos en cada despliegue o reinicio (`crear_admin` corre siempre). | M | A | Borrarla tras el primer arranque; añadirlo a la checklist de despliegue. |
| R5 | **Pérdida de certificados o de la base** del portal: sin respaldos; sin volumen se pierden en cada despliegue. | M | A | T4; verificar el volumen antes de cargar datos. |
| R6 | **Postulaciones y mensajes sin registro**: dependen de que el visitante envíe el WhatsApp y de que alguien lo lea; la evidencia del consentimiento queda solo en el chat. | A | M | T9. |
| R7 | **Política de datos que no refleja lo que hace el sistema**: dice que no se ceden datos a terceros, pero los formularios pasan por WhatsApp (Meta); no menciona los datos del portal (responsable, teléfono, correo, IP y navegador de cada descarga, conservados sin plazo). | A | A | T6, T17. |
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
  - `portal/cuentas/tests.py` y `portal/certificados/tests.py`: contraseñas de prueba.
