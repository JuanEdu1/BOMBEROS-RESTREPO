# 04 · Portal de certificados (`portal/`)

> Corte: 7 de diciembre de 2026. **Existe solo en la rama `portal-certificados`**; no está fusionado en
> `main`. Tiene dos partes: el portal de establecimientos (commit `463212d`, 3 de agosto de 2026) y la
> consulta del certificado bomberil por cédula (app `bomberil`, commit `af7c137`, 7 de diciembre de
> 2026, spec [`specs/002-certificado-bomberil/`](../specs/002-certificado-bomberil/)). Verificado
> leyendo `config/`, `cuentas/`, `certificados/`, `bomberil/`, `templates/`, `static/`, `Dockerfile`,
> `railway.json` y `requirements.txt`, y ejecutando las pruebas (118, todas en verde, el 2026-12-17). Desde el 16 de diciembre incluye la
> solicitud del certificado (spec [`specs/004-solicitud-certificado/`](../specs/004-solicitud-certificado/)),
> y desde el 17, la apariencia propia del panel (spec [`specs/005-apariencia-panel/`](../specs/005-apariencia-panel/)).
>
> El manual de uso diario para el personal administrativo está en [`../portal/README.md`](../portal/README.md).

## Qué resuelve

Cuando la estación expide un certificado de seguridad humana, el establecimiento tenía que volver a
recogerlo. Con el portal:

1. El **personal administrativo** crea la cuenta del establecimiento y le sube el certificado en la
   misma pantalla del panel (`/gestion/`).
2. El **establecimiento** entra con su NIT o cédula y una contraseña, y descarga su certificado las
   veces que quiera.
3. **Una cuenta por establecimiento, para siempre**: cada renovación es un certificado más en la misma
   cuenta y el anterior queda en el historial.

La app `bomberil` resuelve un segundo caso: la **persona que hizo un curso** con la estación consulta
su certificado bomberil en `/consulta/` escribiendo solo su número de documento, **sin cuenta ni
contraseña**, y lo descarga. El personal carga los cursos y esos certificados en el mismo panel.

Es un servicio independiente del sitio estático; el sitio solo lo enlaza desde
`web/certificado-y-ventas.html` (bloques `#descargar` y `#consulta-cedula`).

## Stack

| Pieza | Versión o detalle |
|---|---|
| Python | 3.13 (`python:3.13-slim` en el contenedor; `python` 3.13 en el equipo de desarrollo) |
| Django | `>=5.2,<5.3` (las migraciones se generaron con 5.2.16) |
| Servidor | gunicorn `>=23,<24`, 2 workers por defecto (`WEB_CONCURRENCY`), timeout 120 s |
| Estáticos | WhiteNoise `>=6.9,<7` con `CompressedManifestStaticFilesStorage` (solo con `DEBUG` apagado) |
| Base de datos | `dj-database-url`: Postgres si existe `DATABASE_URL` (psycopg 3); si no, SQLite en `DATA_DIR/portal.sqlite3` |
| Configuración | `python-dotenv` carga `portal/.env` si existe |
| Idioma y zona | `es-co`, `America/Bogota` |

## Modelo de datos

```mermaid
erDiagram
    USUARIO ||--o{ CERTIFICADO : "tiene"
    USUARIO ||--o{ CERTIFICADO : "subió (creado_por)"
    CERTIFICADO ||--o{ DESCARGA_CERTIFICADO : "registra"
    USUARIO ||--o{ DESCARGA_CERTIFICADO : "descargó"
    INTENTO_FALLIDO }o..o| USUARIO : "por documento o IP (sin FK)"
    TIPO_CERTIFICADO ||--o{ CERTIFICADO_BOMBERIL : "curso"
    USUARIO ||--o{ CERTIFICADO_BOMBERIL : "subió (creado_por)"
    CERTIFICADO_BOMBERIL ||--o{ DESCARGA_BOMBERIL : "registra"
    CONSULTA_BOMBERIL }o..o{ CERTIFICADO_BOMBERIL : "por documento (sin FK)"
```

`CERTIFICADO_BOMBERIL` no tiene relación con `USUARIO` por el titular: la persona no tiene cuenta, se
la identifica solo por el documento.

### `cuentas.Usuario` (modelo de usuario propio, `AUTH_USER_MODEL`)

Un usuario es un establecimiento (o una persona del personal administrativo).

| Campo | Tipo | Notas |
|---|---|---|
| `documento` | texto, máx. 20, único, mín. 4 | **Es el usuario de acceso** (`USERNAME_FIELD`). Se normaliza al guardar: solo letras y dígitos, en mayúscula (`822.006.554-8` → `8220065548`). |
| `tipo_documento` | NIT · CC · CE · PAS | Por defecto NIT. |
| `establecimiento` | texto, máx. 160 | Razón social o nombre comercial. |
| `responsable` | texto, máx. 160 | Quién recibe el certificado. Al crear la cuenta se exige `establecimiento` o `responsable`. |
| `direccion`, `telefono`, `email` | texto / correo | Opcionales. |
| `notas` | texto largo | Solo visible para el personal. |
| `es_administrativo` | booleano | Marca informativa para filtrar el listado; **no da permisos por sí sola**. |
| `debe_cambiar_password` | booleano, por defecto sí | Se marca al crear o restablecer; muestra un aviso en el panel del establecimiento. No obliga a cambiarla. |
| `is_active` | booleano | Desmarcar bloquea el acceso sin borrar el historial. |
| `is_staff`, `is_superuser`, grupos, permisos | — | Permisos estándar de Django (vía `PermissionsMixin`). |
| `date_joined`, `last_login` | fecha y hora | — |

