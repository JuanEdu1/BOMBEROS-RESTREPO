# 006 · Clave dinámica para descargar el certificado bomberil — Spec

| | |
|---|---|
| **Estado** | **Aprobada — Desplegada el 21 de diciembre de 2026** ([tasks.md](tasks.md), T610). Ese día el usuario pidió que la descarga pida «la cédula y una clave dinámica que generemos nosotros mismos», y eligió las respuestas recomendadas a PA-1 y PA-2. Revisará la spec después: si algo no le cuadra, se corrige aquí primero y luego el código. |
| **Fecha** | 21 de diciembre de 2026 |
| **Pieza** | Portal (`portal/`, app `bomberil`) |
| **Rama** | `clave-dinamica`, sacada de `portal-certificados` (420c6a0). Después pasa a `unificacion-django` (spec 003). |
| **Documentos** | [plan.md](plan.md) · [tasks.md](tasks.md) |
| **Depende de** | Spec 002 (consulta por cédula) y spec 004 (solicitud del certificado). Responde a PA-2 de la spec 002. |

---

## 1. Problema

Hoy `/consulta/` entrega el certificado de una persona a cualquiera que escriba su cédula (spec 002,
supuesto de PA-2, riesgo R22 de `docs/09`). El certificado lleva el nombre completo y el curso. Las
cédulas no son secretas: salen en listas, en facturas y en grupos de WhatsApp. La entidad no quiere
publicar la página con ese riesgo.

## 2. Objetivo

Que para ver y descargar el certificado haga falta **la cédula y una clave dinámica**:

- la **genera el personal en el panel**, sin servicios externos ni costos;
- se la **manda por WhatsApp** con un botón que abre el chat con el mensaje ya escrito;
- **dura 72 horas** y sirve para **varias descargas**; si se genera otra para la misma cédula, la
  anterior deja de servir.

## 3. Alcance

**Entra**

1. Un registro de claves en el panel: cédula, quién la generó, cuándo vence, cuántas veces se usó y su
   estado.
2. Generar la clave desde la ficha del certificado, desde una solicitud atendida (spec 004) o desde la
   lista de claves.
3. Una pantalla con la clave recién generada, el botón «Enviar por WhatsApp» y el mensaje para copiar.
4. La consulta pública pide cédula y clave, y explica cómo pedir la clave si no la tiene.
5. Freno contra adivinar la clave: la clave se bloquea tras 5 intentos fallidos (además del freno por
   conexión de la spec 002).
6. Evidencia: cada consulta anota si la clave fue correcta, y cada descarga anota con qué clave se hizo.

**No entra**

- Mandar la clave sola, por SMS, correo o la API de WhatsApp Business. El personal la manda desde su
  WhatsApp.
- Que la persona pida la clave desde la página. La pide por WhatsApp o con la solicitud de la spec 004.
- Cambiar el acceso de los establecimientos. Siguen entrando con NIT y contraseña.

## 4. Historias de usuario

- **HU-1** · Como persona que hizo un curso, quiero escribir mi cédula y la clave que me llegó por
  WhatsApp para descargar mi certificado.
- **HU-2** · Como persona sin clave, quiero saber cómo pedirla.
- **HU-3** · Como personal administrativo, quiero generar la clave de una cédula y mandarla por
  WhatsApp con un clic.
- **HU-4** · Como personal, al atender una solicitud (spec 004) quiero generar la clave y avisarle a la
  persona en el mismo paso.
- **HU-5** · Como entidad, quiero saber quién generó cada clave y con cuál se descargó cada
  certificado.

## 5. Criterios de aceptación

