# 002 · Certificado bomberil por cédula — Plan

| | |
|---|---|
| **Estado** | Aprobado — En curso (sigue el estado de [spec.md](spec.md)) |
| **Tareas** | [tasks.md](tasks.md) |
| **Supuesto base** | PA-1 = A (certificados de personas). Las variantes B y C están en §12. |

---

## 1. Estrategia

Se crea una app Django nueva, **`bomberil`**, dentro de `portal/`. No hay cuentas: la persona consulta con
su documento, los resultados se guardan en su **sesión anónima** durante 15 minutos y la descarga solo se
permite para los certificados de esa consulta.

Se reutiliza lo que ya existe en el portal **sin modificarlo**:

| Pieza existente | Uso en `bomberil` |
|---|---|
| `certificados.storage.almacenamiento_privado` | Mismo almacenamiento sin URL pública, subcarpeta `bomberiles/`. |
| `certificados.models.validar_certificado` | Extensión y tamaño del archivo. |
| `certificados.models._slug_simple` | Nombre del archivo descargado. |
| `certificados.views.obtener_ip` | IP real detrás del proxy de Railway (última entrada de `X-Forwarded-For`). |
| `certificados.admin.etiqueta_estado` | Estado con punto y texto en el panel (funciona por *duck typing*). |
| `cuentas.utils.normalizar_documento` | Normalización del documento. |
| `certificados/templatetags/formato.py` (`fecha_larga`) | Fechas en las plantillas. |
| `templates/base.html`, `templates/portal/_campo.html`, `static/portal/css/portal.css` | Marca, cabecera, pie, campos y componentes (`tarjeta`, `historial`, `etiqueta`, `boton`, `aviso`). |

## 2. Decisiones y su porqué

| # | Decisión | Por qué | Rastrea a |
|---|---|---|---|
| DT-1 | Dentro del portal Django y no en `web/` | `web/` es estático. El portal ya tiene panel, almacenamiento privado, registro de descargas y despliegue. | Problema, RNF-4, RNF-5 |
| DT-2 | App nueva `bomberil` y no modelos nuevos en `certificados` | Separa dos flujos con reglas de acceso opuestas (con cuenta y sin cuenta) y no toca código ya probado. | CE-1 |
| DT-3 | Autorización de la descarga por **sesión anónima** con lista de ids y caducidad | Sin cuentas no hay a quién atar el permiso. La sesión impide adivinar ids y compartir enlaces. | CA-1.6, CA-6.2, CA-6.3 |
| DT-4 | POST y redirección (PRG); la descarga va por id, nunca por documento | La cédula no queda en registros del servidor, en el historial ni en la cabecera `Referer`, y recargar no reenvía. | CA-1.4, CA-1.5 |
| DT-5 | Contador propio de consultas (`ConsultaBomberil`) en base de datos | `IntentoFallido` cuenta solo fallos y se borra al acertar; aquí también hay que contar los aciertos, porque recorrer cédulas también acierta. En base de datos y no en caché, porque cada worker de gunicorn tendría su propio contador. | CA-6.1, CA-6.5 |
| DT-6 | Límite por defecto: 20 consultas cada 15 minutos | Los empleados de una empresa que hicieron el mismo curso pueden consultar desde la misma IP. El login usa 8, pero allí cada persona prueba una sola cuenta. | CA-6.1 |
| DT-7 | Campo trampa y no CAPTCHA | Un CAPTCHA de Google o Cloudflare pone cookies de terceros, en contra del criterio de `PREGUNTAS-LEGALES-CLIENTE.md` §7.1. | CA-6.4 |
| DT-8 | Se comprueban los primeros bytes del archivo además de la extensión | Evita guardar un HTML renombrado a `.pdf`. La descarga como adjunto con `nosniff` es la segunda barrera. | CA-3.3 |
| DT-9 | Modelo `TipoCertificado` con vigencia en meses | Nombres consistentes, filtro por curso, vencimiento calculado y base para la carga masiva. | PA-5, PA-6, CA-3.5 |
| DT-10 | Se **duplica** la lógica de archivo y estado de `Certificado` (unas 40 líneas) en vez de extraer un modelo abstracto | Extraerla obligaría a tocar `Certificado`, que ya está probado. Cada duplicado lleva un comentario que apunta al original. | CE-1 |
| DT-11 | Mismo mensaje para un documento inexistente y para uno con certificados ocultos | No revelar si una cédula tiene certificados ocultos. | CA-2.2 |