Propiedad útil: `certificado_vigente` (el más reciente que no ha vencido).

### `cuentas.IntentoFallido`

Registro de intentos de acceso fallidos al **login del portal y al del panel** (`documento`, `ip`,
`momento`; los dos comparten el contador). Se bloquea cuando, en los últimos `LOGIN_VENTANA_MINUTOS` (15), hay `LOGIN_MAX_INTENTOS` (8) o más intentos
para **ese documento o esa IP**. Un acceso correcto borra el contador; cada registro nuevo borra los
intentos más viejos que la ventana.

### `certificados.Certificado`

| Campo | Tipo | Notas |
|---|---|---|
| `usuario` | FK a Usuario, borrado en cascada | El establecimiento dueño. |
| `numero` | texto, máx. 60 | Número o radicado, opcional. |
| `archivo` | archivo en `AlmacenamientoPrivado` | Extensiones `.pdf`, `.jpg`, `.jpeg`, `.png`; máximo `CERTIFICADO_MAX_MB` (15 MB). Ruta en disco `documento/uuid.ext`: el nombre original no se conserva en la ruta. |
| `nombre_archivo`, `tamano` | no editables | Nombre original y tamaño, anotados al subir. |
| `fecha_expedicion` | fecha, por defecto hoy | — |
| `fecha_vencimiento` | fecha, opcional | Si se deja vacía, se calcula **expedición + 365 días**. |
| `observaciones` | texto largo | **Visible para el establecimiento** en su panel. |
| `creado_en`, `actualizado_en`, `creado_por` | — | `creado_por` se llena con quien lo sube desde el panel. |

Estados calculados (`estado`): **Vigente**; **Por vencer** (faltan 30 días o menos,
`DIAS_AVISO_VENCIMIENTO`); **Vencido**; **Sin fecha de vencimiento**. Orden: expedición más reciente
primero.

Reemplazar el archivo de un certificado borra el archivo anterior del disco; borrar un certificado
borra su archivo.

### `certificados.DescargaCertificado`

Bitácora de descargas como evidencia de entrega: certificado, usuario, `momento`, `ip` y `navegador`
(user agent, máx. 250). **Solo se registra cuando descarga el dueño**; las descargas del personal desde
el panel no se registran. En el panel no se pueden crear ni editar registros (el borrado sigue
disponible para quien tenga ese permiso de Django).

### `bomberil.TipoCertificado` (en el panel: «Cursos»)

| Campo | Tipo | Notas |
|---|---|---|
| `nombre` | texto, máx. 120, único | Nombre del curso. |
| `vigencia_meses` | entero de 1 en adelante, opcional | Vacío = los certificados de ese curso no vencen. |
| `activo` | booleano, por defecto sí | Un curso inactivo deja de aparecer al cargar certificados nuevos; el certificado que ya lo tiene lo conserva. |

Un curso con certificados no se puede borrar (`PROTECT`): se desactiva.

### `bomberil.CertificadoBomberil`

| Campo | Tipo | Notas |
|---|---|---|
| `documento` | texto, 5 a 20 caracteres, indexado | Documento del titular, normalizado igual que en `cuentas` (`1.122.334.455` → `1122334455`). **No es único**: una persona puede tener varios certificados. |
| `tipo_documento` | CC · CE · TI · PAS · PPT | Por defecto CC. |
| `nombre_titular` | texto, máx. 160 | Se muestra en los resultados y en el nombre del archivo descargado. |
| `tipo` | FK a `TipoCertificado` | El curso. |
| `numero` | texto, máx. 60 | Opcional. |
| `archivo` | archivo en `AlmacenamientoPrivado` | Mismas extensiones y tamaño máximo que `Certificado`, y además **se revisa el contenido**: un `.pdf` debe tener `%PDF-` en los primeros 1024 bytes, y un PNG o JPG, su firma. Una página web renombrada a `.pdf` se rechaza. Ruta en disco `bomberiles/<documento>/<uuid>.<ext>`. |
| `nombre_archivo`, `tamano` | no editables | Igual que en `Certificado`. |
| `fecha_expedicion` | fecha, por defecto hoy | — |
| `fecha_vencimiento` | fecha, opcional | Si se deja vacía y el curso tiene vigencia, se calcula expedición + `vigencia_meses`, ajustada al fin de mes (31 de enero + 1 mes = 28 o 29 de febrero). Sin vigencia, no vence. Si se cambia la expedición hay que borrarla para que se recalcule. |
| `observaciones` | texto largo | **Las ve el titular** al consultar. |
| `publicado` | booleano, por defecto sí | Solo los publicados aparecen en la consulta. Ocultar no borra. |
| `autorizacion_titular` | booleano | El formulario del panel lo exige para grabar (Ley 1581 de 2012; supuesto de la pregunta PA-3 de la spec). |
| `creado_en`, `actualizado_en`, `creado_por` | — | `creado_por` se llena con quien lo sube. |

- **Sin duplicados:** un solo certificado por documento, curso y fecha de expedición (restricción
  `bomberil_unico_por_curso_y_fecha`). El mensaje pide abrir el existente y reemplazarle el archivo.
- **Estados** (`estado`): Vigente, Por vencer (30 días o menos), Vencido y **No vence**.
- **Nombre de la descarga:** `certificado-bomberil-<titular>-<año de expedición>.<ext>`.
- Reemplazar el archivo borra el anterior del disco; borrar el certificado borra su archivo.

