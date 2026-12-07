# 04 · Portal de certificados (`portal/`)

> Corte: 6 de diciembre de 2026. **Existe solo en la rama `portal-certificados`** (commit `463212d`,
> 3 de agosto de 2026); no está fusionado en `main`. Verificado leyendo `config/`, `cuentas/`,
> `certificados/`, `templates/`, `static/`, `Dockerfile`, `railway.json` y `requirements.txt`, y
> ejecutando las pruebas (27, todas en verde, el 2026-12-06).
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

Es un servicio independiente del sitio estático; el sitio solo lo enlaza desde
`web/certificado-y-ventas.html#descargar`.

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
```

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

Registro de intentos de acceso fallidos al **login del portal** (`documento`, `ip`, `momento`). Se
bloquea cuando, en los últimos `LOGIN_VENTANA_MINUTOS` (15), hay `LOGIN_MAX_INTENTOS` (8) o más intentos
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

## Roles y permisos

| Rol | Cómo se obtiene | Qué puede hacer |
|---|---|---|
| **Superusuario administrativo** | `python manage.py crear_admin` (lee `ADMIN_DOCUMENTO` y `ADMIN_PASSWORD`) o `createsuperuser`. Queda con `is_staff`, `is_superuser` y `es_administrativo`. | Todo el panel, incluida la sección «Permisos» de cada cuenta (solo visible para superusuarios). |
| **Personal administrativo (no superusuario)** | Un superusuario marca `is_staff` y le asigna grupos o permisos de Django. | Lo que permitan sus permisos de Django en el panel. No ve ni puede cambiar la sección «Permisos». Puede descargar cualquier certificado (la vista de descarga deja pasar a cualquier `is_staff`). |
| **Establecimiento** | Lo crea el personal desde «Cuentas → Añadir cuenta». No es staff. | Entrar al portal, ver y descargar **solo sus** certificados, cambiar su contraseña. |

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

## URLs

| Ruta | Nombre | Acceso | Qué hace |
|---|---|---|---|
| `/` | `portal:login` | Público | Login del establecimiento (con bloqueo por intentos). Si ya hay sesión, redirige al panel. |
| `/mis-certificados/` | `portal:panel` | Con sesión | Certificado vigente e historial. |
| `/certificado/<id>/descargar/` | `portal:descargar` | Con sesión | Descarga el archivo si es del usuario o si el usuario es staff; si no, **404** (no 403, para no confirmar que existe). |
| `/cambiar-contrasena/` | `portal:password` | Con sesión | Cambio de contraseña; al guardar apaga `debe_cambiar_password`. |
| `/salir/` | `portal:logout` | Con sesión (POST) | Cierra la sesión y vuelve al login. |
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
  respuesta. El bloqueo por intentos aplica **solo al login del portal**; el login del panel
  (`/gestion/login/`) no tiene ese freno (ver [09](09-pendientes-y-riesgos.md)).
- **IP real.** `obtener_ip` toma la **última** entrada de `X-Forwarded-For` (la que añade el proxy de
  Railway), para que un cliente no pueda falsearla anteponiendo la suya.
- **Sesión.** Cookie `HttpOnly`, `SameSite=Lax`, 8 horas, expira al cerrar el navegador.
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
- `templates/portal/`: `login.html`, `panel.html`, `password.html` y el parcial `_campo.html` (etiqueta,
  ayuda y errores con icono y texto).
- `templates/admin/base_site.html`: branding del panel con los colores de la marca, respetando los temas
  claro, automático y oscuro de Django; estados de certificado con punto + texto; el aviso de
  credenciales siempre en claro para leerlo de un vistazo.
- `static/portal/css/portal.css` (410 líneas): tokens tomados del sitio público (`--color-primary`,
  `--color-navy`, etc.) y componentes en español (`boton`, `tarjeta`, `aviso`, `etiqueta`, `historial`).
- Datos de la entidad: el diccionario `ENTIDAD` de `config/settings.py`, inyectado en todas las
  plantillas como `{{ entidad.* }}` por `config/context.py`.
- Filtro `fecha_larga` (`certificados/templatetags/formato.py`): «3 de agosto de 2026», con el mes en
  minúscula.

## Configuración

Variables de entorno (solo nombres; ver `portal/.env.example`):

| Variable | Obligatoria | Uso |
|---|---|---|
| `SECRET_KEY` | Sí en producción | Clave de Django. |
| `ALLOWED_HOSTS` | Sí en producción | Dominios separados por comas, sin `https://`. |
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

**27 pruebas** (10 en `cuentas/tests.py`, 17 en `certificados/tests.py`). Resultado al 2026-12-06:
`Ran 27 tests … OK`. Cubren:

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

Para no crear `portal/.data/` al correr las pruebas se puede apuntar `DATA_DIR` a una carpeta temporal.

`portal/README.md` y `CONTEXTO-DESARROLLO.md` dicen **25** pruebas: es un dato desfasado (el mensaje del
commit `463212d` ya decía 27).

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
- Al arrancar: `migrate` → `crear_admin` → gunicorn en `$PORT`.
- Corre como root a propósito (el volumen de Railway se monta con dueño root).
- `portal/railway.json`: healthcheck `/salud/` (timeout 100 s), reinicio `ON_FAILURE` con 3 reintentos.

Hay que decidir de qué rama despliega este servicio: hoy el código solo está en `portal-certificados`.
Si ya existe el servicio en Railway y desde qué rama: **Por confirmar**.

## Enlace desde el sitio

En la rama `portal-certificados`, `web/certificado-y-ventas.html` tiene el bloque
«¿Ya tienes tu certificado? Descárgalo cuando lo necesites» (`#descargar`) con el botón
«Entrar al portal de certificados» → `https://certificados.bomberosrestrepo.org/`. Se hizo solo con
clases existentes (`info-card`, `btn btn--primary`) para no tocar `styles.css` ni subir el `?v=`.

Ese subdominio **no resuelve** todavía. Si se fusiona la rama antes de desplegar el portal y conectar el
subdominio, el botón queda roto en el sitio público.

## Limitaciones conocidas y pendientes

- **Respaldos**: no hay copia automática del volumen `/data` ni de la base de datos.
- **Recuperación de contraseña por correo**: no existe; la restablece el personal.
- **Aviso de vencimiento** (correo o WhatsApp 30 días antes): el estado ya se calcula, falta el envío.
- **Carga masiva** de establecimientos por CSV.
- **Bloqueo por intentos**: cuenta por documento **o** IP. Muchos usuarios tras una misma IP pueden
  bloquearse entre sí; y un tercero que conozca el NIT de un establecimiento puede bloquear su acceso
  durante 15 minutos con 8 intentos fallidos.
- **Panel sin bloqueo por intentos** en `/gestion/login/`.
- **Sin páginas 404/500 propias**: en producción se ven las genéricas de Django.
- **Política de datos**: el portal guarda datos de contacto, IP y navegador; la política del sitio no lo
  menciona.
- **Fuentes de Google**: el portal también las carga desde Google Fonts.