---

## 3. Flujo

```
PERSONA
  │  GET  /consulta/                         → formulario
  │  POST /consulta/  (documento)
  │        ├─ ¿la IP superó el límite?       → 429 + aviso, no busca
  │        ├─ ¿formulario inválido?          → 200 + error junto al campo, no cuenta
  │        ├─ ¿campo trampa lleno?           → se registra, sesión con 0 resultados
  │        ├─ busca publicados por documento normalizado
  │        ├─ registra ConsultaBomberil (documento, IP, nº de resultados)
  │        └─ session["bomberil"] = {ids, consultado, vence}   → 302
  │  GET  /consulta/resultados/              → lista o «sin resultados»; no-store
  │  GET  /consulta/certificado/<pk>/descargar/
  │        ├─ pk en los ids de la sesión, sin caducar y publicado → archivo + DescargaBomberil
  │        └─ si no                                              → 404
  │  POST /consulta/nueva/                   → borra la consulta → 302 /consulta/

PERSONAL
  /gestion/bomberil/certificadobomberil/     → listado, alta, edición, publicar y ocultar
  /gestion/bomberil/tipocertificado/         → cursos y su vigencia
  /gestion/bomberil/consultabomberil/        → registro de consultas (solo lectura)
  /gestion/bomberil/descargabomberil/        → registro de descargas (solo lectura)
  «Abrir» en el panel → misma vista de descarga; el personal pasa sin consulta y no se registra
```

---

## 4. Archivos afectados

```
portal/
├── bomberil/                         NUEVO
│   ├── __init__.py · apps.py
│   ├── models.py        TipoCertificado · CertificadoBomberil · ConsultaBomberil · DescargaBomberil
│   ├── forms.py         ConsultaForm · CertificadoBomberilAdminForm · (P2) CargaMasivaForm
│   ├── views.py         consultar · resultados · descargar · nueva_consulta
│   ├── urls.py          app_name = "bomberil"
│   ├── admin.py
│   ├── utils.py         sumar_meses · validar_firma_archivo · sesión de consulta
│   ├── migrations/0001_initial.py
│   └── tests.py
├── templates/bomberil/consulta.html · resultados.html          NUEVO
├── templates/portal/login.html       + tarjeta hacia la consulta
├── templates/base.html               meta description genérica
├── config/settings.py                + app en INSTALLED_APPS, + ajustes BOMBERIL_*
├── config/urls.py                    + path("consulta/", include("bomberil.urls"))
├── static/portal/css/portal.css      + .campo-trampa y .nota-datos (aviso de datos y caducidad)
├── Dockerfile                        + clearsessions en el arranque
└── .env.example                      + BOMBERIL_* comentados
web/certificado-y-ventas.html         + bloque con enlace a la consulta (ver riesgo R-1)
```

Las importaciones desde `certificados`, incluida la función privada `_slug_simple`, son deliberadas (DT-10).

---

## 5. Modelo de datos

### `TipoCertificado`

| Campo | Tipo | Notas |
|---|---|---|
| `nombre` | `CharField(120, unique)` | «Curso de brigadista nivel básico». |
| `vigencia_meses` | `PositiveSmallIntegerField(null, blank)` | Vacío = no vence. |
| `activo` | `BooleanField(default=True)` | Inactivo: no se ofrece para certificados nuevos. |

### `CertificadoBomberil`

