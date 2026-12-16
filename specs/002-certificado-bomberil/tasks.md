# 002 · Certificado bomberil por cédula — Tareas

| | |
|---|---|
| **Estado** | Fases 0 a 4 hechas el 6 de diciembre de 2026, con los supuestos del borrador; la documentación (T-11) se cerró el 7, tras traer `main`. El 7 de diciembre también se cerró el freno del panel (T-15) y se preparó la demo del 8 (T-16, guion en [demo.md](demo.md)). Pendientes: confirmar las PA con la entidad, limpiar la demo (T-18), el borrado en lote (T-19) y la fase 5 (P2). |
| **Spec** | [spec.md](spec.md) · **Plan** [plan.md](plan.md) |
| **Rama** | `portal-certificados` |

- Prioridades: **P0** = el núcleo sin el cual la función no sirve · **P1** = mejora clara, no bloquea ·
  **P2** = después.
- Las órdenes se ejecutan desde `portal/` con `DEBUG=1 .venv/Scripts/python.exe manage.py …`
  (Python 3.13, nunca `py`).
- Si al implementar algo contradice la spec o el plan, **se para y se corrige el documento primero**.

```
T-00 → T-01 → T-02 ─┬→ T-03 ─────────────────────┐
                    └→ T-04 → T-05 → T-06 ───────┴→ T-07 → T-08a → T-09 → T-10 → T-11
                                                         T-08b (después de integrar la spec 001)
P2:                                                      T-10 → T-12 → T-13 → T-14
Tras la entrega:                                         T-15 · T-16 → T-17 → T-18 · T-19
```

---

## Fase 0 · Decisiones

- [x] **T-00 · Responder las preguntas abiertas** · P0 · bloqueante
  - **Hecho así:** el usuario pidió construir con todos los supuestos (spec §7, decisión del 6 de
    diciembre). Las preguntas van a una reunión con la entidad. Si cambia alguna, se corrige la spec y
    luego el código.
  - Quién: el usuario. PA-1 es imprescindible; para PA-2 a PA-8 vale el supuesto si no hay respuesta.
  - Archivos: `spec.md` §7 (anotar las respuestas) y cambiar el estado a **Aprobada**.
  - Verificación: si PA-1 ≠ A, reescribir este archivo según `plan.md` §12 antes de seguir.

## Fase 1 · Modelo y panel

- [x] **T-01 · Crear la app y los ajustes** · P0
  - Archivos: `bomberil/__init__.py`, `bomberil/apps.py`, `config/settings.py`, `.env.example`
  - Pasos: `startapp bomberil` (`verbose_name = "Certificados bomberiles"`); registrarla en
    `INSTALLED_APPS`; añadir los cuatro `BOMBERIL_*` con su valor por defecto; documentarlos comentados en
    `.env.example`.
  - Verificación: `manage.py check` limpio y la suite actual sigue pasando.
  - **Resultado:** check limpio; las 27 pruebas previas pasan.

- [x] **T-02 · Modelos, utilidades y migración** · P0
  - Archivos: `bomberil/models.py`, `bomberil/utils.py`, `bomberil/migrations/0001_initial.py`,
    `bomberil/tests.py`
  - Pasos: `sumar_meses` y `validar_firma_archivo`; los cuatro modelos según `plan.md` §5;
    `makemigrations bomberil`, revisando que el `storage` quede como el *callable*
    `almacenamiento_privado` y no como una instancia; pruebas de los grupos «Modelo» y «Privacidad»
    (purga).
  - Verificación: la migración aplica sobre una base limpia y sobre la de desarrollo, y las pruebas pasan.
  - **Resultado:** `storage=certificados.storage.almacenamiento_privado` (el callable); aplica en la base
    de desarrollo y en una limpia; `makemigrations --check` sin cambios.

- [x] **T-03 · Panel administrativo** · P0
  - Archivos: `bomberil/admin.py`, `bomberil/forms.py` (`CertificadoBomberilAdminForm`), `bomberil/tests.py`
  - Pasos: los cuatro admin según `plan.md` §9 (búsqueda normalizada, `FileInput`, acciones,
    `response_add`, registros de solo lectura) y el formulario (documento, cursos activos más el actual,
    autorización según PA-3); pruebas del grupo «Panel».
  - Verificación: un superusuario da de alta, busca, oculta y vuelve a publicar en local, y las pruebas
    pasan.
  - **Resultado:** cubierto por las pruebas del grupo «Panel» y visto en el navegador. Desviación: el
    listado quedó en seis columnas para que quepa (ver `plan.md` §9).

## Fase 2 · Consulta y descarga

