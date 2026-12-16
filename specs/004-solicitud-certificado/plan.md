# 004 · Solicitud del certificado bomberil — Plan

| | |
|---|---|
| **Spec** | [spec.md](spec.md) · **Tareas** [tasks.md](tasks.md) |
| **Rama** | `portal-certificados` (cada push que toque `portal/` se despliega en Railway) |
| **Supuestos** | Los de spec §7. Si la entidad responde otra cosa, se corrige este plan antes que el código. |

Punto de partida: la app `bomberil` ya tiene los cursos (`TipoCertificado`), los certificados con el
documento normalizado, la consulta con sesión anónima y PRG, el freno por IP de las consultas
(`ConsultaBomberil`), el campo trampa y la búsqueda por documento en el panel
(`BusquedaPorDocumentoMixin`). La solicitud reutiliza todo eso.

---

## 1. Decisiones

| | Decisión | Por qué | Spec |
|---|---|---|---|
| **DT-1** | La solicitud vive en la app `bomberil`, en un modelo nuevo `SolicitudCertificado` y su migración `0002`. | Comparte cursos, normalización del documento, tipos de documento, plantillas y panel. No toca las tablas existentes. | §3 |
| **DT-2** | POST → redirección a `/consulta/solicitar/enviada/` (PRG). La confirmación solo se muestra si la sesión trae la marca de envío. | La cédula nunca viaja en la dirección y recargar no reenvía. | CA-1.3 |
| **DT-3** | El documento se precarga desde la consulta vigente de la sesión (la de la spec 002), nunca desde la dirección. | Llegar desde «No encontramos» sin volver a escribir la cédula. | HU-2 |
| **DT-4** | El freno cuenta las solicitudes guardadas por IP en la ventana (`BOMBERIL_MAX_SOLICITUDES`, 5 por `BOMBERIL_SOLICITUDES_VENTANA_MINUTOS`, 60). | Mismo enfoque que `ConsultaBomberil`: en base de datos, compartido entre los procesos de gunicorn. | CA-7.1 |
| **DT-5** | Duplicado = otra solicitud **abierta** con el mismo documento y el mismo curso (o el mismo texto de «otro curso», sin distinguir mayúsculas). No se crea y la respuesta es idéntica. | Evita listas llenas de repeticiones sin revelar a un tercero si esa cédula ya pidió algo. | CA-7.3 |
| **DT-6** | El WhatsApp se guarda solo con dígitos y en formato internacional (`57` + 10 dígitos para Colombia). | Es lo que pide `wa.me`. | CA-3.2, HU-6 |
| **DT-7** | Cargar desde la solicitud = enlace al alta del certificado con `?solicitud=<id>`. El alta lee la solicitud y llena tipo y número de documento, nombre y curso; al guardar, la marca atendida y vuelve a ella. | Va el número interno de la solicitud, no la cédula, así que el documento no queda en los registros de acceso. El formulario de alta del panel ya envía a su misma dirección, con la consulta incluida. | HU-5, CE-3 |
| **DT-8** | El enlace de WhatsApp se arma en el servidor con `urlencode`, con la dirección absoluta de la consulta. | Mensaje correcto sin que el personal copie nada. | HU-6 |
| **DT-9** | Limpieza oportunista: al crear una solicitud se borran las cerradas más viejas que `BOMBERIL_SOLICITUDES_RETENCION_DIAS` (180). | Mismo patrón que el registro de consultas. | CA-8.2 |
| **DT-10** | Permisos estándar de Django sobre `SolicitudCertificado` (ver, cambiar, borrar). Nadie la crea desde el panel. | Las solicitudes las crea el público; el personal las atiende. | CA-8.3 |

## 2. Modelo `SolicitudCertificado`

| Campo | Tipo | Notas |
|---|---|---|
| `tipo_documento` | texto, opciones de `CertificadoBomberil.TipoDocumento` | CC por defecto |
| `documento` | texto (20), con índice | normalizado con `normalizar_documento` |
| `nombre_completo` | texto (160) | |
| `curso` | FK a `TipoCertificado`, opcional, `SET_NULL` | solo cursos activos en el formulario |
| `curso_otro` | texto (160), opcional | si el curso no está en la lista |
| `fecha_curso` | texto (60) | «mes y año aproximados»; texto libre porque la persona puede no recordar el día |
| `whatsapp` | texto (16) | solo dígitos, con código de país |
| `comentario` | texto largo (500), opcional | algo más que la persona quiera contar |
| `autorizacion_datos` | sí/no | obligatoria en el formulario |
| `estado` | `pendiente`, `en_proceso`, `atendida`, `no_encontrada` | |
| `certificado` | FK a `CertificadoBomberil`, opcional, `SET_NULL` | el que se cargó al atenderla |
| `nota_interna` | texto largo, opcional | solo la ve el personal |
| `ip` | IP, opcional | para el freno |
| `creada_en`, `actualizada_en` | fechas | |
| `atendida_por`, `atendida_en` | usuario y fecha, opcionales | se llenan al cerrarla |