| Campo | Tipo | Notas |
|---|---|---|
| `tipo_documento` | `CharField(4, choices)` | `CC` (por defecto), `CE`, `TI`, `PAS`, `PPT`. El PPT importa en el Meta por la población migrante venezolana. |
| `documento` | `CharField(20, db_index)` | Normalizado en `clean()` y `save()`. Mínimo 5. |
| `nombre_titular` | `CharField(160)` | Tal como figura en el certificado. |
| `tipo` | `ForeignKey(TipoCertificado, PROTECT)` | `related_name="certificados"`. |
| `numero` | `CharField(60, blank)` | Consecutivo, si lo tiene. |
| `archivo` | `FileField` | `upload_to=ruta_bomberil`, `storage=almacenamiento_privado`, validadores `validar_certificado` y `validar_firma_archivo`. |
| `nombre_archivo` · `tamano` | no editables | Se rellenan al guardar, igual que en `Certificado`. |
| `fecha_expedicion` | `DateField(default=localdate)` | |
| `fecha_vencimiento` | `DateField(null, blank)` | Si queda vacía y el tipo tiene vigencia, se calcula con `sumar_meses`. |
| `observaciones` | `TextField(blank)` | Visible para el titular. |
| `publicado` | `BooleanField(default=True)` | Falso = fuera de la consulta. |
| `autorizacion_titular` | `BooleanField(default=False)` | Obligatoria en el formulario del panel si PA-3 lo confirma. |
| `creado_en` · `actualizado_en` · `creado_por` | auditoría | `creado_por` → `AUTH_USER_MODEL`, `SET_NULL`. |

```python
class Meta:
    ordering = ["-fecha_expedicion", "-creado_en"]
    indexes = [models.Index(fields=["documento", "-fecha_expedicion"])]
    constraints = [
        models.UniqueConstraint(
            fields=["documento", "tipo", "fecha_expedicion"],
            name="bomberil_unico_por_curso_y_fecha",
            violation_error_message=(
                "Ya hay un certificado de este curso para este documento con la misma "
                "fecha. Ábralo y reemplace el archivo en vez de crear otro."
            ),
        )
    ]
```

**Comportamiento**, mismo patrón que `certificados.Certificado` (ya cubierto por sus pruebas):

- `ruta_bomberil(instancia, nombre)` → `bomberiles/<documento>/<uuid4>.<ext>`. No choca con las carpetas
  de establecimientos: los documentos normalizados van en mayúscula y `bomberiles` va en minúscula.
- `save()`: normaliza el documento, calcula el vencimiento, anota `nombre_archivo` y `tamano` mientras el
  archivo aún no se ha escrito en disco, y borra el archivo anterior si se reemplazó.
- `delete()`: borra el archivo del disco.
- `objects.publicados()`: `publicado=True`.
- Propiedades: `dias_restantes`, `estado`, `estado_texto`, `extension`, `tamano_legible`,
  `nombre_descarga` (`certificado-bomberil-<slug del titular>-<año>.<ext>`).
- `Estado`: `vigente`, `por_vencer` (30 días o menos), `vencido` y `sin_fecha` con la etiqueta «No
  vence». Se reutiliza el valor `sin_fecha` para aprovechar la clase CSS `etiqueta--sin_fecha`, que ya
  existe.

### `ConsultaBomberil` (registro y freno)

Campos: `documento` (20, `db_index`), `ip` (`GenericIPAddressField`, opcional), `momento` (`db_index`),
`resultados` (`PositiveSmallIntegerField`) y `trampa` (`bool`). Índice adicional `["ip", "momento"]`.

- `excedido(ip)`: consultas de esa IP desde `now - BOMBERIL_VENTANA_MINUTOS` ≥ `BOMBERIL_MAX_CONSULTAS`.
  Sin IP no se limita, igual que hoy en el login.
- `registrar(documento, ip, resultados, trampa=False)`: crea el registro y purga los de más de
  `BOMBERIL_RETENCION_DIAS` (limpieza oportunista, como `IntentoFallido`).

### `DescargaBomberil`

`certificado` (FK, `CASCADE`, `related_name="descargas"`), `momento`, `ip`, `navegador` (250).
No hay usuario: el público es anónimo.

---

## 6. Sesión de consulta (`bomberil/utils.py`)