### `bomberil.ConsultaBomberil`

Una fila por consulta: documento consultado, `ip`, `momento`, cuántos resultados hubo y si llegó con el
campo trampa lleno (`trampa`). Sirve para el freno por IP y como evidencia. Cada registro nuevo borra
los de más de `BOMBERIL_RETENCION_DIAS` (90).

### `bomberil.DescargaBomberil`

Certificado, `momento`, `ip` y `navegador`. **Solo registra las descargas del público**; las del
personal desde el panel no cuentan.

En el panel, las consultas y las descargas no se pueden crear ni editar, igual que las descargas de
establecimientos; el borrado queda para quien tenga ese permiso de Django.

### `bomberil.SolicitudCertificado` (spec 004)

Pedido de una persona que no encontró su certificado. Lo crea el público; el panel no permite crearlo.

| Campo | Notas |
|---|---|
| `tipo_documento`, `documento` | Documento normalizado al guardar. |
| `nombre_completo`, `fecha_curso` | La fecha es texto libre («mes y año aproximados»). |
| `curso` / `curso_otro` | FK a un curso activo (`SET_NULL`) o el texto que escribió la persona; uno de los dos es obligatorio en el formulario. |
| `whatsapp` | Solo dígitos con código de país (`57` + 10 dígitos en Colombia), listo para `wa.me`. |
| `comentario`, `autorizacion_datos` | La autorización es obligatoria en el formulario. |
| `estado` | Pendiente, En proceso, Atendida, No encontrada. |
| `certificado` | FK al certificado cargado al atenderla (`SET_NULL`). |
| `nota_interna` | Solo para el personal. |
| `ip`, `creada_en`, `actualizada_en`, `atendida_por`, `atendida_en` | Registro. |

- **Freno:** `BOMBERIL_MAX_SOLICITUDES` (5) por IP en `BOMBERIL_SOLICITUDES_VENTANA_MINUTOS` (60).
- **Sin duplicados:** si hay una abierta con el mismo documento y curso (o el mismo «otro curso», sin
  distinguir mayúsculas), no se crea otra y la respuesta es la misma.
- **Retención:** cada solicitud nueva borra las cerradas sin cambios hace más de
  `BOMBERIL_SOLICITUDES_RETENCION_DIAS` (180). Las abiertas no se borran.
- **Atender desde el panel:** «Cargar el certificado» abre el alta con `?solicitud=<id>` (el número
  interno, no la cédula) y los datos llenos; al grabar, la solicitud queda Atendida y enlazada.
  «Escribir por WhatsApp» arma un enlace `wa.me` con el mensaje según el estado.

## Roles y permisos

| Rol | Cómo se obtiene | Qué puede hacer |
|---|---|---|
| **Superusuario administrativo** | `python manage.py crear_admin` (lee `ADMIN_DOCUMENTO` y `ADMIN_PASSWORD`) o `createsuperuser`. Queda con `is_staff`, `is_superuser` y `es_administrativo`. | Todo el panel, incluida la sección «Permisos» de cada cuenta (solo visible para superusuarios). |
| **Personal administrativo (no superusuario)** | Un superusuario marca `is_staff` y le asigna grupos o permisos de Django. | Lo que permitan sus permisos de Django en el panel. No ve ni puede cambiar la sección «Permisos». Puede descargar cualquier certificado de establecimiento (esa vista deja pasar a cualquier `is_staff`). Para abrir un certificado bomberil necesita el permiso «Can view certificado bomberil» (`bomberil.view_certificadobomberil`): ser staff no basta. Para cargar cursos y certificados bomberiles, los permisos de añadir y cambiar de esos modelos. |
| **Establecimiento** | Lo crea el personal desde «Cuentas → Añadir cuenta». No es staff. | Entrar al portal, ver y descargar **solo sus** certificados, cambiar su contraseña. |
| **Persona que hizo un curso** | No tiene cuenta. | Consultar con su documento en `/consulta/` y descargar los certificados bomberiles publicados de ese documento, durante 15 minutos por consulta. |

Nadie puede bloquearse a sí mismo con la acción «Bloquear el acceso» (se excluye al usuario actual).

## Flujos

### Personal administrativo

**Crear un establecimiento con su certificado**

1. `/gestion/` → Cuentas → Añadir cuenta.
2. Tipo y número de documento (los puntos y guiones se quitan solos), datos del establecimiento. Dejar
   la contraseña vacía para que se genere una.
3. En «Certificados del establecimiento» (inline en la misma pantalla) adjuntar el archivo y la fecha de
   expedición; el vencimiento se calcula si se deja vacío.
4. Grabar. Aparece **una sola vez** un aviso con la página del portal, el usuario (documento) y la
   contraseña generada, en formato dictable `XXXX-XXXX-XXXX` (alfabeto sin `I`, `O`, `0` ni `1`).
5. Entregar esos datos al establecimiento.

Si el documento ya existe, el formulario lo impide y pide buscar la cuenta y subirle el certificado
nuevo.

**Renovar** — abrir la cuenta y usar la fila vacía del inline para subir el certificado nuevo. Las
credenciales siguen sirviendo.

**Restablecer la contraseña** — acción del listado «Restablecer contraseña (genera una nueva)»: genera
otra, marca `debe_cambiar_password` y la muestra una vez. Para escribir una contraseña concreta está el
formulario estándar `../password/` de la cuenta.