- [x] **T-04 · Formulario de consulta y sesión** · P0
  - Archivos: `bomberil/forms.py` (`ConsultaForm`), `bomberil/utils.py`
  - Pasos: `ConsultaForm` con normalización, longitud de 5 a 20 y campo trampa; `guardar_consulta`,
    `leer_consulta` y `limpiar_consulta`; pruebas del formulario y de la caducidad (simulando `time.time`).
  - Verificación: las pruebas pasan.

- [x] **T-05 · Vistas de consulta y resultados** · P0
  - Archivos: `bomberil/views.py`, `bomberil/urls.py`, `config/urls.py`, plantillas provisionales
  - Pasos: `consultar` con el orden exacto de `plan.md` §7 (límite → validación → trampa → búsqueda →
    registro → sesión → 302), `resultados` con `@never_cache` y `nueva_consulta`; `include` bajo
    `consulta/`; pruebas del grupo «Consulta».
  - Verificación: las pruebas pasan, incluidas la del documento ausente en `Location` y la del 429.

- [x] **T-06 · Vista de descarga** · P0
  - Archivos: `bomberil/views.py`, `bomberil/urls.py`, `bomberil/tests.py`
  - Pasos: `descargar` según `plan.md` §7; pruebas del grupo «Descarga», incluido el enlace «Abrir» del
    panel.
  - Verificación: las pruebas pasan.

## Fase 3 · Interfaz y accesos

- [x] **T-07 · Plantillas definitivas** · P0
  - Archivos: `templates/bomberil/consulta.html`, `templates/bomberil/resultados.html`,
    `templates/base.html`, `static/portal/css/portal.css`
  - Pasos: las plantillas según `plan.md` §10, reutilizando `_campo.html`, `.historial`, `.etiqueta` y
    `.tarjeta`; aviso de datos; la única regla CSS nueva, `.campo-trampa`; `meta description` genérica.
  - Verificación: las pruebas de T-05 y T-06 siguen pasando; revisión AA (un solo `h1`, error asociado al
    campo, foco visible, 44 px, estado con texto).
  - **Resultado:** un `h1` por página; `aria-invalid` y `aria-describedby` en el campo; botones de 46 px;
    estado con texto; el campo trampa no recibe el foco con Tab. Se añadió una segunda regla CSS,
    `.nota-datos` (ver `plan.md` §10).

- [x] **T-08a · Accesos dentro del portal** · P0
  - Archivos: `templates/portal/login.html`, `templates/bomberil/consulta.html`
  - Pasos: tarjeta hacia la consulta en el login, y enlace de vuelta desde la consulta.
  - Verificación: los dos enlaces funcionan en local.

- [x] **T-08b · Bloque en el sitio estático** · P1
  - Archivos: `web/certificado-y-ventas.html`
  - Pasos: `info-card` con `id="consulta-cedula"` después de `#descargar`, solo con clases existentes, sin
    tocar `styles.css` ni el `?v=`. **Hacerlo después de integrar la spec 001** (riesgo R-1).
  - Verificación: el sitio se ve igual fuera del bloque nuevo, a 1280 px y a 390 px.
  - **Resultado:** el rediseño (001) ya está en `main` y solo cambió el `?v` de esta página, así que el
    bloque se hizo en `portal-certificados` y se fusionará sin conflicto. Visto a 390 y 1280 px con los
    estilos de esta rama y con los de `main`, sin scroll horizontal y con el botón de 52 px.

## Fase 4 · Operación, verificación y documentación

- [x] **T-09 · Limpieza de sesiones en el arranque** · P1
  - Archivos: `Dockerfile`
  - Pasos: añadir `python manage.py clearsessions &&` al `CMD`, antes de gunicorn. Construir la imagen si
    Docker está disponible; si no, dejarlo anotado.
  - Verificación: el `CMD` arranca en local, o queda anotado que no se pudo probar.
  - **Resultado:** **la imagen no se pudo probar**: Docker está instalado, pero su motor no estaba
    encendido. Se ejecutó la misma secuencia (`migrate && clearsessions && crear_admin`) sobre una
    carpeta de datos vacía, y terminó con código 0.

- [x] **T-10 · Verificación completa** · P0
  - Pasos: `manage.py test` completo; `check --deploy` con variables ficticias; medición de 10 000
    certificados (CE-5); recorrido en Chrome sin interfaz a 1280 px y 390 px (alta → consulta → resultados
    → descarga → nueva consulta, sin resultados, 429) con capturas en el *scratchpad*; cronometrar la
    carga de 30 certificados (CE-4).
  - Verificación: CE-1 a CE-6 cumplidos uno por uno. Lo que no se pudo verificar se anota como tal.
  - **Resultado:**
    - CE-1: 74 pruebas en verde (27 previas y 47 nuevas); cada criterio de las HU-1 a HU-3 y HU-5 a
      HU-8 tiene al menos una prueba, que lo nombra en un comentario.
    - CE-2: pruebas de CA-6.2 y CA-6.3.
    - CE-3: en el navegador, escribir → «Consultar» → «Descargar» (3 acciones), a 390 px.
    - CE-4: **no cronometrado** con una persona. El alta es un solo formulario y «Grabar y añadir otro»
      conserva curso y fecha (probado). Queda por medir con el personal.
    - CE-5: con 10 000 certificados en SQLite, la consulta tarda 25 ms de mediana y 28 ms en el p95
      (POST con sesión); los resultados, 4 ms.
    - CE-6: sin scroll horizontal y con un `h1` en todas las páginas a 390 y 1280 px. Recorrido con
      teclado y freno 429 en la consulta 21.
    - Además, `check --deploy` sin avisos.