```python
CLAVE = "bomberil"

def guardar_consulta(request, ids, consultado):
    request.session[CLAVE] = {
        "ids": list(ids),
        "consultado": consultado,   # solo para el mensaje de «sin resultados»
        "vence": int(time.time()) + settings.BOMBERIL_RESULTADOS_MINUTOS * 60,
    }

def leer_consulta(request):     # {ids, consultado} vigente, o None (y la borra si caducó)
def limpiar_consulta(request):  # request.session.pop(CLAVE, None)
```

- La descarga se autoriza por id contra la lista de la sesión. `consultado` solo se muestra de vuelta a
  quien lo escribió.
- La cookie de sesión ya es `HttpOnly`, `SameSite=Lax`, `Secure` en producción y se borra al cerrar el
  navegador (ajustes actuales de `config/settings.py`).
- Cada consulta anónima crea una fila en `django_session`. Se añade `python manage.py clearsessions` al
  arranque del contenedor.

---

## 7. Vistas y URLs

`config/urls.py`: `path("consulta/", include(("bomberil.urls", "bomberil"), namespace="bomberil"))`.

| Método | Ruta | Vista | Respuesta |
|---|---|---|---|
| GET | `/consulta/` | `consultar` | Formulario. |
| POST | `/consulta/` | `consultar` | 302 → resultados · 200 con errores · 429 si superó el límite. |
| GET | `/consulta/resultados/` | `resultados` | Lista o «sin resultados». Sin consulta vigente → 302 a `/consulta/`. `@never_cache`. |
| GET | `/consulta/certificado/<int:pk>/descargar/` | `descargar` | Archivo adjunto o 404. |
| POST | `/consulta/nueva/` | `nueva_consulta` | Borra la consulta → 302 a `/consulta/`. |

### `consultar` (POST), en este orden

```python
ip = obtener_ip(request)
if ConsultaBomberil.excedido(ip):
    return render(..., status=429)                    # aviso + canales, sin buscar

form = ConsultaForm(request.POST)
if not form.is_valid():
    return render(...)                                # no cuenta para el límite

if form.cleaned_data["sitio_web"]:                    # campo trampa
    ConsultaBomberil.registrar("", ip, 0, trampa=True)
    guardar_consulta(request, [], form.cleaned_data["documento"])
    return redirect("bomberil:resultados")

documento = form.cleaned_data["documento"]           # ya normalizado
# ← Punto de extensión PA-2: aquí se exigiría y compararía el segundo dato.
ids = list(CertificadoBomberil.objects.publicados()
           .filter(documento=documento).values_list("pk", flat=True)[:50])
ConsultaBomberil.registrar(documento, ip, len(ids))
guardar_consulta(request, ids, documento)
return redirect("bomberil:resultados")
```

### `resultados`

Lee la sesión y vuelve a consultar con `publicados().filter(pk__in=ids).select_related("tipo")`: si un
certificado se ocultó después de la consulta, desaparece de la lista. El titular se toma del primer
resultado.

### `descargar`

```python
certificado = get_object_or_404(CertificadoBomberil.objects.select_related("tipo"), pk=pk)
# Al construir se endureció: no basta is_staff, hace falta el permiso de ver
# certificados bomberiles (un empleado sin ese permiso recibe 404).
es_personal = request.user.has_perm("bomberil.view_certificadobomberil")
if not es_personal:
    consulta = leer_consulta(request)
    if not consulta or pk not in consulta["ids"] or not certificado.publicado:
        raise Http404       # 404 y no 403, para no confirmar que existe
# abrir → FileNotFoundError/ValueError: log + messages.error + redirect a resultados
# si no es personal: DescargaBomberil.objects.create(...)
# FileResponse(as_attachment=True, filename=nombre_descarga)
#   + Cache-Control: private, no-store + X-Content-Type-Options: nosniff
```

---

## 8. Formularios

### `ConsultaForm`

