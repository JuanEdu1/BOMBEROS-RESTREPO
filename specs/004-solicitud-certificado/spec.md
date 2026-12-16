# 004 · Solicitud del certificado bomberil — Spec

| | |
|---|---|
| **Estado** | **Aprobada — Desplegada el 16 de diciembre de 2026** ([tasks.md](tasks.md), T411). El 15 de diciembre de 2026 el usuario eligió las respuestas recomendadas a PA-1, PA-2 y el orden de trabajo, y pidió construir enseguida («Construye de una»). Revisará la spec después; si algo no le cuadra, se corrige aquí primero y luego el código. |
| **Fecha** | 15 de diciembre de 2026 |
| **Pieza** | Portal (`portal/`, app `bomberil`) |
| **Rama** | `portal-certificados` |
| **Documentos** | [plan.md](plan.md) · [tasks.md](tasks.md) |
| **Depende de** | Spec 002 (consulta por cédula, ya desplegada). Va antes que la spec 003 (decisión del usuario). |

---

## 1. Problema

Hoy, si una persona consulta su cédula en `/consulta/` y su certificado no aparece, la página solo le
dice «No encontramos certificados» y le da el WhatsApp y el correo de la estación. El pedido queda por
fuera del sistema:

- no hay registro de quién pidió qué ni cuándo;
- el personal no tiene una lista de certificados pendientes por cargar;
- la persona tiene que explicar por chat qué curso hizo y cuándo, y nadie le confirma que su pedido
  llegó.

## 2. Objetivo

Que la persona **pida su certificado desde la página**, con sus datos, y que el personal lo vea en el
panel, lo atienda cargando el certificado y le avise por WhatsApp. El certificado se sigue entregando
por la consulta de la spec 002: la solicitud no envía archivos.

## 3. Alcance

**Entra**

1. Formulario público de solicitud en `/consulta/solicitar/`, enlazado desde la consulta y desde «No
   encontramos certificados».
2. Registro de solicitudes en el panel, con estados (pendiente, en proceso, atendida, no encontrada) y
   notas internas.
3. Desde una solicitud, cargar el certificado con los datos ya escritos; al guardarlo, la solicitud
   queda atendida y enlazada.
4. Botón para escribirle a la persona por WhatsApp con un mensaje listo según el estado.
5. Freno contra el abuso, campo trampa y sin solicitudes duplicadas.
6. Retención: las solicitudes cerradas se borran solas pasado un plazo.
7. Documentación.

**No entra** (queda registrado)

- Aviso por correo automático (PA-2: se eligió WhatsApp manual).
- Cobro o pago en línea (PA-4).
- Que la persona consulte el estado de su solicitud en la página: P2.
- Adjuntar fotos o documentos a la solicitud.
- Solicitudes del certificado de seguridad humana de los establecimientos (PA-6).

## 4. Historias de usuario y criterios de aceptación

### HU-1 · Pedir el certificado

**Dado** que una persona no encuentra su certificado, **cuando** escribe su tipo y número de documento,
su nombre completo, el curso, la fecha aproximada del curso y su WhatsApp, marca la autorización de
datos y envía, **entonces**:

- **CA-1.1** ve una confirmación que le dice que el personal revisará su pedido y le escribirá por
  WhatsApp;
- **CA-1.2** la solicitud queda en el panel como **pendiente**;
- **CA-1.3** la cédula no aparece en ninguna dirección del navegador (envío por POST y redirección).

### HU-2 · Llegar desde la consulta

**Cuando** una consulta no tiene resultados, **entonces** la página ofrece «Solicitar mi certificado» y
el formulario llega con el número de documento ya escrito (tomado de la sesión, no de la dirección).
La página de la consulta también ofrece el enlace, para quien llega directo.

### HU-3 · Errores claros

**Cuando** falta un dato, el WhatsApp no es un número válido o no marcó la autorización, **entonces** el
formulario vuelve con el mensaje junto al campo y con lo que ya había escrito.

- **CA-3.1** Si el curso no está en la lista, puede elegir «Otro o no lo recuerdo» y escribirlo; uno de
  los dos es obligatorio.
- **CA-3.2** El WhatsApp acepta un celular colombiano de 10 dígitos (con o sin espacios, con o sin +57)
  o un número internacional que empiece por `+`.

### HU-4 · El personal ve las solicitudes

**Dado** un miembro del personal con permiso, **cuando** abre «Solicitudes» en el panel, **entonces**:

- **CA-4.1** ve primero las pendientes, con nombre, documento, curso, fecha de la solicitud y estado;
- **CA-4.2** puede filtrar por estado y curso, y buscar por cédula con o sin puntos o por nombre;
- **CA-4.3** al abrir una, ve los datos que envió la persona y los certificados ya cargados para esa
  cédula, si hay.

