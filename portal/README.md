# Portal de certificados — Bomberos Voluntarios de Restrepo

Aplicación Django que resuelve dos cosas:

1. **Panel administrativo** (`/gestion/`) para el personal de bomberos: crea la cuenta de un
   establecimiento y le sube el certificado de seguridad humana en la **misma pantalla**.
2. **Portal público** (`/`) para el establecimiento: entra con su NIT o cédula y descarga su
   certificado las veces que quiera.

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

---

## Uso diario del personal administrativo

**Crear un establecimiento con su certificado**

1. `/gestion/` → **Cuentas** → **Añadir cuenta**.
2. Escribir el NIT o la cédula y los datos del establecimiento. Dejar la contraseña vacía.
3. Abajo, en *Certificados del establecimiento*, adjuntar el PDF y poner la fecha de expedición.
   Si se deja vacía la de vencimiento, se calcula un año después.
4. **Grabar**. Aparece el aviso con el usuario y la contraseña: entregárselos al establecimiento.

**Renovar el certificado del año siguiente**

Buscar la cuenta por nombre o documento → abrirla → en *Certificados del establecimiento* usar la
fila vacía del final para subir el nuevo. No se toca nada más: las credenciales siguen sirviendo.

**Otras acciones del listado:** restablecer contraseña, bloquear el acceso (conserva el historial) y
reactivarlo. La columna *Certificado* muestra el estado del más reciente: vigente, por vencer (faltan
30 días o menos) o vencido.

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
- Panel: <http://127.0.0.1:8000/gestion/>

**Pruebas** (25 casos: alta desde el admin, descarga, aislamiento entre establecimientos, reutilización
de la cuenta, bloqueo por fuerza bruta):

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
   | `ALLOWED_HOSTS` | `certificados.bomberosrestrepo.org` (y el dominio `*.up.railway.app` mientras tanto) |
   | `CSRF_TRUSTED_ORIGINS` | `https://certificados.bomberosrestrepo.org` |
   | `DATA_DIR` | `/data` |
   | `ADMIN_DOCUMENTO` | cédula del administrativo |
   | `ADMIN_PASSWORD` | contraseña inicial (10+ caracteres) |

   `RAILWAY_PUBLIC_DOMAIN` la pone Railway sola y se añade a `ALLOWED_HOSTS` automáticamente.

6. **Settings → Networking → Generate Domain** para probar, y luego **Custom Domain** con
   `certificados.bomberosrestrepo.org` (registro `CNAME` en el DNS).
7. Terminado el primer despliegue: entrar al panel, cambiar la contraseña del administrativo y
   **borrar `ADMIN_PASSWORD`** de las variables para que no quede escrita.

El arranque ejecuta `migrate` y `crear_admin` antes de levantar gunicorn. El healthcheck es `/salud/`,
exento de la redirección a HTTPS porque Railway lo consulta por HTTP interno.

> El contenedor corre como root a propósito: el volumen de Railway se monta con dueño root y un
> usuario sin privilegios no podría escribir los certificados.

### Enlace desde el sitio estático

`web/certificado-y-ventas.html` tiene un bloque **«¿Ya tienes tu certificado?»** (ancla `#descargar`)
que apunta a `https://certificados.bomberosrestrepo.org/`. Igual que el resto del SEO del sitio, esa
dirección **todavía no resuelve**: el enlace empieza a funcionar cuando se conecte el subdominio. Si
se decide otra dirección, hay que cambiarla ahí (una sola ocurrencia).

---

## Estructura

```
portal/
├── config/              settings · urls · wsgi · context processor
├── cuentas/             usuario por documento, backend de auth, admin de cuentas
│   ├── backends.py      DocumentoBackend (tolera puntos y dígito de verificación)
│   ├── models.py        Usuario · IntentoFallido (freno a la fuerza bruta)
│   ├── utils.py         normalización de documentos · claves dictables
│   └── management/commands/crear_admin.py
├── certificados/        modelo, almacenamiento privado, vistas del portal
│   ├── storage.py       AlmacenamientoPrivado (sin URL pública)
│   ├── models.py        Certificado · DescargaCertificado
│   └── views.py         login, panel, descarga, cambio de contraseña
├── templates/           base + portal + branding del admin de Django
├── static/portal/css/   tokens de marca del sitio público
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