Métodos: `excedido(ip)`, `abierta_igual(documento, curso, curso_otro)`, `purgar_cerradas()`,
`marcar_atendida(certificado, usuario)`, y las propiedades `curso_texto` y `abierta`.

## 3. Público

| Ruta | Vista | Qué hace |
|---|---|---|
| `GET /consulta/solicitar/` | `solicitar` | Formulario, con el documento precargado si hay una consulta vigente en la sesión. |
| `POST /consulta/solicitar/` | `solicitar` | Freno (429) → validación → trampa → duplicado → crear → marca en la sesión → 302 a `enviada`. |
| `GET /consulta/solicitar/enviada/` | `solicitud_enviada` | Confirmación si la sesión trae la marca, que se consume al mostrarla; si no, vuelve al formulario. |

Las dos vistas llevan `never_cache`. El formulario (`SolicitudForm`) tiene `sitio_web` como campo
trampa, igual que la consulta.

Plantillas nuevas: `bomberil/solicitud.html` y `bomberil/solicitud_enviada.html`. Cambian:
`bomberil/consulta.html` (tarjeta «¿No aparece su certificado?») y `bomberil/resultados.html` (botón
principal «Solicitar mi certificado» en el bloque sin resultados).

CSS (`portal.css`): `select` y `textarea` toman el estilo de `.campo input`, y se agrega una casilla
accesible (`.campo--casilla`) para la autorización.

## 4. Panel

`SolicitudCertificadoAdmin`:

- Lista: nombre, documento, curso, recibida, estado (con color). Orden: abiertas primero y luego las
  más recientes. Filtros por estado y curso; búsqueda por documento (con el mixin) y nombre.
- Ficha: los datos de la persona en solo lectura; editables el estado y la nota interna. Arriba, los
  botones «Cargar el certificado» (DT-7) y «Escribir por WhatsApp» (DT-8), y la lista de certificados
  ya cargados para esa cédula, con enlace a cada uno.
- Sin «Añadir». Acción en lote: «Marcar en proceso».
- Al pasar a atendida o no encontrada a mano, se guardan `atendida_por` y `atendida_en`.

`CertificadoBomberilAdmin`: con `?solicitud=<id>` llena los datos iniciales; tras guardar, marca la
solicitud atendida, avisa con un mensaje y redirige a la ficha de la solicitud.

## 5. Configuración

| Variable | Por defecto | Para qué |
|---|---|---|
| `BOMBERIL_MAX_SOLICITUDES` | 5 | Solicitudes por conexión dentro de la ventana |
| `BOMBERIL_SOLICITUDES_VENTANA_MINUTOS` | 60 | Ventana del freno |
| `BOMBERIL_SOLICITUDES_RETENCION_DIAS` | 180 | Días que se guardan las solicitudes cerradas (PA-3) |

## 6. Riesgos

| | Riesgo | Mitigación |
|---|---|---|
| R-1 | Solicitudes falsas o en masa. | Freno por IP, campo trampa, sin duplicados; el personal las marca «no encontrada». |
| R-2 | Alguien pide con la cédula de otra persona y su propio WhatsApp. | El mensaje de aviso no lleva el certificado, solo dice que se consulta con la cédula; quien ya conoce la cédula podía consultar igual (riesgo R22 de la 002). No hay exposición nueva. |
| R-3 | La política de datos publicada no menciona esta finalidad. | Texto nuevo en `web/politica-de-datos.html` de esta rama (PA-7). La versión publicada es la de `main`: sale con la fusión o con la spec 003. |
| R-4 | Choque con la spec 003, que moverá el portal a `/certificados/`. | `/consulta/*` no cambia en la 003; la solicitud cuelga de `/consulta/`. La 003 fusiona esta rama. |
| R-5 | Datos personales guardados de más. | Retención de 180 días para las cerradas (DT-9) y permisos (DT-10). |

## 7. Verificación

1. `manage.py test`: modelo, formulario, vistas, panel, integración con el alta, freno, trampa,
   duplicados y retención, cada prueba con el criterio que cubre.
2. Recorrido en Chrome sin interfaz a 390 y 1280 px: consulta sin resultados → solicitar → confirmación;
   en el panel: solicitud → cargar certificado → atendida → enlace de WhatsApp.
3. Tras desplegar (con OK del usuario): el mismo recorrido contra Railway.

## 8. Documentación al cerrar

`portal/README.md` (uso diario: atender solicitudes), `docs/04` (modelo, rutas, flujo, variables,
pruebas), `docs/09` (PA y riesgos), `docs/README.md` (estado) y `web/politica-de-datos.html` (PA-7).