**Bloquear o reactivar** — acciones «Bloquear el acceso (conserva el historial)» y «Activar el acceso».

**Consultar** — el listado de cuentas muestra el estado del certificado más reciente, el total de
certificados y el último ingreso. Hay listados de Certificados (con número de descargas y enlace para
abrir), Descargas e Intentos fallidos (en estos dos no se puede crear ni editar).

### Establecimiento

1. Entra a la raíz del portal: formulario «NIT o cédula» + contraseña. Puede escribir el documento con
   o sin puntos, espacios y guiones.
2. Si la cuenta se grabó con dígito de verificación y escribe el NIT sin él (o al revés), igual entra,
   siempre que haya **una sola** cuenta candidata.
3. En `/mis-certificados/` ve:
   - el certificado vigente destacado (número, expedición, vencimiento, días restantes si faltan 30 o
     menos, formato y tamaño, observaciones) con el botón «Descargar el certificado»;
   - si todos están vencidos: aviso y botón para pedir la renovación por WhatsApp;
   - si no hay ninguno: aviso con WhatsApp y correo de la estación;
   - el historial de certificados anteriores, cada uno descargable.
4. Mientras use la contraseña entregada, ve un aviso invitando a cambiarla en `/cambiar-contrasena/`.
5. «Salir» cierra la sesión (formulario POST).

Mensajes de error del login: credenciales que no coinciden; cuenta inactiva; demasiados intentos («espere
unos minutos»).

### Personal administrativo: certificados bomberiles

1. **Una sola vez:** `/gestion/` → Certificados bomberiles → Cursos → Añadir curso, con su vigencia en
   meses (vacía si no vence).
2. **Por certificado:** Certificados bomberiles → Añadir. Documento (con o sin puntos), nombre del
   titular, curso, fecha de expedición, archivo y la marca «El titular autorizó la consulta en línea»,
   sin la cual no se graba.
3. **Un curso completo:** «Grabar y añadir otro» abre el formulario siguiente con el mismo curso y la
   misma fecha (`response_add` los pasa en la dirección), así que solo se cambian titular, documento y
   archivo.
4. **Buscar, ocultar y corregir:** el buscador acepta la cédula con puntos (se normaliza el término), el
   nombre o el número. Las acciones «Ocultar de la consulta» y «Publicar en la consulta» trabajan en
   lote; en la columna *Estado* un certificado oculto se ve como «Oculto». Reemplazar el archivo borra
   el anterior. «Abrir» muestra el archivo sin que cuente como descarga.

El listado tiene seis columnas (titular, documento, curso, fecha, estado y archivo) para que quepa sin
scroll horizontal a 1280 px; el detalle está en `specs/002-certificado-bomberil/plan.md` §9.

### Persona que hizo un curso

1. Entra a `/consulta/` desde el sitio (`#consulta-cedula`) o desde la tarjeta «¿Hizo un curso con
   nosotros?» del login del portal.
2. Escribe su documento, con o sin puntos. El formulario va por **POST** y redirige a
   `/consulta/resultados/`: la cédula nunca aparece en una dirección.
3. Ve sus certificados publicados, el más reciente primero: curso, expedición, vencimiento y estado,
   número, observaciones, formato y tamaño, y el botón de descarga de cada uno.
4. Si no hay ninguno, el mensaje es **el mismo** exista o no el documento, o esté oculto el certificado,
   con los canales de contacto de la estación.
5. Los resultados duran **15 minutos** en la sesión anónima del navegador. Después, o con «Nueva
   consulta», hay que volver a consultar.
6. Si su certificado no aparece, pulsa **«Solicitar mi certificado»** (spec 004): llega a
   `/consulta/solicitar/` con el documento ya escrito, completa sus datos y recibe una confirmación. El
   personal la atiende en el panel y le escribe por WhatsApp.

## URLs

| Ruta | Nombre | Acceso | Qué hace |
|---|---|---|---|
| `/` | `portal:login` | Público | Login del establecimiento (con bloqueo por intentos). Si ya hay sesión, redirige al panel. |
| `/mis-certificados/` | `portal:panel` | Con sesión | Certificado vigente e historial. |
| `/certificado/<id>/descargar/` | `portal:descargar` | Con sesión | Descarga el archivo si es del usuario o si el usuario es staff; si no, **404** (no 403, para no confirmar que existe). |
| `/cambiar-contrasena/` | `portal:password` | Con sesión | Cambio de contraseña; al guardar apaga `debe_cambiar_password`. |
| `/salir/` | `portal:logout` | Con sesión (POST) | Cierra la sesión y vuelve al login. |
| `/consulta/` | `bomberil:consultar` | Público | Formulario de la consulta por documento (GET) y búsqueda (POST, redirige a resultados). Con el freno superado responde **429** con el aviso y los canales de contacto. |
| `/consulta/resultados/` | `bomberil:resultados` | Público, con consulta en la sesión | Resultados de la última consulta. Sin consulta, o vencida, vuelve al formulario. |
| `/consulta/certificado/<id>/descargar/` | `bomberil:descargar` | Consulta en la sesión o permiso de ver | Descarga si el id está en la consulta de la sesión y sigue publicado, o si quien pide tiene `bomberil.view_certificadobomberil`; si no, **404**. |
| `/consulta/nueva/` | `bomberil:nueva` | Público (POST) | Borra la consulta de la sesión y vuelve al formulario. |
| `/consulta/solicitar/` | `bomberil:solicitar` | Público | Formulario de solicitud (GET, con el documento de la consulta vigente) y envío (POST, redirige a la confirmación). Con el freno superado responde **429**. |
| `/consulta/solicitar/enviada/` | `bomberil:solicitud_enviada` | Público, tras enviar | Confirmación, una sola vez por envío; si no hay envío en la sesión, vuelve al formulario. |
| `/robots.txt` | `portal:robots` | Público | `Disallow: /` permanente. |
| `/salud/` | `salud` | Público | Healthcheck de Railway: `{"estado": "ok"}`, sin tocar la base de datos. |
| `/gestion/` | admin | Staff | Panel de Django. La ruta se cambia con `ADMIN_URL`. |

