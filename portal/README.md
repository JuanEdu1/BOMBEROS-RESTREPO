# Portal de certificados — Bomberos Voluntarios de Restrepo

Aplicación Django que resuelve tres cosas:

1. **Panel administrativo** (`/gestion/`) para el personal de bomberos: crea la cuenta de un
   establecimiento y le sube el certificado de seguridad humana en la **misma pantalla**, y publica
   los certificados de los cursos que dicta la entidad.
2. **Portal público** (`/`) para el establecimiento: entra con su NIT o cédula y descarga su
   certificado las veces que quiera.
3. **Consulta por cédula** (`/consulta/`) para las personas que hicieron un curso: escriben su número
   de documento y la **clave dinámica** que el personal les manda por WhatsApp, y descargan su
   certificado bomberil **sin cuenta ni contraseña**
   (specs [`002`](../specs/002-certificado-bomberil/spec.md) y
   [`006`](../specs/006-clave-dinamica/spec.md)).

Es un servicio **independiente** del sitio estático de [`../web/`](../web/): se despliega aparte y el
sitio solo lo enlaza desde `certificado-y-ventas.html`.

---

## Cómo funciona

### Las cuentas se reutilizan

Una cuenta = un establecimiento, **para siempre**. Cada año, cuando se renueva la inspección, el
administrativo abre la misma cuenta y le sube el certificado nuevo: el anterior queda en el historial
y la persona sigue entrando con las mismas credenciales. Nunca hace falta crear una cuenta repetida
(el formulario lo impide y avisa).

### El identificador es el documento

Se entra con el **NIT o la cédula**, no con un usuario inventado. El documento se normaliza solo:
`822.006.554-8`, `822 006 554` y `8220065548` son el mismo. Además, si la cuenta se grabó con dígito
de verificación y la persona lo escribe sin él (o al revés), igual entra — siempre que la
coincidencia sea inequívoca; si hay dos cuentas candidatas no se adivina.

### Los certificados no son públicos

Los archivos se guardan en `CERTIFICADOS_ROOT` (el volumen), **fuera** de los estáticos, con nombre
aleatorio y sin ninguna URL que los sirva. La única salida es la vista de descarga, que comprueba la
sesión: si un establecimiento pide el certificado de otro recibe un 404. Cada descarga queda
registrada (fecha, IP, navegador) como evidencia de entrega.

### Contraseñas

Al crear la cuenta se genera una contraseña dictable por teléfono (`K7RM-49TP-XW3D`, sin letras que
se confundan con números) y se muestra **una sola vez** en un aviso amarillo, junto con la dirección
del portal y el documento. A partir de ahí queda cifrada y no se puede consultar: si se pierde, se usa
la acción **«Restablecer contraseña»** del listado de cuentas, que genera otra y la vuelve a mostrar.

El portal invita al establecimiento a cambiarla por una suya, pero no lo obliga: descargar un
certificado es un trámite de un minuto y forzar el cambio solo generaría llamadas a la estación.

### Certificados bomberiles: consulta por cédula y clave dinámica, sin cuenta

Son los certificados de **personas** (cursos y capacitaciones), en la app `bomberil`. No hay cuentas:

1. La persona escribe su documento (con o sin puntos) y la **clave dinámica** en `/consulta/`. La clave
   tiene 6 números, la genera el personal en el panel y sirve **72 horas** para todas las descargas que
   haga falta (spec 006). Una clave nueva anula la anterior, y a los **5 intentos fallidos** la clave se
   bloquea. Clave equivocada, vencida, anulada o bloqueada, o cédula sin clave: siempre el mismo
   mensaje, que no revela si la cédula tiene certificados. La base solo guarda una huella de la clave
   (HMAC-SHA256), nunca la clave.
   El formulario va por POST y redirige a `/consulta/resultados/`, así que **la cédula nunca aparece en
   una dirección**.
2. Los certificados encontrados quedan en la **sesión anónima del navegador durante 15 minutos**. La
   descarga solo se permite para esos certificados: cambiar el número en la dirección o compartir el
   enlace da 404.
3. Si el personal oculta un certificado, desaparece de la consulta al instante, aunque alguien ya lo
   tuviera en pantalla.