- `documento`: `CharField(max_length=30)`, etiqueta «Número de documento», ayuda «Escríbalo con o sin
  puntos.», atributos `inputmode="numeric"`, `autocomplete="off"`, `autocapitalize="off"`,
  `spellcheck="false"`. `clean_documento` normaliza y exige de 5 a 20 caracteres.
- `sitio_web`: campo trampa, `required=False`. Va dentro de un contenedor `.campo-trampa` (fuera de
  pantalla) con `aria-hidden="true"`, y el input lleva `tabindex="-1"` y `autocomplete="off"`, para que
  no se pueda enfocar (`aria-hidden` sobre un elemento enfocable incumpliría AA).

### `CertificadoBomberilAdminForm`

- `clean_documento`: normaliza y valida la longitud.
- `__init__`: el selector de `tipo` muestra solo los activos, más el tipo actual si se edita un
  certificado con un tipo ya desactivado.
- `autorizacion_titular` obligatoria si PA-3 se confirma.
- El duplicado lo atrapa la `UniqueConstraint`: el `ModelForm` ejecuta `validate_constraints` y muestra
  `violation_error_message`.

### `validar_firma_archivo`

Compara los primeros bytes con la extensión (`%PDF-`; `\x89PNG\r\n\x1a\n`; `\xFF\xD8\xFF`) y devuelve el
puntero al inicio.

---

## 9. Panel administrativo

El panel agrupa todo bajo **«Certificados bomberiles»**.

- **`CertificadoBomberilAdmin`**
  - `list_display`: titular, documento, curso, fecha (dd/mm/aaaa), estado y «Abrir». Al construir se
    quitaron las columnas «Publicado» y «Descargas»: con el menú lateral y el filtro abiertos, a la tabla
    le quedan unos 630 px a 1280 px y no cabía. Un certificado oculto se ve como «Oculto» en *Estado*, y
    las descargas tienen su propio registro. Con esto la tabla cabe entera a 1366 px; a 1280 px cabe
    plegando el menú lateral.
  - `list_filter`: tipo y publicado, más `date_hierarchy = "fecha_expedicion"`.
  - `search_fields`: `documento`, `nombre_titular` y `numero`. Se sobreescribe `get_search_results` para
    que, además, busque el término normalizado en `documento`.
  - `formfield_overrides`: `FileInput`. **No** el `ClearableFileInput`, que pide `archivo.url` y rompería
    la pantalla (gotcha ya documentado en `certificados/admin.py` y en `CONTEXTO-DESARROLLO.md` §8-bis).
  - `fieldsets`: Titular · Certificado · Archivo (con «Archivo actual» de solo lectura y enlace) ·
    Publicación · Registro.
  - `actions`: «Publicar» y «Ocultar de la consulta».
  - `save_model`: rellena `creado_por` en el alta.
  - `response_add`: con «Guardar y añadir otro», redirige a `add/?tipo=<id>&fecha_expedicion=<aaaa-mm-dd>`.
    El admin de Django ya toma los valores iniciales de la cadena de consulta.
- **`TipoCertificadoAdmin`**: nombre, vigencia, activo y total de certificados.
- **`ConsultaBomberilAdmin` y `DescargaBomberilAdmin`**: sin permiso para añadir ni cambiar, con
  `date_hierarchy` y búsqueda por documento e IP.
- **Permisos:** el administrativo que crea `crear_admin` es superusuario. Las cuentas de personal sin
  superusuario necesitan los permisos de los modelos de `bomberil`. Se documenta y no se automatiza.

---

## 10. Plantillas y textos

### `bomberil/consulta.html`
- Kicker «Certificado bomberil» · `h1` «Consulte su certificado» · lead «Escriba su número de cédula para
  ver y descargar los certificados que le ha expedido el Cuerpo de Bomberos.»
- Campo con `portal/_campo.html`, campo trampa y botón primario ancho «Consultar» con el icono de lupa de
  Lucide. El aviso de datos y la nota de caducidad de los resultados usan `.nota-datos`, la segunda
  regla CSS nueva (texto pequeño atenuado con margen superior; ninguna clase existente lo daba).