## Seguridad

- **Archivos privados.** Los certificados viven en `CERTIFICADOS_ROOT` (`DATA_DIR/certificados`), fuera
  de los estáticos, con nombre aleatorio. `AlmacenamientoPrivado.url()` lanza una excepción: nunca usar
  `{{ certificado.archivo.url }}` en una plantilla. La única salida es la vista de descarga, que responde
  con `Content-Disposition: attachment`, `X-Content-Type-Options: nosniff` y
  `Cache-Control: private, no-store`.
- **Aislamiento.** Un establecimiento que pide el certificado de otro recibe 404 (probado).
- **Contraseñas.** Validadores de Django (mínimo 8 caracteres, no comunes, no solo numéricas, no
  parecidas a los datos del usuario). La contraseña generada solo se muestra una vez.
- **Login.** Un documento inexistente calcula igualmente un hash, para no delatarse por tiempo de
  respuesta. El bloqueo por intentos aplica al login del portal y, desde el 7 de
  diciembre de 2026, también al del panel (`/gestion/login/`): `cuentas.forms.PanelLoginForm`,
  conectado con `admin.site.login_form` en `cuentas/admin.py`. Los dos logins suman al mismo
  contador, y entrar al panel con la clave correcta de una cuenta sin permiso de panel cuenta como
  intento fallido. Si alguien del personal queda bloqueado, espera 15 minutos o un superusuario borra
  sus registros en *Intentos fallidos*.
- **IP real.** `obtener_ip` toma la **última** entrada de `X-Forwarded-For` (la que añade el proxy de
  Railway), para que un cliente no pueda falsearla anteponiendo la suya.
- **Sesión.** Cookie `HttpOnly`, `SameSite=Lax`, 8 horas, expira al cerrar el navegador.
- **Consulta por cédula** (app `bomberil`):
  - La autorización para descargar es la **sesión anónima**: guarda los ids encontrados y un
    vencimiento de `BOMBERIL_RESULTADOS_MINUTOS` (15). No hay enlaces que se puedan compartir.
  - **POST + redirección**: el documento no queda en direcciones, historial ni registros del servidor.
  - **Freno por IP** en base de datos: `BOMBERIL_MAX_CONSULTAS` (20) cada `BOMBERIL_VENTANA_MINUTOS`
    (15), contadas en `ConsultaBomberil`. Sin IP no se frena.
  - **Campo trampa** (`sitio_web`, fuera de la pantalla y sin foco con Tab): si llega lleno se responde
    como una consulta sin resultados y se registra con `trampa`. Se eligió en vez de un CAPTCHA para no
    cargar servicios ni cookies de terceros.
  - **Mismo mensaje** para documento inexistente y para certificado oculto: la consulta no confirma
    si una cédula está registrada.
  - Las páginas de consulta y resultados llevan `Cache-Control` sin caché (`never_cache`), para que el
    botón «Atrás» no muestre los datos de otra persona en un equipo compartido.
  - Los resultados no muestran datos internos: ni quién subió el certificado ni el nombre original del
    archivo (probado).
  - `clearsessions` corre en cada arranque del contenedor para que las sesiones anónimas vencidas no se
    acumulen.
- **Producción (`DEBUG` apagado).** Redirección a HTTPS (excepto `/salud/`), cookies `Secure`, HSTS de
  un año con subdominios y preload, `SECURE_PROXY_SSL_HEADER` para el proxy de Railway.
- **Siempre.** `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`,
  `Cross-Origin-Opener-Policy: same-origin`.
- **No indexable.** `robots.txt` con `Disallow: /` y `<meta name="robots" content="noindex, nofollow">`
  en todas las plantillas del portal.
- **Arranque seguro.** Sin `SECRET_KEY` o sin `ALLOWED_HOSTS` y con `DEBUG` apagado, la aplicación no
  arranca. Con `DEBUG=1` usa una clave fija de desarrollo definida en `config/settings.py` (línea 36),
  que nunca debe usarse fuera de una máquina local.
- **Sin CSP** todavía.

## Plantillas y estilos

- `templates/base.html`: barra de emergencias 119/123, cabecera con marca y, con sesión, botones
  «Panel administrativo» (solo staff), «Cambiar contraseña» y «Salir»; avisos con `aria-live`; pie con
  los datos de la entidad y «Volver al sitio web» (`SITIO_WEB`).
- `templates/portal/`: `login.html` (con la tarjeta «¿Hizo un curso con nosotros?» que lleva a la
  consulta), `panel.html`, `password.html` y el parcial `_campo.html` (etiqueta, ayuda y errores con
  icono y texto).
- `templates/bomberil/`: `consulta.html` (formulario, aviso de datos personales con enlace a la
  política de datos del sitio y tarjeta para establecimientos) y `resultados.html`. Reutilizan
  `_campo.html` y los componentes de `portal.css`.