- [x] **T-11 · Documentación** · P0 (portal) / P1 (resto)
  - Archivos: los de `plan.md` §16.
  - Pasos: `portal/README.md` es P0. `docs/`, `CONTEXTO-DESARROLLO.md`, `PREGUNTAS-LEGALES-CLIENTE.md` y la
    política de datos son P1, y antes de editarlos hay que comprobar que ninguna otra sesión los esté
    tocando.
  - Verificación: un administrativo nuevo puede cargar un certificado leyendo solo `portal/README.md`.
    Cambiar el estado de la spec a **Hecha** con la conformidad del usuario.
  - **Resultado:**
    - Hecho: `portal/README.md` (uso del personal, cómo funciona, variables, permisos, 74 pruebas),
      `CONTEXTO-DESARROLLO.md` §8-bis, `README.md` raíz, `PREGUNTAS-LEGALES-CLIENTE.md` (nueva
      sección 9; el cierre pasa a ser la 10) y la finalidad nueva en `web/politica-de-datos.html`.
    - El 7 de diciembre de 2026, después de traer `main` a esta rama (merge `a3475e3`, sin conflictos;
      la rama de la 001 y su carpeta de trabajo no tocaban estos archivos): `docs/04-portal-certificados.md`
      (modelos, roles, flujos, URLs, seguridad, variables, pruebas, despliegue, enlace y limitaciones),
      `docs/09-pendientes-y-riesgos.md` (tabla de las PA, T20 y T21, R2 y R3 ampliados, R22 a R24),
      `CONTEXTO-DESARROLLO.md` §6 (anclas `#descargar` y `#consulta-cedula`) y §9, y por coherencia
      `docs/README.md`, `docs/05` (arranque y variables) y `docs/08` (hito 5 y estado). 74 pruebas en
      verde tras la fusión.
    - Sin hacer: la prueba con un administrativo nuevo que cargue un certificado leyendo solo
      `portal/README.md`. Se puede hacer junto con la medición de CE-4.
    - La spec sigue **En curso**: pasa a **Hecha** con la conformidad del usuario y las respuestas de
      la entidad.

## Fase 5 · Carga masiva (P2, solo si PA-4 la confirma)

- [ ] **T-12 · Formulario de carga masiva** · P2
  - Archivos: `bomberil/forms.py`, `bomberil/utils.py`, `bomberil/tests.py`
  - Pasos: `MultipleFileInput`, `MultipleFileField`, `CargaMasivaForm` y la lectura de nombres de archivo;
    pruebas con casos límite (sin separador, documento corto, tildes, ` - `).
  - Verificación: las pruebas pasan.

- [ ] **T-13 · Vista de carga masiva en el panel** · P2
  - Archivos: `bomberil/admin.py`, `templates/admin/bomberil/carga_masiva.html`,
    `templates/admin/bomberil/certificadobomberil/change_list.html`
  - Pasos: `get_urls` con `admin_view` y permiso de alta; validar todo el lote antes de crear;
    `transaction.atomic()`; tabla de errores o resumen; botón en el listado.
  - Verificación: un lote válido crea todos, uno con un error no crea ninguno, y las pruebas pasan.

- [ ] **T-14 · Verificar y documentar la carga masiva** · P2
  - Pasos: recorrido con un lote de 30 PDF de prueba; sección en `portal/README.md` sobre cómo nombrar los
    archivos.
  - Verificación: el personal puede seguir la guía sin ayuda.

## Fase 6 · Después de la entrega (7 de diciembre de 2026)

