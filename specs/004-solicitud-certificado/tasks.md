# 004 · Solicitud del certificado bomberil — Tareas

| | |
|---|---|
| **Estado** | Terminada y desplegada en Railway el 16 de diciembre de 2026 (P0 y P1). Quedan las P2. |
| **Spec** | [spec.md](spec.md) · **Plan** [plan.md](plan.md) |
| **Rama** | `portal-certificados` |

- Prioridades: **P0** = sin esto no hay solicitud · **P1** = mejora clara · **P2** = después.
- Las órdenes se ejecutan desde `portal/` con `DEBUG=1 .venv/Scripts/python.exe manage.py …`
  (Python 3.13; nunca `py`).
- Nada se despliega sin OK del usuario: un push a `portal-certificados` que toque `portal/` sale a
  producción.

```
T400 → T401 → T402 → T403 → T404 → T405 → T406 → T407 → T408 → T409 → T410
```

---

- [x] **T400 · P0** — Decisiones: PA-1 y PA-2 decididas por el usuario el 15 de diciembre; PA-3 a PA-7
  con supuesto (spec §7).
- [x] **T401 · P0** — Modelo `SolicitudCertificado`, variables de configuración y migración `0002`.
  - Archivos: `bomberil/models.py`, `config/settings.py`, `bomberil/migrations/0002_*.py`.
  - Verificación: `makemigrations --check` limpio; las tablas existentes no cambian.
  - Resultado (16-dic): `0002_solicitud_certificado` solo crea la tabla nueva; `check` sin avisos.
- [x] **T402 · P0** — `SolicitudForm`: documento normalizado, curso u «otro» obligatorio, WhatsApp
  normalizado a formato internacional, autorización obligatoria y campo trampa.
  - Archivos: `bomberil/forms.py`, `bomberil/utils.py`.
  - Verificación: pruebas de cada regla (CA-3.1, CA-3.2, CA-8.1).
- [x] **T403 · P0** — Vistas `solicitar` y `solicitud_enviada`, y rutas: PRG, precarga desde la sesión,
  freno, trampa, duplicado y limpieza.
  - Archivos: `bomberil/views.py`, `bomberil/urls.py`.
  - Verificación: pruebas de CA-1.x, HU-2 y CA-7.x.
- [x] **T404 · P0** — Plantillas y estilos: formulario, confirmación, enlaces en la consulta y en «No
  encontramos», y estilos de `select`, `textarea` y la casilla.
  - Archivos: `templates/bomberil/{solicitud,solicitud_enviada,consulta,resultados}.html`,
    `static/portal/css/portal.css`.
  - Verificación: recorrido a 390 y 1280 px (T409).
- [x] **T405 · P0** — Panel de solicitudes: lista, filtros, búsqueda, ficha con los certificados de la
  cédula, botones «Cargar el certificado» y «Escribir por WhatsApp», y acción «Marcar en proceso».
  - Archivos: `bomberil/admin.py`, `templates/admin/bomberil/solicitudcertificado/change_form.html`.
  - Verificación: pruebas de HU-4 y HU-6.
- [x] **T406 · P0** — Alta del certificado desde la solicitud (`?solicitud=<id>`): datos iniciales y,
  al guardar, solicitud atendida y vuelta a ella.
  - Archivos: `bomberil/admin.py`.
  - Verificación: prueba de HU-5 y CE-3.
- [x] **T407 · P1** — Aviso en la portada del panel con las solicitudes pendientes.
  - Archivos: `templates/admin/index.html`.
  - Verificación: con una pendiente, la portada muestra el aviso con el enlace a la lista filtrada.
- [x] **T408 · P0** — Pruebas completas de la app y del portal.
  - Verificación: CE-1 y CE-4; `manage.py test` en verde.
  - Resultado (16-dic): 31 pruebas nuevas (`WhatsAppSolicitud`, `SolicitudPublica`, `SolicitudPanel`);
    `Ran 112 tests … OK` (17 cuentas, 17 certificados, 78 bomberil).
- [x] **T409 · P0** — Recorrido en Chrome sin interfaz a 390 y 1280 px, con capturas en el
  *scratchpad* (CE-2, RNF-1).
  - Resultado (16-dic): servidor local con datos de prueba; todo en verde a 390 y 1280 px (un `h1`
    por página, sin desplazamiento lateral). Consulta sin resultados → solicitud con la cédula ya
    escrita → errores legibles → confirmación → aviso en el panel → «Cargar el certificado» con los
    datos llenos → solicitud atendida → enlace de WhatsApp con el mensaje correcto.
- [x] **T410 · P0** — Documentación: `portal/README.md`, `docs/04`, `docs/09`, `docs/README.md` y la
  finalidad nueva en `web/politica-de-datos.html` (PA-7).
  - Resultado (16-dic): también `docs/05`, `docs/08`, `portal/.env.example` y el riesgo R25 en
    `docs/09`. La política cambia solo en esta rama; llega al sitio público cuando se una a `main`.
- [x] **T411 · P0** — **Con OK del usuario**: commit, push y despliegue; recorrido contra Railway.
  - Resultado (16-dic): con el OK del usuario, push de `768cc5c` a `portal-certificados`. Despliegue
    `dc8cba53` en SUCCESS; el log muestra `Applying bomberil.0002_solicitud_certificado... OK`.
    Comprobación contra producción, solo lectura (31/31): formulario con la cédula de la consulta y
    todos sus campos, sin caché, enlaces desde la consulta y desde «No encontramos», confirmación sin
    envío que vuelve al formulario, lista de solicitudes en el panel y alta manual bloqueada (403). No se
    envió ninguna solicitud de prueba para no dejar datos falsos en producción.

## P2 · Después

- [ ] **T420** — Que la persona consulte el estado de su solicitud con su cédula.
- [ ] **T421** — Aviso automático por correo o por WhatsApp Business, si la entidad lo pide.

## Trazabilidad

| Historia | Tareas |
|---|---|
| HU-1 Pedir | T401, T402, T403, T404 |
| HU-2 Desde la consulta | T403, T404 |
| HU-3 Errores | T402, T404 |
| HU-4 Ver en el panel | T405, T407 |
| HU-5 Cargar desde la solicitud | T406 |
| HU-6 WhatsApp | T405 |
| HU-7 Abuso | T401, T403 |
| HU-8 Datos personales | T401, T402, T410 |
