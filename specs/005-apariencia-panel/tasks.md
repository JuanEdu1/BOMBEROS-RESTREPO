# 005 · Apariencia del panel administrativo — Tareas

| | |
|---|---|
| **Estado** | Terminada y desplegada en Railway el 17 de diciembre de 2026 (T500–T510). |
| **Spec** | [spec.md](spec.md) · **Plan** [plan.md](plan.md) |
| **Rama** | `portal-certificados` |

- Prioridades: **P0** = sin esto no hay cambio · **P1** = mejora clara · **P2** = después.
- Órdenes desde `portal/` con `DEBUG=1 .venv/Scripts/python.exe manage.py …` (nunca `py`).
- Nada se despliega sin OK del usuario: un push a `portal-certificados` que toque `portal/` sale a producción.

## Fase 0 · Línea base

- [x] **T500 · P0** Capturas «antes» por CDP con base temporal: entrada (claro, oscuro, 390 px, error),
  portada, listados, alta, solicitud, cuentas y cambio de clave.

## Fase 1 · Tema

- [x] **T501 · P0** `panel.css`: tokens claro y oscuro, mapeo de variables de Django, base tipográfica.
- [x] **T502 · P0** Cabecera con logo, enlaces de usuario y franja; navegación por secciones; pie
  (`base_site.html`, `panel.js`, `enable_nav_sidebar = False`).
- [x] **T503 · P0** Entrada nueva (`admin/login.html`).
- [x] **T504 · P0** Portada nueva con cifras y accesos según permisos (`admin/index.html`,
  `cuentas/templatetags/panel.py`).
- [x] **T505 · P1** Listados, filtros, formularios, mensajes, paginación y barra de guardar fija; títulos de
  los listados (`change_list.html`).

## Fase 2 · Pruebas y verificación

- [x] **T506 · P0** Pruebas: cifras según permisos, accesos rápidos según permisos, entrada con logo y
  campos, navegación con la sección actual.
- [x] **T507 · P0** Suite completa + `makemigrations --check`.
  - Resultado: `Ran 118 tests … OK` (112 de antes + 6 nuevas en `cuentas.tests.AparienciaDelPanel`);
    `No changes detected`.
- [x] **T508 · P0** Recorrido «después» (CE-1, CE-3, CE-4) y contraste (CE-6).
  - CE-1: entrada con logo y «Panel de gestión» a 1280 px claro y oscuro y a 390 px; desborde 0.
  - CE-3: a 1280 px cada titular de la muestra ocupa un renglón (celda de 47 px con 26 px de relleno).
  - CE-4: 17 capturas del recorrido (entrada, error, portada, listados, alta, solicitud, cuentas, cambio de
    clave; 1280 claro y oscuro, 390) con desborde 0.
  - CE-6: texto y botones AA en los dos temas (mínimo 4,95:1, texto tenue sobre el fondo claro). Los bordes
    de los campos no llegaban a 3:1 (1,6:1, como los de Django); se añadió `--br-borde-campo` (3,06:1 claro,
    3,67:1 oscuro).
  - Menús: abre, uno a la vez, Escape cierra y devuelve el foco, clic fuera cierra. «Mostrar» alterna
    `password`/`text` y `aria-pressed`; sin JS no aparece.
  - Hallado y corregido en el recorrido: la cabecera y la franja se encogían dentro de `#container`
    (flex en columna con alto 100 %) y la franja desaparecía; en el celular, la búsqueda, la barra de
    acciones y el margen de la entrada se salían de su caja.
- [x] **T509 · P1** Documentación: `portal/README.md`, `docs/04`, `docs/08`, índice de specs.
- [x] **T510 · P0** Con OK del usuario: push a `portal-certificados` y revisión en Railway.
  - El usuario dio el OK el 17 de diciembre de 2026. Commit `46f87b1`; despliegue `1dd07212` en SUCCESS.
  - Revisión en producción (solo lectura, con cierre de sesión al final): la entrada carga `panel.css` y
    `panel.js` con su hash (200); la portada muestra las cuatro cifras reales, el menú y la actividad
    reciente; la lista de solicitudes abre con su título; desborde 0 a 1280 px.