- Panel (`/gestion/`, spec 005): tema propio sobre el admin de Django, sin paquetes de temas.
  - `templates/admin/base_site.html`: cabecera con logo, nombre del usuario, «Consulta pública»,
    «Cambiar contraseña», «Salir» y selector de tema; franja diagonal roja y dorada; barra de secciones
    (`admin/panel/_navegacion.html`) en lugar de la columna de Django (`enable_nav_sidebar = False`);
    pie con los datos de la entidad; letras Archivo + Inter.
  - `templates/admin/login.html`: entrada en dos paneles (marca y formulario) con los mismos campos y el
    mismo `PanelLoginForm` con freno; botón «Mostrar» la clave (solo con JS).
  - `templates/admin/index.html`: portada con saludo, aviso de solicitudes (spec 004), cifras y accesos
    según permisos (`cuentas/templatetags/panel.py`), secciones y actividad reciente.
  - `templates/admin/change_list.html`: el listado se titula con el nombre de la sección.
  - `static/panel/css/panel.css`: tokens `--br-*` para claro y oscuro, mapeados a las variables de
    Django con la misma especificidad; carga después de `responsive.css` (bloque `responsive`), así que
    los cambios para celular viven en sus propias `@media`. Estados de certificado con punto + texto; el
    aviso de credenciales siempre en claro para leerlo de un vistazo. Contraste AA calculado en los dos
    temas; los bordes de los campos, 3:1.
  - `static/panel/js/panel.js`: un menú abierto a la vez, Escape y clic fuera lo cierran.
  - La app `certificados` se llama en el panel «Certificados de establecimientos» (antes «Certificados»).
- `static/portal/css/portal.css` (423 líneas): tokens tomados del sitio público (`--color-primary`,
  `--color-navy`, etc.) y componentes en español (`boton`, `tarjeta`, `aviso`, `etiqueta`, `historial`).
  La consulta solo añadió dos reglas: `.nota-datos` (aviso de datos personales) y `.campo-trampa`.
- Datos de la entidad: el diccionario `ENTIDAD` de `config/settings.py`, inyectado en todas las
  plantillas como `{{ entidad.* }}` por `config/context.py`.
- Filtro `fecha_larga` (`certificados/templatetags/formato.py`): «3 de agosto de 2026», con el mes en
  minúscula.

## Configuración

Variables de entorno (solo nombres; ver `portal/.env.example`):

| Variable | Obligatoria | Uso |
|---|---|---|
| `SECRET_KEY` | Sí en producción | Clave de Django. |
| `ALLOWED_HOSTS` | Sí en producción | Dominios separados por comas, sin `https://`. En Railway debe incluir `healthcheck.railway.app`, el host con el que llega el healthcheck ([10](10-gotchas-tecnicos.md), punto 29). |
| `CSRF_TRUSTED_ORIGINS` | Recomendada | Orígenes con esquema; si se escribe sin esquema se antepone `https://`. |
| `RAILWAY_PUBLIC_DOMAIN` | No (la pone Railway) | Se añade sola a `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`. |
| `DATABASE_URL` | No | Postgres; vacía = SQLite en `DATA_DIR`. |
| `DATA_DIR` | Sí en Railway | Punto de montaje del volumen (`/data`). En local, `portal/.data`. |
| `ADMIN_DOCUMENTO`, `ADMIN_PASSWORD`, `ADMIN_NOMBRE` | Solo el primer arranque | Usadas por `crear_admin` en **cada** arranque. Ver advertencia abajo. |
| `DEBUG` | No | `1` en desarrollo. |
| `ADMIN_URL` | No | Ruta del panel (por defecto `gestion/`). |
| `SITIO_WEB` | No | Enlace «Volver al sitio web». |
| `CERTIFICADO_MAX_MB` | No | Tamaño máximo del certificado (15). |
| `LOGIN_MAX_INTENTOS`, `LOGIN_VENTANA_MINUTOS` | No | Bloqueo por fuerza bruta (8 en 15 minutos). |
| `BOMBERIL_MAX_CONSULTAS`, `BOMBERIL_VENTANA_MINUTOS` | No | Freno de la consulta por cédula (20 consultas cada 15 minutos por IP). |
| `BOMBERIL_RESULTADOS_MINUTOS` | No | Cuánto duran los resultados en la sesión (15). |
| `BOMBERIL_RETENCION_DIAS` | No | Días que se guarda el registro de consultas (90). |
| `BOMBERIL_MAX_SOLICITUDES`, `BOMBERIL_SOLICITUDES_VENTANA_MINUTOS` | No | Freno de la solicitud: 5 por hora por IP. |
| `BOMBERIL_SOLICITUDES_RETENCION_DIAS` | No | Días que se guardan las solicitudes cerradas (180). |
| `SECURE_SSL_REDIRECT` | No | Permite desactivar la redirección a HTTPS. No aparece en `.env.example`. |
| `WEB_CONCURRENCY` | No | Workers de gunicorn (2). No aparece en `.env.example`. |
| `PORT` | No (la pone Railway) | Puerto de gunicorn (8080 por defecto). |

> **Advertencia.** El contenedor ejecuta `crear_admin` en cada arranque. Si `ADMIN_PASSWORD` sigue
> definida, cada despliegue o reinicio **vuelve a poner esa contraseña** y vuelve a dar permisos de
> superusuario a `ADMIN_DOCUMENTO`, deshaciendo cualquier cambio de contraseña hecho en el panel.
> Hay que borrarla de las variables tras el primer despliegue. Sin las dos variables, el comando no hace
> nada. Exige 10 caracteres o más.