- [x] **T-15 · Freno de intentos en el login del panel** · P1 · riesgo R-8 del plan (R3 y T5 de `docs/09`)
  - Archivos: `cuentas/forms.py` (`PanelLoginForm`), `cuentas/admin.py` (`admin.site.login_form`),
    `cuentas/utils.py` (`obtener_ip`, que se mudó desde `certificados/views.py`), `bomberil/views.py`,
    `cuentas/tests.py`.
  - Pasos: el login de `/gestion/` usa el mismo contador `IntentoFallido` que el del portal (8 intentos
    en 15 minutos por documento o IP, compartidos entre los dos). Entrar con la clave correcta de una
    cuenta sin permiso de panel cuenta como intento fallido.
  - Verificación: pruebas del bloqueo, del bloqueo por IP, del contador compartido y de la limpieza al
    acertar; recorrido del portal desplegado.
  - **Resultado:** 81 pruebas en verde (7 nuevas). Commit `64afdf8`, desplegado en Railway con éxito.
    El script de verificación pasa 17 de 17 comprobaciones, incluida la entrada al panel. El bloqueo
    no se probó en producción, porque dejaría sin panel 15 minutos a la conexión de la oficina; lo
    cubren las pruebas. Se actualizaron `docs/04`, `08`, `09`, `10`, `docs/README.md` y
    `portal/README.md` (cómo cambiar la contraseña propia y qué hacer si el panel bloquea).

- [x] **T-16 · Preparar la demo para la entidad (8 de diciembre)** · P0 para la demo
  - Archivos: [demo.md](demo.md) y los scripts de [demo/](demo/).
  - Pasos: PDF de muestra con persona ficticia y marca «MUESTRA · SIN VALIDEZ»; dos cursos y dos
    certificados cargados en el portal desplegado (cédula 1.234.567.890); guion, riesgos y limpieza.
  - Verificación: consulta y descarga de punta a punta contra producción.
  - **Resultado:** la cédula de muestra devuelve los dos certificados y las dos descargas son PDF. Lo
    mismo después del redespliegue de `64afdf8`, así que los datos están en el volumen.

- [x] **T-17 · Decidir el límite de consultas para la demo** · P0 para la demo · decide el usuario
  - Pasos: si el público va a probar desde el mismo wifi, subir `BOMBERIL_MAX_CONSULTAS` en Railway (por
    ejemplo a 200) antes de la demo. Reinicia el portal unos 2 minutos.
  - Verificación: la variable queda en Railway y `/salud/` responde 200 tras el reinicio.
  - **Resultado:** el usuario pidió subirlo a 200 el 7 de diciembre de 2026. `BOMBERIL_MAX_CONSULTAS=200`
    quedó en el servicio `portal-certificados`. Hay que devolverlo a 20 en la limpieza (T-18).

- [x] **T-18 · Limpiar la demo** · P0 después de la demo
  - Pasos: los de [demo.md](demo.md#después-de-la-demo). Borrar los certificados uno por uno, luego
    los cursos, y devolver el límite si se subió.
  - Verificación: la cédula de muestra da «No encontramos certificados» y el listado de cursos está
    vacío (o solo tiene los reales).
  - **Resultado:** hecho el 15 de diciembre de 2026, cuando el usuario avisó que la demo había
    terminado. Los dos certificados se borraron uno por uno desde su ficha (así se borra también el PDF)
    y después los dos cursos; en el panel quedan 0 certificados bomberiles y 0 cursos.
    `BOMBERIL_MAX_CONSULTAS` volvió a 20 (despliegue `0a3b4174`, con éxito). La cédula de muestra da
    «No encontramos certificados».

- [ ] **T-19 · El borrado en lote deja el archivo en el disco** · P1 · encontrado al preparar la limpieza y reproducido en local el 7 de diciembre
  - Causa: `CertificadoBomberil.delete()` y `Certificado.delete()` borran el PDF, pero la acción
    «Eliminar … seleccionados» del panel usa `QuerySet.delete()`, que no llama a `delete()` del
    modelo. Lo mismo pasa con el borrado en cascada al eliminar una cuenta de establecimiento. Es un
    dato personal que queda en el volumen después de «borrarlo».
  - Archivos: `bomberil/models.py`, `certificados/models.py` (señal `post_delete`, o `delete_queryset`
    en los admin), pruebas en las dos apps.
  - Verificación: una prueba que borra en lote y comprueba que el archivo ya no existe.

---

## Trazabilidad

| Historia | Tareas | Pruebas (`plan.md` §15) |
|---|---|---|
| HU-1 Consultar y descargar | T-04, T-05, T-06, T-07 | Consulta, Descarga |
| HU-2 Sin resultados | T-04, T-05, T-07 | Consulta |
| HU-3 Publicar uno | T-02, T-03 | Modelo, Panel |
| HU-4 Publicar un curso | T-12, T-13, T-14 | P2 |
| HU-5 Gestionar | T-02, T-03, T-06, T-19 | Modelo, Panel, Descarga |
| HU-6 Abuso | T-02, T-04, T-05, T-06, T-15 | Consulta, Descarga, Privacidad; freno del panel en `cuentas/tests.py` |
| HU-7 Accesos | T-08a, T-08b | Recorrido manual (T-10) |
| HU-8 Datos personales | T-03, T-07, T-11 | Panel, Privacidad |
| RNF y CE | T-01, T-07, T-09, T-10 | Regresión, rendimiento y recorrido manual |