Frenos contra el abuso: **20 consultas cada 15 minutos por conexión** (la 21 recibe un aviso con los
canales de contacto), un **campo trampa** invisible que delata a los programas automáticos (se usa en
vez de un CAPTCHA, que pondría cookies de terceros) y un **registro de cada consulta** (documento, IP,
si la clave fue correcta, resultados) que se borra solo a los 90 días. Cada descarga del público queda
registrada con la clave usada, igual que las de los establecimientos.

Los archivos van al mismo almacenamiento privado, en `CERTIFICADOS_ROOT/bomberiles/`. Además de la
extensión y el tamaño, se comprueba que el contenido corresponda al formato (una página web renombrada
a `.pdf` se rechaza).

### Solicitud del certificado (spec 004)

Si la persona no encuentra su certificado, lo pide en `/consulta/solicitar/` (enlazado desde la consulta
y desde «No encontramos certificados», con el documento ya escrito). Deja tipo y número de documento,
nombre completo, curso (de la lista o escrito), fecha aproximada, WhatsApp y la autorización de datos.
El envío va por POST y redirige a una confirmación, sin la cédula en la dirección. Frenos: **5
solicitudes por hora por conexión**, el mismo campo trampa y **sin duplicados**: si ya hay una abierta
con el mismo documento y curso, no se crea otra y la respuesta es la misma. Las solicitudes cerradas se
borran solas a los **180 días**.

---

## Uso diario del personal administrativo

**Cómo está organizado el panel** (spec [`005`](../specs/005-apariencia-panel/spec.md)). Al entrar,
la portada saluda y muestra, según los permisos de cada cuenta: el aviso de solicitudes pendientes, cuatro
cifras (solicitudes pendientes, certificados bomberiles publicados, certificados de establecimientos y
consultas de los últimos 30 días) y los accesos rápidos («Cargar certificado bomberil», «Atender
solicitudes», «Cargar certificado de establecimiento», «Crear cuenta», «Abrir la consulta pública»). La
barra de arriba lleva a cada sección: **Solicitudes** (con el número de pendientes),
**Certificados bomberiles**, **Certificados de establecimientos**, **Cuentas de acceso** y **Grupos y
permisos**; cada una abre un menú con sus listas y un «+» para añadir. El botón del círculo, arriba a la
derecha, cambia entre tema claro, oscuro o el del sistema.

**Crear un establecimiento con su certificado**

1. `/gestion/` → **Cuentas** → **Añadir cuenta**.
2. Escribir el NIT o la cédula y los datos del establecimiento. Dejar la contraseña vacía.
3. Abajo, en *Certificados del establecimiento*, adjuntar el PDF y poner la fecha de expedición.
   Si se deja vacía la de vencimiento, se calcula un año después.
4. **Grabar**. Aparece el aviso con el usuario y la contraseña: entregárselos al establecimiento.

**Renovar el certificado del año siguiente**

Buscar la cuenta por nombre o documento → abrirla → en *Certificados del establecimiento* usar la
fila vacía del final para subir el nuevo. No se toca nada más: las credenciales siguen sirviendo.

**Su propia contraseña del panel:** arriba a la derecha, *Cambiar contraseña*
(`/gestion/password_change/`). Cada persona del personal debería tener su cuenta y su clave.

**Si el panel no lo deja entrar** («Demasiados intentos fallidos»): tras 8 intentos fallidos en 15
minutos, desde ese documento o esa conexión, el panel y el portal se bloquean 15 minutos. Espere, o
pida a otro superusuario que borre los registros en *Intentos fallidos*.

**Otras acciones del listado:** restablecer contraseña, bloquear el acceso (conserva el historial) y
reactivarlo. La columna *Certificado* muestra el estado del más reciente: vigente, por vencer (faltan
30 días o menos) o vencido.

### Certificados bomberiles (cursos)

**Primero, una sola vez: crear los cursos.** `/gestion/` → **Certificados bomberiles → Cursos** →
**Añadir curso**. Escribir el nombre tal como sale en el certificado y la vigencia en meses (vacía si
no vence). Un curso que ya no se dicta se **desmarca como activo**: deja de ofrecerse, pero los
certificados que ya existen lo conservan.