| CA | Criterio |
|---|---|
| CA-1.1 | La consulta pide número de documento y clave. Sin una clave correcta y vigente no se muestra ningún certificado. |
| CA-1.2 | Con cédula y clave correctas salen los certificados publicados de esa cédula, y se descargan como hoy (sesión de 15 minutos). |
| CA-1.3 | La misma clave sirve para consultar y descargar varias veces mientras está vigente. |
| CA-1.4 | La clave admite espacios o guiones al escribirla (`123 456`, `123-456`). |
| CA-2.1 | Clave equivocada, vencida, reemplazada, bloqueada, o cédula sin clave: **el mismo mensaje**, que no confirma si la cédula tiene certificados. |
| CA-2.2 | A los 5 intentos fallidos la clave se bloquea, y no sirve aunque después se escriba bien. |
| CA-2.3 | Generar una clave nueva anula la anterior de esa cédula. |
| CA-2.4 | La clave vence a las 72 horas de generada (`BOMBERIL_CLAVE_HORAS`). |
| CA-2.5 | La base guarda solo una huella (HMAC) de la clave, nunca la clave. |
| CA-3.1 | El personal genera la clave escribiendo la cédula y, si quiere, el WhatsApp. No se genera clave para una cédula sin certificados publicados. |
| CA-3.2 | La clave se ve una sola vez, en la pantalla que sale al generarla, durante 30 minutos y solo para quien la generó. Después hay que generar otra. |
| CA-3.3 | Esa pantalla tiene «Enviar por WhatsApp», que abre `wa.me` con el número (o sin él, para elegir el chat) y el mensaje: saludo, enlace a la consulta, clave, hasta cuándo sirve y que no la comparta. También muestra el mensaje para copiarlo. |
| CA-3.4 | La ficha del certificado tiene el botón «Generar clave de descarga», con la cédula ya escrita. |
| CA-4.1 | En una solicitud atendida, el botón de WhatsApp pasa a ser «Generar clave y avisar por WhatsApp», con la cédula y el WhatsApp de la solicitud ya escritos. |
| CA-5.1 | La lista de claves muestra cédula, titular, generada, vence, estado (vigente, vencida, anulada o bloqueada), usos y quién la generó. Se busca por cédula aunque se escriba con puntos. Las claves no se editan: se anulan. |
| CA-5.2 | Cada consulta anota si la clave fue correcta. Cada descarga del público anota la clave usada. |
| CA-5.3 | Las claves se borran solas 90 días después de vencer (`BOMBERIL_RETENCION_DIAS`). |
| CA-6.1 | La consulta, el login del portal y la web explican que hace falta la clave y cómo pedirla por WhatsApp. |

## 6. Requisitos no funcionales

- **RNF-1** · Nada externo: la clave sale de `secrets` y se compara con `hmac.compare_digest`.
- **RNF-2** · El número de WhatsApp que escribe el personal no se guarda: solo sirve para armar el
  enlace.
- **RNF-3** · Las pantallas de la consulta y de la clave generada no quedan en la caché del navegador.
- **RNF-4** · Todas las pruebas de la app siguen en verde, y la 006 suma las suyas.

## 7. Decisiones

| # | Pregunta | Decisión | Quién y cuándo |
|---|---|---|---|
| PA-1 | ¿Cómo le llega la clave a la persona? | El personal la genera en el panel y la manda por WhatsApp con un botón. | Usuario, 21-dic |
| PA-2 | ¿Cuánto dura? | 72 horas, con varias descargas; una nueva anula la anterior. | Usuario, 21-dic |
| PA-3 | ¿Formato? | 6 dígitos: se escribe fácil en el celular, como las claves de los bancos. Con el bloqueo a los 5 intentos, adivinarla tiene 5 en un millón de probabilidades. | Recomendado |
| PA-4 | ¿Clave por cédula o por certificado? | Por cédula: una clave abre todos los certificados publicados de esa persona. | Recomendado |
| PA-5 | ¿Se puede volver a ver una clave? | No. Se ve al generarla; si se pierde, se genera otra. Así la base no guarda claves que se puedan leer. | Recomendado |

## 8. Riesgos

| # | Riesgo | Mitigación |
|---|---|---|
| R-1 | Alguien bloquea la clave de otra persona escribiendo claves al azar con su cédula. | El personal genera otra en un clic. El freno por conexión limita el abuso. |
| R-2 | La clave viaja por WhatsApp (Meta). | Es el canal que eligió la entidad. La clave vence a las 72 horas y sola no sirve: hace falta también la cédula. |
| R-3 | Más trabajo para el personal: cada entrega pide un paso más. | El botón sale en la ficha del certificado y en la solicitud, con los datos ya escritos. |
