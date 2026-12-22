# 006 · Clave dinámica — Tareas

| | |
|---|---|
| **Estado** | **Desplegada el 21 de diciembre de 2026** en el servicio `portal-certificados` (commit `e37c79d`, despliegue `91c49df4`, SUCCESS), con OK del usuario («Dale, haz el commit y despliega la 006»). |
| **Spec** | [spec.md](spec.md) · **Plan** [plan.md](plan.md) |
| **Rama** | `clave-dinamica` |

- Las órdenes se corren desde `portal/` con `DEBUG=1 <python del .venv del checkout principal> manage.py …`.
- Si algo contradice la spec o el plan, se para y se corrige el documento primero.
- Nada se fusiona en `portal-certificados` (que despliega el portal) sin OK del usuario.

## Construcción

- [x] **T600** — Modelo `ClaveDescarga`, campos nuevos en `ConsultaBomberil` y `DescargaBomberil`,
  ajustes en `settings.py` y migración `0003`.
  - Verificación: `makemigrations --check` limpio.
  - Resultado: `0003_clave_descarga`. La huella es HMAC-SHA256 con la cédula dentro.
- [x] **T601** — Consulta pública con cédula y clave (`forms.py`, `views.py`, `utils.py`).
  - Verificación: CA-1.1 a CA-2.5 con pruebas.
- [x] **T602** — Panel: `ClaveDescargaAdmin`, pantalla de la clave generada y botones en la ficha del
  certificado y en la solicitud.
  - Verificación: CA-3.1 a CA-5.3 con pruebas.
- [x] **T603** — Textos: `consulta.html`, `resultados.html`, `portal/login.html`, `web/` (bloque
  `#consulta-cedula` y la política de datos).
  - Verificación: CA-6.1.
- [x] **T604** — Pruebas de la 002 y la 004 adaptadas, y las nuevas (`ClaveDinamica`, `PanelClave`).
  - Verificación: `manage.py test` en verde.
  - Resultado: **136 pruebas en verde** (118 de antes, sin cambios gracias a la ayuda `consultar`,
    más 18 nuevas en `ClaveDinamica` y `PanelClave`).
- [x] **T605** — Recorrido en el navegador: generar la clave en el panel, abrir el enlace de WhatsApp,
  consultar y descargar a 390 px y a 1280 px.
  - Resultado (Chrome real por CDP, base de prueba): la solicitud atendida ofrece «Generar clave y
    avisar por WhatsApp»; el alta llega con la cédula y el WhatsApp; la pantalla muestra la clave y el
    enlace `wa.me/573101234567?text=…` con el mensaje completo; con una clave equivocada sale el aviso
    general; con la correcta, escrita con espacio, salen los resultados, y la descarga da 200,
    `application/pdf`, como adjunto. Sin desborde a 390 px. Se corrigió el contraste del botón
    secundario en el tema oscuro, y el alta solo ofrece «Grabar».

## Salida

- [x] **T610** — Con OK del usuario: fusionar en `portal-certificados` y verificar el despliegue
  (`/salud/` en 200 y una consulta con clave).
  - Resultado: `clave-dinamica` (con `db60c65` de docs fusionado) subida como avance rápido a
    `portal-certificados` (`b677ca0`). Despliegue `91c49df4` en SUCCESS a los 28 s. En la URL
    provisional: `/salud/` 200; `/consulta/` pide la clave; una clave inventada da el aviso general (la
    migración `0003` corrió); `/gestion/bomberil/clavedescarga/` existe y pide sesión; el login muestra
    el texto nuevo. Queda un registro de esa consulta de prueba (documento 99999999), que se purga a
    los 90 días.
- [x] **T611** — Avisar a la sesión de la 003 para que lo traiga a `unificacion-django` y porte los
  textos de `web/`.
  - Resultado: la sesión de la 003 lo anotó en su T350 (posible conflicto en `consulta.html` y portar
    los textos de `#consulta-cedula` y de la política de datos a `sitio/templates/sitio/paginas/`).
- [ ] **T612** — Actualizar `docs/04`, `docs/09` (R22 mitigado, PA-2 de la 002 respondida) y
  `portal/README.md` (cómo generar y mandar la clave).
  - Avance: `portal/README.md` al día (consulta con clave y «Clave de descarga» en el uso diario).
    `docs/04` y `docs/09` quedan a cargo de la sesión de documentación, que trabaja esos archivos.