**Publicar un certificado**

1. **Certificados bomberiles → Certificados bomberiles → Añadir**.
2. Tipo y número de documento (con o sin puntos), nombre del titular tal como figura en el certificado.
3. Curso, fecha de expedición y, si lo tiene, el número del certificado. El vencimiento se calcula
   solo con la vigencia del curso.
4. Adjuntar el archivo (PDF, JPG o PNG, máximo 15 MB).
5. Marcar **«El titular autorizó la consulta en línea»**: sin esa marca no se guarda (Ley 1581 de 2012).
6. **Grabar**. Desde ese momento la persona lo encuentra con su cédula.

**Un curso completo:** usar **«Grabar y añadir otro»**. El formulario siguiente ya trae el mismo curso
y la misma fecha; solo se cambian titular, documento y archivo.

**Buscar, ocultar, corregir.** El buscador acepta la cédula con o sin puntos, el nombre o el número
del certificado. Para sacar uno de la consulta sin borrarlo: marcarlo en el listado → acción
**«Ocultar de la consulta»** (en la columna *Estado* aparece como «Oculto»); **«Publicar en la
consulta»** lo devuelve. Para corregir el archivo, abrir el certificado y subir el nuevo: el anterior
se borra del disco. **Abrir** (en el listado) muestra el archivo sin que cuente como descarga del
titular. Si se repite curso, documento y fecha, el panel avisa en vez de crear un duplicado.

**Registros.** *Consultas* y *Descargas* (dentro de *Certificados bomberiles*) se pueden revisar pero no
modificar.

### Clave de descarga: entregar el certificado (spec 006)

Sin clave, la persona no puede descargar su certificado. Para entregárselo:

1. Abrir el certificado → **Generar clave de descarga** (arriba a la derecha). También se puede desde
   **Certificados bomberiles → Claves de descarga → Generar clave**, escribiendo la cédula.
2. Escribir el **WhatsApp de la persona** si se tiene (no se guarda; si se deja vacío, después se elige
   el chat en WhatsApp) y **Grabar**. Solo se genera para una cédula con certificados publicados.
3. Sale la clave en grande. **Enviar por WhatsApp** abre el chat con el mensaje listo (enlace a la
   consulta, la clave y hasta cuándo sirve). Debajo está el mismo mensaje para copiarlo.
4. **La clave se ve solo en esa pantalla**, durante 30 minutos y solo para quien la generó. Si se pierde
   antes de enviarla, se genera otra: la anterior deja de servir.

Si la persona dice que la clave no le sirve (venció, se equivocó varias veces o se generó otra), se
genera una nueva. En **Claves de descarga** se ve cada clave con su estado (vigente, vencida, anulada o
bloqueada), cuántas veces se usó y quién la generó; la acción **«Anular las claves seleccionadas»** las
deja sin efecto. Las claves se borran solas 90 días después de vencer.

### Solicitudes de certificado

Cuando hay solicitudes pendientes, la portada del panel lo avisa arriba con un enlace.

1. **Certificados bomberiles → Solicitudes de certificado**. Las pendientes salen primero. El buscador
   acepta la cédula con o sin puntos o el nombre.
2. Abrir la solicitud: arriba están los datos de la persona y, más abajo, los certificados que ya
   tiene cargados con esa cédula (por si ya estaba y solo escribió mal el número al consultar).
3. Si va a tardar, cambiar el estado a **En proceso** (o usar la acción del listado).
4. **Cargar el certificado** (botón de arriba a la derecha): abre el alta con el documento, el nombre y
   el curso ya escritos. Se completan la fecha y el archivo, se marca la autorización y **Grabar**. La
   solicitud queda **Atendida** y el panel vuelve a ella.
5. **Generar clave y avisar por WhatsApp**: abre la generación de la clave con la cédula y el WhatsApp
   de la solicitud ya escritos. Al grabar, sale la clave con el botón **Enviar por WhatsApp** (ver
   «Clave de descarga» arriba).
6. Si no se encuentra el registro del curso: estado **No encontrada**, una **nota interna** con el
   motivo y **Escribir por WhatsApp**, que en ese estado pide más datos a la persona.