### HU-5 · Cargar el certificado desde la solicitud

**Cuando** pulsa «Cargar el certificado» en una solicitud, **entonces** se abre el alta del certificado
con el tipo y número de documento, el nombre y el curso ya llenos. **Y** al guardar, la solicitud queda
**atendida**, enlazada a ese certificado, con quién la atendió y cuándo, y el panel vuelve a la solicitud
para avisar por WhatsApp.

### HU-6 · Avisar por WhatsApp

**Cuando** pulsa «Escribir por WhatsApp», **entonces** se abre WhatsApp con el número de la persona y un
mensaje según el estado:

- atendida: el certificado ya está y se descarga con la cédula en la dirección de la consulta;
- no encontrada: no encontramos el registro del curso y se le pide comunicarse;
- otros estados: un saludo con el nombre y el curso, para seguir la conversación.

### HU-7 · Abuso

- **CA-7.1** Desde una misma conexión se aceptan como máximo 5 solicitudes por hora; la siguiente ve un
  aviso de esperar (HTTP 429).
- **CA-7.2** Si llega lleno el campo trampa, no se guarda nada y se responde con la misma confirmación.
- **CA-7.3** Si ya hay una solicitud abierta (pendiente o en proceso) con el mismo documento y el mismo
  curso, no se crea otra y la respuesta es la misma confirmación: no se revela si existía.

### HU-8 · Datos personales

- **CA-8.1** La autorización de tratamiento de datos es obligatoria, con un aviso que dice para qué se
  usan los datos y enlaza la política.
- **CA-8.2** Las solicitudes atendidas o no encontradas se borran solas a los 180 días (configurable).
  Las abiertas no se borran.
- **CA-8.3** Solo el personal con permiso sobre las solicitudes las ve; un visitante no puede abrir el
  panel ni ver solicitudes ajenas.

## 5. Requisitos no funcionales

| | |
|---|---|
| **RNF-1** | Accesibilidad como en la spec 002: etiquetas visibles, errores enlazados al campo, objetivos táctiles de 44 px, sin scroll horizontal a 390 px y un solo `h1`. |
| **RNF-2** | Sin dependencias nuevas ni cookies de terceros (sin CAPTCHA externo). |
| **RNF-3** | Textos en español de Colombia, claros para alguien que no es técnico. |
| **RNF-4** | Las páginas de la solicitud no se guardan en caché (llevan CSRF y datos personales). |

## 6. Criterios de éxito (medibles)

| CE | Criterio | Cómo se mide |
|---|---|---|
| **CE-1** | Cada criterio de las HU-1 a HU-8 tiene al menos una prueba, y todas las pruebas del portal pasan. | `manage.py test` |
| **CE-2** | La persona completa la solicitud en un celular en 1 minuto o menos. | Recorrido manual a 390 px |
| **CE-3** | Del alta desde la solicitud a «atendida» sin volver a escribir cédula, nombre ni curso. | Prueba automática y recorrido en el panel |
| **CE-4** | 0 solicitudes abiertas duplicadas por documento y curso. | Prueba automática |

## 7. Preguntas abiertas

| | Pregunta | Respuesta o supuesto |
|---|---|---|
| **PA-1** | ¿Qué datos pide la solicitud? | **Decidido** (15-dic): tipo y número de documento, nombre completo, curso, fecha aproximada y WhatsApp, más la autorización de datos. |
| **PA-2** | ¿Cómo se entera la persona? | **Decidido** (15-dic): el personal le escribe por WhatsApp desde el panel, con un mensaje listo. |
| **PA-3** | ¿Cuánto tiempo se guardan las solicitudes cerradas? | Supuesto: 180 días (`BOMBERIL_SOLICITUDES_RETENCION_DIAS`). Confirmar con la entidad. |
| **PA-4** | ¿Pedir el certificado o un duplicado tiene costo? | Supuesto: la página no cobra; si hay costo, el personal lo informa por WhatsApp. |
| **PA-5** | ¿En cuánto tiempo responde la estación? | Supuesto: la confirmación no promete un plazo. Si la entidad fija uno, se agrega al texto. |
| **PA-6** | ¿Los establecimientos también piden por aquí su certificado de seguridad humana? | Supuesto: no; esta solicitud es solo para personas y cursos. |
| **PA-7** | Política de datos | Hay que sumar esta finalidad a la política. Se redacta el texto en `web/politica-de-datos.html` de esta rama; la revisión legal sigue pendiente (T6 y T17 de `docs/09`). |