## Correr en local

Requisitos: Python 3.13 con el comando `python` (no `py`).

**Git Bash**

```bash
cd portal
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
DEBUG=1 .venv/Scripts/python.exe manage.py migrate
DEBUG=1 .venv/Scripts/python.exe manage.py createsuperuser     # pide documento y contraseña
DEBUG=1 .venv/Scripts/python.exe manage.py runserver
```

**PowerShell**

```powershell
cd portal
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DEBUG = "1"; .venv\Scripts\python.exe manage.py migrate
$env:DEBUG = "1"; .venv\Scripts\python.exe manage.py createsuperuser
$env:DEBUG = "1"; .venv\Scripts\python.exe manage.py runserver
```

En lugar de `createsuperuser` se puede usar
`manage.py crear_admin --documento <documento> --password <clave de 10+ caracteres>`.

Con `DEBUG=1` no hace falta `SECRET_KEY` ni `ALLOWED_HOSTS`, la base es SQLite en `portal/.data/`
(se crea sola y está en `.gitignore`) y los estáticos los sirve `runserver`.

- Portal: <http://127.0.0.1:8000/>
- Panel: <http://127.0.0.1:8000/gestion/>

## Pruebas

```bash
DEBUG=1 .venv/Scripts/python.exe manage.py test
```

**118 pruebas** (23 en `cuentas/tests.py`, 17 en `certificados/tests.py` y 78 en `bomberil/tests.py`).
Resultado al 2026-12-17: `Ran 118 tests … OK`. Siete de las de `cuentas` cubren el freno del panel, seis
la apariencia del panel (spec 005) y 31 de las de `bomberil`, la solicitud (spec 004).

> Hay que correrlas con el Python del `.venv` (Django 5.2). Con un Django 5.0 instalado aparte fallan
> dos pruebas del duplicado bomberil: esa versión ignora el mensaje propio de la restricción única y
> muestra el genérico.

Las del portal de establecimientos cubren:

- Normalización del documento y su aplicación al guardar.
- Acceso con el documento escrito de distintas formas, contraseña equivocada, dígito de verificación
  ambiguo, bloqueo tras varios intentos y limpieza del contador tras un acceso correcto.
- Aviso de cambio de contraseña y su desaparición al cambiarla; formato de las claves generadas.
- Alta de cuenta y certificado en una sola pantalla, credenciales mostradas una vez y válidas para
  entrar, documento duplicado rechazado, pantalla de edición que abre, renovación en la misma cuenta,
  archivos no admitidos rechazados.
- Descarga por el dueño con registro, aislamiento entre establecimientos, redirección al login sin
  sesión, panel que solo muestra lo propio, archivo sin URL pública.
- Vigente destacado e historial, estados de vigencia, reemplazo y borrado de archivos, bloqueo de la
  cuenta sin perder el historial.

Las de `bomberil` están en cinco grupos (`Modelo`, `Panel`, `Consulta`, `Descarga`, `Privacidad`) y
cada una indica en un comentario el criterio de aceptación de la spec 002 que cubre (`# CA-1.2`, etc.):

- Normalización, vencimiento por la vigencia del curso (con fin de mes), estados, archivo sin URL
  pública, reemplazo y borrado del archivo, contenido disfrazado rechazado, duplicado impedido.
- Alta desde el panel, autorización obligatoria, «Grabar y añadir otro», búsqueda con puntos, filtros,
  ocultar y publicar en lote, cursos inactivos, registros que no se editan.
- Consulta sin el documento en la dirección, solo publicados, mismo mensaje sin resultados, campo
  trampa, freno por IP, caducidad de los resultados, «Nueva consulta», sin caché.
- Descarga solo tras consultar, id cambiado en la dirección, certificado ocultado después de
  consultar, personal con y sin permiso, archivo ausente.
- Registro de cada consulta, purga a los 90 días y resultados sin datos internos.

Para no crear `portal/.data/` al correr las pruebas se puede apuntar `DATA_DIR` a una carpeta temporal.

## Despliegue en Railway

Se añade como **segundo servicio** del mismo proyecto de Railway. Resumen (detalle en
`portal/README.md` y en [05](05-despliegue-y-operacion.md)):

1. New Service → GitHub Repo → este repositorio; **Root Directory = `portal`** (así usa
   `portal/Dockerfile` y `portal/railway.json`).
2. Añadir Postgres y enlazarlo (inyecta `DATABASE_URL`). Sin Postgres funciona con SQLite en el volumen.
3. Añadir un volumen montado en **`/data`**. Sin volumen, los certificados se pierden en cada despliegue.
4. Definir las variables (tabla de arriba).
5. Generar dominio de prueba y luego conectar `certificados.bomberosrestrepo.org` con un CNAME.
6. Tras el primer despliegue: entrar al panel, cambiar la contraseña y **borrar `ADMIN_PASSWORD`**.

Qué hace el contenedor (`portal/Dockerfile`):

- Imagen `python:3.13-slim`, `DATA_DIR=/data`.
- En la construcción ejecuta `collectstatic` con `DEBUG` apagado y valores de usar y tirar para
  `SECRET_KEY` y `ALLOWED_HOSTS` (línea 21): es la única forma de generar el manifiesto que WhiteNoise
  exige en producción.
- Al arrancar: `migrate` → `clearsessions` (borra las sesiones vencidas, entre ellas las de las
  consultas anónimas) → `crear_admin` → gunicorn en `$PORT`.
