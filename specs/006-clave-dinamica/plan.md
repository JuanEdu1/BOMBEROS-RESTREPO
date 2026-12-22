# 006 · Clave dinámica — Plan

| | |
|---|---|
| **Spec** | [spec.md](spec.md) · **Tareas** [tasks.md](tasks.md) |
| **Rama** | `clave-dinamica` (de `portal-certificados` 420c6a0) |

## 1. Modelo

`bomberil.ClaveDescarga`:

| Campo | Tipo | Nota |
|---|---|---|
| `documento` | `CharField(20)`, índice | Normalizado con `normalizar_documento`. |
| `huella` | `CharField(64)` | `salted_hmac("bomberil.clave", f"{documento}:{clave}").hexdigest()`. Lleva la cédula para que dos personas con la misma clave no tengan la misma huella. |
| `creada_en` | `DateTimeField` | `default=timezone.now`. |
| `vence_en` | `DateTimeField` | `creada_en + BOMBERIL_CLAVE_HORAS`. |
| `intentos_fallidos` | `PositiveSmallIntegerField` | Se bloquea al llegar a `BOMBERIL_CLAVE_INTENTOS` (5). |
| `usos` | `PositiveIntegerField` | Consultas correctas. |
| `ultimo_uso` | `DateTimeField` nulo | |
| `anulada_en` | `DateTimeField` nulo | Al generar otra o con la acción «Anular». |
| `creada_por` | FK usuario, `SET_NULL` | |

Métodos:

- `ClaveDescarga.generar(documento, usuario) -> (clave, texto)`: anula las vigentes de la cédula, crea
  la nueva con `secrets.randbelow(10**6)` en 6 dígitos y purga las vencidas hace más de
  `BOMBERIL_RETENCION_DIAS`. Todo en una transacción.
- `ClaveDescarga.verificar(documento, texto) -> ClaveDescarga | None`: toma la última clave vigente de
  la cédula (no anulada, no vencida, no bloqueada) con `select_for_update`. Si la huella coincide
  (`hmac.compare_digest`), suma un uso. Si no, suma un intento fallido. Sin clave vigente, devuelve
  `None` sin más.
- `estado`: `vigente`, `vencida`, `anulada` o `bloqueada`, con los mismos valores CSS del panel
  (`vigente`, `vencido`, `sin_fecha`, `por_vencer`).

Cambios en modelos existentes (migración `0003`):

- `ConsultaBomberil.clave_valida = BooleanField(null=True)`: `None` en los registros anteriores.
- `DescargaBomberil.clave = ForeignKey(ClaveDescarga, SET_NULL, null=True)`.

Ajustes en `settings.py`: `BOMBERIL_CLAVE_HORAS` (72) y `BOMBERIL_CLAVE_INTENTOS` (5).

## 2. Consulta pública

- `ConsultaForm` suma `clave`: `CharField` con `inputmode="numeric"` y `autocomplete="one-time-code"`.
  Se normaliza a dígitos y debe tener 6.
- `consultar`: freno por IP, validación y campo trampa como hoy. Después, en el punto de extensión que
  dejó la spec 002, va `ClaveDescarga.verificar`:
  - sin clave correcta → `ConsultaBomberil.registrar(..., clave_valida=False)` y el formulario de nuevo
    con un error general (CA-2.1), conservando la cédula y vaciando la clave;
  - con clave correcta → búsqueda como hoy, `registrar(..., clave_valida=True)` y `guardar_consulta`
    con el `id` de la clave.
- `descargar`: `DescargaBomberil` guarda `clave_id` desde la sesión.
- Textos: `consulta.html` (campo, ayuda «¿No tiene clave?» con un WhatsApp ya escrito),
  `resultados.html` (sin resultados: revisar la cédula; ya no dice que el número puede estar mal
  escrito, porque con clave correcta la cédula está bien), `portal/login.html`, y en `web/` el bloque
  `#consulta-cedula` y la finalidad de la política de datos.

## 3. Panel

- `ClaveDescargaAdmin`:
  - formulario de alta `GenerarClaveForm` (`documento` y `whatsapp` opcional, que no se guarda). Exige al
    menos un certificado publicado para la cédula;
  - `save_model` llama a `generar`; la clave y el WhatsApp van a la sesión
    (`bomberil_claves[pk] = {clave, whatsapp, hasta}`), 30 minutos. La sesión vive en la base: no va
    en la cookie;
  - `response_add` redirige a la vista propia `<pk>/generada/`;
  - `generada`: clave grande, titular, vence, «Enviar por WhatsApp» (`wa.me/<número>?text=` o
    `wa.me/?text=`) y el mensaje en un `<textarea readonly>`. `never_cache`. Si ya no está en la sesión,
    avisa que hay que generar otra;
  - lista: cédula, titular, generada, vence, estado, usos, generada por. Sin cambio (solo lectura),
    acción «Anular las claves seleccionadas», búsqueda por cédula con `BusquedaPorDocumentoMixin`.
- `CertificadoBomberilAdmin.change_view`: botón «Generar clave de descarga» →
  `clavedescarga/add/?documento=…` (plantilla `admin/bomberil/certificadobomberil/change_form.html`).
- `SolicitudCertificadoAdmin.change_view`: si la solicitud está atendida y hay certificados
  publicados para la cédula, `enlace_clave` → `add/?documento=…&whatsapp=…` en lugar de «Escribir por
  WhatsApp». El aviso al cargar desde una solicitud nombra el botón nuevo.

## 4. Mensaje de WhatsApp

> Hola, {nombre}. Le escribimos del Cuerpo de Bomberos Voluntarios de Restrepo. Para descargar su
> certificado bomberil entre a {url de la consulta}, escriba su número de documento y esta clave:
> {clave}. La clave sirve hasta el {fecha y hora}. No la comparta con nadie.

`{nombre}` es el titular del certificado más reciente de la cédula.

## 5. Pruebas

- La ayuda `BaseBomberil.consultar` genera una clave para la cédula y la envía, así que las pruebas
  de la 002 y la 004 siguen igual.
- Clase nueva `ClaveDinamica`: formato y huella, consulta sin clave o con una mala, vencida, anulada y
  bloqueada (mismo mensaje), varias descargas, registro de la clave en la consulta y en la descarga,
  purga.
- Clase nueva `PanelClave`: generar desde la ficha y desde la solicitud, pantalla única con `wa.me`,
  rechazo sin certificados publicados, lista de solo lectura, anular.

## 6. Despliegue

1. `manage.py test` en verde y `makemigrations --check` limpio.
2. Con OK del usuario: fusionar `clave-dinamica` en `portal-certificados`. Eso despliega el portal
   actual: la migración `0003` solo suma una tabla y dos columnas nulas.
3. La sesión de la 003 lo trae a `unificacion-django` antes del corte y porta los textos de `web/` a
   sus plantillas.