Las solicitudes no se crean desde el panel: solo las envía el público.

**Personal sin superusuario.** La cuenta que crea `crear_admin` es superusuario y ve todo. Una cuenta
de personal sin superusuario necesita que se le den los permisos de los modelos de `bomberil`
(*Cuentas* → abrir la cuenta → *Permisos*). Sin el permiso «Can view certificado bomberil» tampoco
puede abrir los archivos.

---

## Desarrollo local

```bash
cd portal
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt   # Linux/Mac: .venv/bin/python

DEBUG=1 .venv/Scripts/python.exe manage.py migrate
DEBUG=1 .venv/Scripts/python.exe manage.py createsuperuser
DEBUG=1 .venv/Scripts/python.exe manage.py runserver
```

Usar `python` (3.13), **no** `py`. Con `DEBUG=1` no hace falta `SECRET_KEY` ni `ALLOWED_HOSTS`, la
base es SQLite en `portal/.data/` y los estáticos se sirven sin `collectstatic`.

- Portal: <http://127.0.0.1:8000/>
- Consulta por cédula: <http://127.0.0.1:8000/consulta/>
- Panel: <http://127.0.0.1:8000/gestion/>

**Pruebas** (118 casos. Portal de establecimientos: alta desde el admin, descarga, aislamiento entre
establecimientos, reutilización de la cuenta, bloqueo por fuerza bruta en el portal y en el panel. Consulta por cédula: modelo,
panel, consulta, descarga y privacidad. Solicitud: formulario, freno, duplicados, retención y panel.
Apariencia del panel: entrada, cifras y accesos según permisos, navegación y títulos.
Cada una nombra el criterio de la spec que cubre):

```bash
DEBUG=1 .venv/Scripts/python.exe manage.py test
```

---

## Despliegue en Railway

Se añade como **segundo servicio** del mismo proyecto, junto al sitio estático.

1. Railway → **New Service → GitHub Repo** → este repositorio.
2. **Settings → Root Directory** = `portal`. Así toma este `Dockerfile` y este `railway.json`.
3. **Add Postgres** al proyecto y enlazarlo al servicio (inyecta `DATABASE_URL`).
   Sin Postgres funciona con SQLite dentro del volumen, pero Postgres es más seguro para los respaldos.
4. **Settings → Volumes → Add Volume**, punto de montaje **`/data`**. Sin esto los certificados se
   pierden en cada despliegue.
5. **Variables** (ver [`.env.example`](.env.example)):

   | Variable | Valor |
   |---|---|
   | `SECRET_KEY` | `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
   | `ALLOWED_HOSTS` | `certificados.bomberosrestrepo.org`, el dominio `*.up.railway.app` mientras tanto y **`healthcheck.railway.app`** (sin este, el healthcheck recibe 400 y el despliegue falla) |
   | `CSRF_TRUSTED_ORIGINS` | `https://certificados.bomberosrestrepo.org` |
   | `DATA_DIR` | `/data` |
   | `ADMIN_DOCUMENTO` | cédula del administrativo |
   | `ADMIN_PASSWORD` | contraseña inicial (10+ caracteres) |

   `RAILWAY_PUBLIC_DOMAIN` la pone Railway sola y se añade a `ALLOWED_HOSTS` automáticamente.

   Opcionales de la consulta por cédula (los valores por defecto sirven):
   `BOMBERIL_MAX_CONSULTAS` (20), `BOMBERIL_VENTANA_MINUTOS` (15), `BOMBERIL_RESULTADOS_MINUTOS` (15) y
   `BOMBERIL_RETENCION_DIAS` (90). De la solicitud: `BOMBERIL_MAX_SOLICITUDES` (5),
   `BOMBERIL_SOLICITUDES_VENTANA_MINUTOS` (60) y `BOMBERIL_SOLICITUDES_RETENCION_DIAS` (180). De la
   clave dinámica: `BOMBERIL_CLAVE_HORAS` (72) y `BOMBERIL_CLAVE_INTENTOS` (5).

6. **Settings → Networking → Generate Domain** para probar, y luego **Custom Domain** con
   `certificados.bomberosrestrepo.org` (registro `CNAME` en el DNS).