- Aviso de datos: «Usamos su número de documento solo para buscar sus certificados.», con enlace a
  `{{ entidad.sitio }}politica-de-datos.html`.
- Tarjeta de ayuda: «¿Representa un establecimiento? Entre con su NIT y contraseña» → `portal:login`, más
  los canales de contacto.

### `bomberil/resultados.html`
- **Con resultados:** `h1` con el nombre del titular · lead «Documento {{ consultado }} · N
  certificado(s)». Lista con `.historial`: etiqueta de estado, curso, «Expedido el … · Nº … · Vence el … /
  No vence · PDF · 120 KB», observaciones y «Descargar».
- **Sin resultados:** `tarjeta--alerta` con el mensaje de CA-2.1 y los canales de contacto.
- En los dos casos: formulario POST «Nueva consulta».

### Plantillas existentes
- `portal/login.html`: tarjeta tras la de acceso: «¿Hizo un curso con nosotros? Consulte su certificado
  bomberil solo con su cédula.», con un botón secundario.
- `base.html`: `meta description` genérica («Portal de descarga de certificados de los Bomberos
  Voluntarios de Restrepo.»).

### `web/certificado-y-ventas.html`
`info-card` nuevo justo después de `#descargar`, con `id="consulta-cedula"`, hecho solo con clases que ya
existen (`info-card`, `btn btn--secondary`), en *tú*: «¿Hiciste un curso con nosotros? Descarga tu
certificado con tu cédula» → `https://certificados.bomberosrestrepo.org/consulta/`. **Sin tocar
`styles.css` ni el `?v=`** (`CONTEXTO-DESARROLLO.md` §7, cache busting). Igual que el enlace actual, no
funciona hasta conectar el subdominio.

---

## 11. Seguridad, configuración y despliegue

| Riesgo | Mitigación |
|---|---|
| Recorrer cédulas para descargar certificados ajenos | Límite por IP, campo trampa y registro de consultas. El segundo dato de PA-2 es la mitigación fuerte. |
| La cédula queda en registros, en el historial o en el `Referer` | PRG y descarga por id (DT-4). |
| Adivinar ids o compartir enlaces | El id tiene que estar en la sesión de quien consultó, durante 15 minutos (DT-3). |
| Acceso directo al archivo | `AlmacenamientoPrivado.url()` lanza excepción; nombres aleatorios fuera de `static`. |
| Archivo malicioso disfrazado | Extensión, firma, adjunto y `nosniff` (DT-8). |
| Datos personales en la caché | `@never_cache` en resultados y `no-store` en la descarga. |
| Falsear la IP | `obtener_ip` ya toma la última entrada de `X-Forwarded-For`. |
| CSRF y clickjacking | Formularios POST con token; `X_FRAME_OPTIONS = "DENY"` ya activo. |
| Crecimiento de tablas | Purga por retención y `clearsessions` en el arranque. |
| Indexación | `robots.txt` del portal ya responde `Disallow: /` y `base.html` lleva `noindex, nofollow`. |

**Ajustes nuevos** (todos opcionales, en `config/settings.py`, leídos del entorno):
`BOMBERIL_MAX_CONSULTAS=20`, `BOMBERIL_VENTANA_MINUTOS=15`, `BOMBERIL_RESULTADOS_MINUTOS=15` y
`BOMBERIL_RETENCION_DIAS=90`.

**Despliegue:** mismo servicio de Railway. La migración corre con el `migrate` del arranque. Los archivos
quedan en `/data/certificados/bomberiles/`, dentro del volumen que ya hay que respaldar.
**Primer uso:** el personal crea los cursos y después carga los certificados.

---

## 12. Variantes según PA-1

Consulta, sesión, descarga, freno, registro y plantillas son **iguales** en las tres opciones. Cambia de
dónde salen los certificados.

### Variante B · El de seguridad humana, consultado por cédula
- No se crean `TipoCertificado` ni `CertificadoBomberil`. La consulta busca en `Certificado` con
  `usuario__documento` y `usuario__is_active=True`, con la misma tolerancia al dígito de verificación del
  NIT que `DocumentoBackend._buscar` (que se extrae a una función reutilizable).