- Corre como root a propósito (el volumen de Railway se monta con dueño root).
- `portal/railway.json`: healthcheck `/salud/` (timeout 100 s), reinicio `ON_FAILURE` con 3 reintentos.
  Railway ya no deja que un servicio nuevo adopte `railway.json` (Config as Code está en desuso), así
  que en el servicio desplegado esos mismos valores están puestos en su configuración.

### Servicio desplegado (7 de diciembre de 2026)

| Dato | Valor |
|---|---|
| Proyecto y servicio | `BOMBEROS RESTREPO` → `portal-certificados`, junto al servicio del sitio estático. |
| Rama | `portal-certificados`. Cada push que cambie algo dentro de `portal/` lo redespliega (*watch pattern* `/portal/**`). Los cambios fuera de `portal/` no lo tocan. |
| Directorio raíz | `/portal` (usa `portal/Dockerfile`). |
| Región | europe-west4, la misma del sitio. |
| Base de datos | **SQLite dentro del volumen**, sin Postgres (decisión del usuario): `/data/portal.sqlite3`. |
| Volumen | `portal-datos`, 50 GB, montado en `/data`: base de datos y certificados. |
| URL provisional | <https://portal-certificados-production.up.railway.app/> (panel en `/gestion/`, consulta en `/consulta/`). |
| `SITIO_WEB` | La URL provisional del sitio, para que «Volver al sitio web» y el enlace a la política de datos funcionen mientras no haya dominio. Cambiarla al conectar `bomberosrestrepo.org`. |
| Cuenta administrativa | Creada por `crear_admin` en el primer arranque, con contraseña **provisional** que hay que cambiar en el panel. El usuario y la contraseña no se escriben en el repositorio. `ADMIN_PASSWORD` ya se vació en Railway para que los redespliegues no la reinstalen. |
| Respaldos | **No hay todavía.** Las copias programadas del volumen son una función del plan Pro de Railway. |

El primer despliegue falló en el healthcheck: la petición llega con `Host: healthcheck.railway.app` y
Django la rechazaba con 400. Se resolvió añadiendo ese host a `ALLOWED_HOSTS` (ver
[10](10-gotchas-tecnicos.md), punto 29).

Verificado contra la URL pública: `/salud/` 200; redirección de HTTP a HTTPS; HSTS, `X-Frame-Options`,
`nosniff`, `Referrer-Policy` y `Cross-Origin-Opener-Policy`; estilos con manifiesto de WhiteNoise;
`robots.txt` y `noindex`; consulta por cédula de punta a punta (POST, redirección sin la cédula,
mensaje sin resultados, sin caché); entrada al panel con la cuenta administrativa.

## Enlace desde el sitio

En la rama `portal-certificados`, `web/certificado-y-ventas.html` tiene el bloque
«¿Ya tienes tu certificado? Descárgalo cuando lo necesites» (`#descargar`) con el botón
«Entrar al portal de certificados» → `https://certificados.bomberosrestrepo.org/`. Se hizo solo con
clases existentes (`info-card`, `btn btn--primary`) para no tocar `styles.css` ni subir el `?v=`.

Justo después va el bloque `#consulta-cedula` («¿Hiciste un curso con nosotros? Descarga tu
certificado con tu cédula»), escrito en *tú*
como el resto del sitio, con el botón secundario «Consultar mi certificado» →
`https://certificados.bomberosrestrepo.org/consulta/`. También usa solo clases existentes
(`info-card`, `btn btn--secondary`). `politica-de-datos.html` tiene una finalidad nueva para la
consulta en línea, con el borrado del registro a los 90 días.

Ese subdominio **no resuelve** todavía. Si se fusiona la rama antes de desplegar el portal y conectar el
subdominio, **los dos botones** quedan rotos en el sitio público.

## Limitaciones conocidas y pendientes

- **Respaldos**: no hay copia automática del volumen `/data` ni de la base de datos.
- **Recuperación de contraseña por correo**: no existe; la restablece el personal.
- **Aviso de vencimiento** (correo o WhatsApp 30 días antes): el estado ya se calcula, falta el envío.
- **Carga masiva** de establecimientos por CSV.
- **Carga masiva de certificados bomberiles** (un curso entero de una vez): es la fase P2 de la spec
  002 (T-12 a T-14) y solo se hace si la entidad la confirma (PA-4). Mientras tanto, «Grabar y añadir
  otro».
- **Consulta por cédula construida con supuestos**: si basta el documento o se pide un segundo dato
  (PA-2; el punto de extensión está en `bomberil/views.py`, función `consultar`), cómo se recoge la
  autorización del titular (PA-3) y el resto de las preguntas de la spec 002 §7 están por confirmar con
  la entidad.
- **Bloqueo por intentos**: cuenta por documento **o** IP. Muchos usuarios tras una misma IP pueden
  bloquearse entre sí; y un tercero que conozca el NIT de un establecimiento puede bloquear su acceso
  durante 15 minutos con 8 intentos fallidos.
- **Sin páginas 404/500 propias**: en producción se ven las genéricas de Django.
- **Política de datos**: el portal guarda datos de contacto, IP y navegador de los establecimientos; la
  política del sitio no lo menciona. La consulta por cédula sí tiene su finalidad (desde la spec 002),
  pero la política sigue siendo texto modelo pendiente de revisión legal.
- **Fuentes de Google**: el portal también las carga desde Google Fonts.