7. Terminado el primer despliegue: entrar al panel, cambiar la contraseña del administrativo y
   **borrar `ADMIN_PASSWORD`** de las variables para que no quede escrita.

El arranque ejecuta `migrate`, `clearsessions` (cada consulta por cédula crea una sesión anónima; así
no se acumulan las vencidas) y `crear_admin` antes de levantar gunicorn. El healthcheck es `/salud/`,
exento de la redirección a HTTPS porque Railway lo consulta por HTTP interno.

> El contenedor corre como root a propósito: el volumen de Railway se monta con dueño root y un
> usuario sin privilegios no podría escribir los certificados.

### Enlace desde el sitio estático

`web/certificado-y-ventas.html` tiene un bloque **«¿Ya tienes tu certificado?»** (ancla `#descargar`)
que apunta a `https://certificados.bomberosrestrepo.org/`. Igual que el resto del SEO del sitio, esa
dirección **todavía no resuelve**: el enlace empieza a funcionar cuando se conecte el subdominio.
Justo debajo, el bloque **«¿Hiciste un curso con nosotros?»** (ancla `#consulta-cedula`) apunta a
`https://certificados.bomberosrestrepo.org/consulta/`. Si se decide otra dirección, hay que cambiar
las dos.

---

## Estructura

```
portal/
├── config/              settings · urls · wsgi · context processor
├── cuentas/             usuario por documento, backend de auth, admin de cuentas
│   ├── backends.py      DocumentoBackend (tolera puntos y dígito de verificación)
│   ├── models.py        Usuario · IntentoFallido (freno a la fuerza bruta)
│   ├── utils.py         normalización de documentos · claves dictables
│   ├── templatetags/panel.py  cifras, accesos y secciones de la portada del panel (spec 005)
│   └── management/commands/crear_admin.py
├── certificados/        modelo, almacenamiento privado, vistas del portal
│   ├── storage.py       AlmacenamientoPrivado (sin URL pública)
│   ├── models.py        Certificado · DescargaCertificado
│   └── views.py         login, panel, descarga, cambio de contraseña
├── bomberil/            certificados de cursos: consulta por cédula sin cuenta
│   ├── models.py        TipoCertificado · CertificadoBomberil · ConsultaBomberil · DescargaBomberil · SolicitudCertificado
│   ├── views.py         consulta · resultados · descarga · nueva consulta · solicitud
│   ├── utils.py         vencimiento por meses · firma del archivo · sesión de la consulta · WhatsApp
│   └── admin.py         alta, búsqueda con puntos, ocultar/publicar, registros, solicitudes
├── templates/           base + portal + consulta + tema del panel (admin/: entrada, portada, navegación)
├── static/portal/css/   tokens de marca del sitio público
├── static/panel/        tema del panel: panel.css (claro y oscuro) y panel.js (menús, «Mostrar» clave)
└── Dockerfile · railway.json · requirements.txt
```

---

## Pendientes

- **Respaldo periódico** del volumen `/data` y de la base: hoy no hay copia automática.
- **Recuperación de contraseña por correo**: no existe; hoy la restablece el administrativo. Requiere
  SMTP y que los establecimientos den correo.
- **Aviso de vencimiento** (correo o WhatsApp 30 días antes). El estado ya se calcula; falta el envío.
- **Carga masiva** de establecimientos por CSV, si la lista inicial es larga.
- El bloqueo por intentos fallidos usa la IP que reporta el proxy; con muchos usuarios tras una misma
  IP (un centro comercial, por ejemplo) podría bloquear de más. Subir `LOGIN_MAX_INTENTOS` si pasa.
  Lo mismo vale para la consulta por cédula con `BOMBERIL_MAX_CONSULTAS`.
- **Consulta por cédula, decisiones de la entidad** (spec 002 §7): qué certificado es exactamente, si
  basta la cédula o se pide un segundo dato, la autorización de los titulares y el tiempo de guardar
  las consultas. Hoy funciona con los supuestos del borrador.
- **Carga masiva de un curso** (varios PDF a la vez): prioridad baja en la spec 002; hoy se usa
  «Grabar y añadir otro».