- `Certificado` necesita un campo `publicado` (migración en `certificados`).
- `DescargaCertificado.usuario` hoy es obligatorio: para descargas anónimas hay que hacerlo opcional, o
  registrar en `DescargaBomberil` apuntando a `Certificado`.
- Hay que decidir si se retira el acceso con contraseña o se mantiene como alternativa. Afecta
  `cuentas/admin.py`, `login.html`, `panel.html`, `portal/README.md` y el texto de `#descargar` en `web/`.
- En tasks.md, T-02 y T-03 se reemplazan por una tarea sobre `certificados`.

### Variante C · Ambos en una sola consulta
- Variante A más la búsqueda de B. La sesión guarda dos listas y la descarga recibe el origen en la ruta
  (`/consulta/<origen>/<pk>/descargar/`). Los resultados se agrupan en «Cursos y capacitaciones» y
  «Certificado de seguridad humana».

---

## 13. Carga masiva (P2, si PA-4 la confirma)

- **Dónde:** vista propia del admin en `.../certificadobomberil/carga-masiva/` (vía `get_urls`), con un
  botón en el listado.
- **Formulario:** curso, fecha de expedición, vencimiento (opcional), publicado, confirmación de
  autorización y archivos múltiples. Se usa el patrón de Django 5.2: `MultipleFileInput` con
  `allow_multiple_selected = True` y un `MultipleFileField` que valida cada archivo.
- **Nombres de archivo:** `<documento>_<Nombre Apellido>.pdf` (también vale ` - ` como separador).
- **Todo o nada:** se valida todo el lote (nombre, documento, extensión, firma, tamaño y duplicados en el
  lote y en la base). Si un archivo falla, no se crea ninguno y se muestra una tabla de errores. Si todos
  pasan, se crean dentro de `transaction.atomic()`.
- **Límites:** `DATA_UPLOAD_MAX_NUMBER_FILES` (100 por defecto) y el `--timeout 120` de gunicorn. Un curso
  de 40 PDF de unos 300 KB cabe con margen.

---

## 14. Riesgos

| # | Riesgo | Mitigación |
|---|---|---|
| R-1 | **Choque con la spec 001** (rediseño mobile-first), que cambia los estilos de `web/certificado-y-ventas.html`. | El bloque del sitio (T-08b) es P1 y va al final, cuando el rediseño ya esté en `main`, tocando solo el bloque nuevo. El portal no depende de 001. |
| R-2 | **Ramas distintas.** El portal vive en `portal-certificados`, que no está en `main`. La 001 se trabaja en otra carpeta (`.claude/worktrees/rediseno-mobile-first`), en la rama `rediseno-mobile-first`, que sale de `main`. | Esta spec se implementa en `portal-certificados`. Al traer `main` después del rediseño, `docs/` y `specs/README.md` llegarán también por esa rama: si las copias locales no cambiaron, se borran antes del merge. Integrar con `main` es una decisión aparte, ya listada como urgente en `docs/README.md`. |
| R-3 | Se elige PA-1 = B o C después de empezar. | El usuario decidió arrancar con PA-1 = A antes de la reunión con la entidad. §12 deja medido el cambio: consulta, sesión, descarga, freno y plantillas sirven igual. |
| R-4 | `ClearableFileInput` en el admin rompe la edición (gotcha conocido). | `FileInput`, igual que en `certificados/admin.py`. |
| R-5 | Muchas personas tras una misma IP quedan bloqueadas. | Límite de 20 configurable por entorno; el aviso da los canales de contacto. |
| R-6 | Publicar certificados sin autorización del titular. | PA-3 y la casilla obligatoria. |
| R-7 | El enlace del sitio apunta a un subdominio que todavía no existe. | El mismo caso del enlace actual de `#descargar`, ya documentado como pendiente. |
| R-8 | **El panel `/gestion/` no tiene freno contra intentos repetidos de contraseña** (riesgo R3 de `docs/09-pendientes-y-riesgos.md`; ya existía). Con la 002, quien entre al panel puede abrir todos los certificados de personas sin consultar, así que el impacto crece. | **Resuelto el 7 de diciembre de 2026** a pedido del usuario, como tarea T-15 (commit `64afdf8`): el login del panel usa el mismo contador `IntentoFallido` que el del portal. Siguen pendientes los respaldos de `/data` (T4 de `docs/09`). |

---

## 15. Verificación

- **Automática:** `bomberil/tests.py` con el patrón de `certificados/tests.py` (carpeta temporal con
  `override_settings(CERTIFICADOS_ROOT=...)` y el `PDF_MINIMO` existente).

  | Grupo | Casos | Criterios |
  |---|---|---|
  | Modelo | normalización; vencimiento con vigencia (incluido 31 de enero + 1 mes → 28 o 29 de febrero); «No vence»; reemplazo y eliminación borran el archivo; duplicado rechazado; `archivo.url` lanza excepción; firma falsa rechazada | CA-3.1 a 3.5, CA-5.4 |
  | Panel | alta por POST al admin (archivo en la carpeta privada, `creado_por`); búsqueda con puntos; filtros; publicar y ocultar en lote; «Guardar y añadir otro»; registros de solo lectura; curso inactivo fuera del selector; autorización obligatoria | CA-3.6, 3.7, CA-5.1 a 5.3, 5.6, 5.7, CA-8.3 |
  | Consulta | GET 200 sin sesión; POST con puntos → 302 sin el documento en `Location`; solo publicados y en orden; mismo mensaje para inexistente y oculto; longitud; trampa; la consulta 21 → 429 sin buscar; resultados sin consulta → 302; caducidad; «Nueva consulta»; `no-store` | CA-1.1 a 1.6, CA-2, CA-6.1, 6.4, 6.5 |
  | Descarga | con consulta → 200 adjunto, nombre, cabeceras y registro; sin consulta → 404; id ajeno → 404; ocultado después → 404; personal → 200 sin registro; archivo ausente → mensaje | CA-1.3, CA-5.5, CA-6.2, 6.3, 6.6 |
  | Privacidad | purga por retención; los resultados no muestran teléfono, correo ni dirección | CA-6.5, CA-8.2 |
  | Regresión | suite completa del portal | CE-1 |
  | P2 | lectura de nombres; todo o nada; duplicados; tope de archivos | CA-4 |

- **Rendimiento (CE-5):** script de un solo uso en el *scratchpad* que crea 10 000 certificados
  sintéticos en SQLite local y mide la consulta.
- **Manual (CE-3, CE-4, CE-6):** `check --deploy` y un recorrido en Chrome sin interfaz a 1280 px y
  390 px (método en la memoria del proyecto, con el ajuste de viewport frente a ventana): alta en el
  panel → consulta → resultados → descarga, más el caso sin resultados y el 429. Revisión de teclado y
  foco.

## 16. Documentación al cerrar

| Archivo | Cambio |
|---|---|
| `portal/README.md` | Sección «Certificados bomberiles»: uso del personal, consulta, variables, permisos. Corregir el número de pruebas (hoy dice 25 y son 27, más las nuevas). |
| `docs/04-portal-certificados.md` | La app nueva, sus URLs, modelos y pruebas. La otra sesión ya lo terminó y lo liberó para esta spec. |
| `docs/09-pendientes-y-riesgos.md` | Pendientes de la 002 que queden abiertos (PA-2, PA-3, carga masiva si no se hizo). |
| `CONTEXTO-DESARROLLO.md` | §8-bis (y su número de pruebas, que también dice 25), §6 (ancla `#consulta-cedula`) y §9 (pendientes). |
| `README.md` (raíz) | Una línea sobre la consulta por cédula. |
| `PREGUNTAS-LEGALES-CLIENTE.md` | PA-2, PA-3 y PA-8. Coordinar antes de editar. |
| `web/politica-de-datos.html` | Nueva finalidad: consulta en línea de certificados. Sigue marcada como texto modelo pendiente de revisión legal. |
