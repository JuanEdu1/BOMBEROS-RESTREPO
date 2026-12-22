# 10 · Gotchas técnicos

> Corte: 6 de diciembre de 2026. Trampas que ya costaron tiempo y **están resueltas**. Antes de tocar el
> código relacionado, leer la entrada. Cada una se verificó contra el código actual; donde aplica se
> indica archivo y línea.

Formato: **Síntoma** · **Causa** · **Regla** · **Dónde**.

---

## Menú móvil y capas

### 1. La topbar debe usar `--z-overlay`, no `--z-sticky`

- **Síntoma:** en móvil el menú se abría pero no navegaba; los toques cerraban el menú y las líneas
  119/123 quedaban tapadas.
- **Causa:** `.topbar` con `z-index: 20` crea un contexto de apilamiento. El panel `.nav__menu`
  (z 40, dentro de la topbar) quedaba por debajo del `.nav__scrim` (z 39, hermano en la raíz del body),
  que interceptaba los toques.
- **Regla:** `.topbar { z-index: var(--z-overlay); }`. El scrim usa `calc(var(--z-overlay) - 1)`.
- **Dónde:** `web/assets/css/styles.css` línea 147 (y el comentario de las líneas 144–146). Corregido en
  el commit `0488155`.

### 2. Nada de `backdrop-filter`, `filter` ni `transform` en `.site-header` o `.topbar`

- **Síntoma:** el panel móvil (`position: fixed`) queda recortado o posicionado respecto a la cabecera
  en lugar de la ventana.
- **Causa:** esas propiedades convierten al elemento en bloque contenedor de sus descendientes `fixed`.
- **Regla:** no añadirlas a esos dos elementos ni a sus ancestros. (Los `backdrop-filter` de
  `.btn--ghost-light` y del distintivo del hero no afectan porque no envuelven al menú.)
- **Dónde:** comentario en `styles.css` líneas 175–176.

### 3. El punto de corte del menú está duplicado en CSS y JS

- **Síntoma:** si se cambia en un solo sitio, entre los dos valores el menú se comporta mal (trampa de
  foco, bloqueo de scroll o panel visible en escritorio).
- **Regla actual (7-dic-2026):** no hay punto de corte. El menú es hamburguesa en todos los anchos:
  `MOBILE_NAV = 'all'` en `web/assets/js/main.js` y el bloque del panel de `styles.css` sin media
  query. Si vuelve un menú horizontal, la media query va en los dos sitios a la vez.
- **Historia:** el commit `c6a94db` lo subió a 1080 px, el `0488155` a 1280 px (7 ítems + CTA no caben
  antes dentro de 1140 px) y la spec 001 (T050) lo dejó en hamburguesa siempre, a pedido del usuario.

### 4. El panel móvil cerrado no debe recibir foco

- **Regla:** el panel cerrado lleva `visibility: hidden` con la transición de `visibility` diferida
  (para que la animación de salida se vea). El botón hamburguesa se oculta al abrir: cerrar es tarea del
  botón X del panel, que sí está dentro de la trampa de foco.
- **Dónde:** `styles.css` líneas 243–265; `main.js`, bloque `menu`.

### 5. Las líneas de emergencia también van dentro del panel móvil

- **Causa:** con el menú abierto, el panel cubre la barra superior.
- **Regla:** mantener `.nav__emergency` con 119 y 123 en las 10 páginas. En un sitio de bomberos el 119
  no puede quedar inalcanzable.

---

## JavaScript

### 6. `.js .reveal { opacity: 0 }` puede dejar la página en blanco

- **Síntoma:** si `main.js` falla antes de llegar al bloque de aparición, todo el contenido con
  `.reveal` queda invisible.
- **Regla:** cada bloque de `main.js` va dentro de `run(nombre, fn)`, que captura el error y lo registra
  en consola. Sin JS (o sin la clase `.js`) el contenido es visible.
- **Dónde:** `styles.css` línea 695; `main.js` líneas 14–18.

### 7. Los contadores escriben el `0` solo al arrancar la animación

- **Síntoma:** el visitante veía «0 años de servicio» si el `IntersectionObserver` no llegaba a disparar.
- **Regla:** el HTML trae la cifra real; el `0` se escribe dentro de `animateCount`, nunca al registrar
  el contador.
- **Dónde:** `main.js` líneas 174–176.

### 8. `window.open(url, '_blank', 'noopener')` devuelve `null` siempre

- **Síntoma:** al enviar un formulario se abría WhatsApp **y además** la pestaña del sitio navegaba a
  WhatsApp; el visitante perdía la web y no veía la confirmación.
- **Causa:** por especificación, con el token `noopener` `window.open` devuelve `null` aunque la ventana
  se abra. El código lo interpretaba como «pop-up bloqueado».
- **Regla:** llamar `window.open(url, '_blank')` y anular el opener a mano (`win.opener = null`). El
  respaldo de navegar en la misma pestaña queda para cuando `win` es `null` de verdad.
- **Dónde:** `main.js` líneas 332–342. Corregido en el commit `1d996d2`.

### 9. No sustituir `window.open` por un doble en las pruebas

- **Causa:** el doble devuelve un objeto y ejercita una rama que en un navegador real no se toma; así
  pasó desapercibido el gotcha 8.
- **Regla:** dejar que el navegador ejecute `window.open` e interceptar solo `location.href`.

### 10. El scrollspy no aplica

- Los enlaces del menú apuntan a páginas, no a anclas: un resaltado por scroll no tiene sentido. Se
  retiró en `0488155`. La página activa se marca con `aria-current="page"` en el HTML.

### 11. La ventana de detalle de los tiles **clona** el contenido

- **Regla:** `.tile__detail` se clona dentro del `<dialog>`; moverlo dejaría el tile vacío tras el primer
  clic y sacaría el texto del documento para los buscadores. El CSS (no el JS) oculta `.tile__detail`
  solo bajo `.js:not(.no-dialog)`; sin soporte de `<dialog>` se ve en línea.
- **Dónde:** `main.js` bloque `tiles`; `styles.css` línea 861.

---

## CSS

### 12. El reset `* { margin: 0 }` descentra los `<dialog>`

- **Síntoma:** la ventana de detalle aparecía en la esquina superior izquierda.
- **Regla:** `.modal { margin: auto; }` restaura el centrado del navegador.
- **Dónde:** `styles.css` líneas 864–869.

### 13. Viñetas en `display: flex` rompen las frases

- **Síntoma:** cada `<strong>` o `<sub>` de un ítem de lista se convertía en un elemento suelto y la frase
  se descuadraba.
- **Regla:** las viñetas propias usan `position: relative` + `::before` absoluto, no flex
  (`.modal-points li`, `styles.css` líneas 916–917).

### 14. Grids con `minmax(0, 1fr)`, no `1fr`

- **Causa:** `1fr` tiene mínimo automático; una palabra larga desborda la columna y crea scroll lateral.
- **Dónde:** comentario en `styles.css` línea 425 y todos los grids.

### 15. `.framed` necesita su propio contexto de apilamiento

- **Síntoma:** el marco decorativo (`::before` con `z-index: -1`) desaparecía detrás del fondo de la
  sección en escritorio.
- **Regla:** `.framed { position: relative; z-index: 0; }` (línea 509).

### 16. Los `transform` de hover van dentro de `@media (hover: hover)`

- **Causa:** en pantallas táctiles el estado hover se queda «pegado» tras tocar.
- **Regla:** las elevaciones de tarjetas, tiles y galería solo en dispositivos con hover; el foco con
  teclado replica el efecto con `:focus-visible` o `:focus-within`.

### 17. Botones `nowrap` que se salen en móvil

- **Síntoma:** por debajo de unos 350 px, el botón del pie de servicios se salía de la pantalla y, como
  `body` tiene `overflow-x: hidden`, el texto sobrante quedaba inalcanzable.
- **Regla:** en ≤599 px esos botones van a ancho completo con `white-space: normal`
  (`styles.css` líneas 946–947).

### 18. El preload del hero debe replicar el `srcset`

- **Síntoma:** la imagen del hero se descargaba dos veces.
- **Regla:** `imagesrcset` e `imagesizes` del `<link rel="preload">` iguales al `srcset` y `sizes` del
  `<img>` (`index.html` líneas 44–51).

---

## Caché y despliegue del sitio

### 19. Subir `?v=N` al tocar CSS o JS

- **Causa:** Caddy cachea los assets 24 h (`Cache-Control: public, max-age=86400`).
- **Regla:** al cambiar `styles.css` o `main.js`, subir `N` en todas las páginas (hoy `v=3`). El
  portal no tiene este problema: WhiteNoise versiona los estáticos con hash.

### 20. `handle_errors` de Caddy no hereda las cabeceras

- **Síntoma:** la 404 salía sin `nosniff`, sin HSTS y anunciando `Server: Caddy`.
- **Regla:** las cabeceras van en el snippet `(cabeceras-seguridad)` importado en el bloque principal
  **y** dentro de `handle_errors` (`Caddyfile` líneas 11–20, 27 y 39).

### 21. La 404 usa rutas absolutas

- **Causa:** se sirve en cualquier URL inexistente, incluidas rutas anidadas (`/a/b/c`); con rutas
  relativas no cargaría el CSS.
- **Regla:** en `404.html`, `/assets/...` y enlaces que empiezan por `/`.

### 22. TLS lo termina Railway

- **Regla:** Caddy con `auto_https off`. En el portal, `SECURE_PROXY_SSL_HEADER` (settings línea 209)
  para que Django sepa que la petición original era HTTPS; sin eso entra en bucle de redirección.

### 23. Fin de línea LF en el Dockerfile

- **Causa:** el repo se trabaja en Windows (`core.autocrlf=true`) y el Dockerfile se ejecuta en Linux;
  con CRLF, las continuaciones `\` pueden fallar.
- **Regla:** `.gitattributes` fuerza LF en `Dockerfile` y `*.sh` (solo en la rama
  `portal-certificados`; llega a `main` al fusionar).

### 24. El script de noindex busca un bloque exacto y no toca `robots.txt`

- **Regla:** `noindex_temporal.py quitar` borra el bloque de comentario + meta tal como lo escribió
  `poner`. Si alguien lo edita a mano, `quitar` no lo encuentra: comprobar siempre con `estado` y buscar
  `noindex` en `web/*.html`. `robots.txt` se cambia a mano.

---

## Portal Django

### 25. El widget de archivo del admin debe ser `FileInput`

- **Síntoma:** la pantalla de edición de una cuenta con certificado fallaba.
- **Causa:** el `ClearableFileInput` por defecto pinta «Actualmente: …» y para eso llama a
  `archivo.url`, que `AlmacenamientoPrivado` prohíbe a propósito.
- **Regla:** `formfield_overrides` con `forms.FileInput` (`certificados/admin.py` línea 15). El archivo
  actual se muestra con un enlace a la vista de descarga.

### 26. Nunca usar `{{ certificado.archivo.url }}`

- `AlmacenamientoPrivado.url()` lanza `ValueError` para que un descuido en una plantilla falle en
  desarrollo en lugar de publicar un certificado. Usar `{% url 'portal:descargar' certificado.pk %}`.

### 27. El branding del admin replica la estructura de temas de Django

- **Causa:** redefinir solo `:root` hace que el tema oscuro herede los colores claros y los enlaces navy
  queden ilegibles sobre fondo oscuro.
- **Regla:** definir las variables en `html[data-theme="light"], :root`, en
  `@media (prefers-color-scheme: dark)` para `auto` y en `html[data-theme="dark"]`
  (`templates/admin/base_site.html`).

### 28. `collectstatic` en la imagen con `DEBUG` apagado

- **Causa:** con `DEBUG=1` se usa el almacenamiento simple y no se genera el manifiesto; en producción
  WhiteNoise falla con «Missing staticfiles manifest entry».
- **Regla:** el Dockerfile ejecuta `collectstatic` con `DEBUG` apagado y valores de usar y tirar
  (`portal/Dockerfile` líneas 21–22). En desarrollo, WhiteNoise ni siquiera se carga.

### 29. El healthcheck no se redirige a HTTPS, y su host tiene que estar permitido

- **Causa:** Railway consulta `/salud/` por HTTP interno; un 301 marcaría el despliegue como caído.
- **Regla:** `SECURE_REDIRECT_EXEMPT = [r"^salud/$"]` (settings línea 213). `/salud/` no toca la base de
  datos.
- **Causa (visto en el primer despliegue, 7 de diciembre de 2026):** la petición del healthcheck llega
  con `Host: healthcheck.railway.app`. Si no está en `ALLOWED_HOSTS`, Django responde 400
  (`DisallowedHost`), el healthcheck nunca da 200 y Railway da el despliegue por fallido aunque la
  aplicación haya arrancado bien.
- **Regla:** incluir `healthcheck.railway.app` en la variable `ALLOWED_HOSTS` del servicio.

### 30. El contador de intentos fallidos va en base de datos

- **Causa:** con varios workers de gunicorn, la caché en memoria de cada proceso no compartiría el
  contador.
- **Regla:** modelo `IntentoFallido`, compartido por el login del portal (`EntrarView`) y el del panel
  (`PanelLoginForm`, conectado con `admin.site.login_form`). Si se añade otra puerta de acceso, que
  pase por el mismo contador (ver [09](09-pendientes-y-riesgos.md), R3).

### 31. La IP real es la **última** de `X-Forwarded-For`

- **Causa:** el proxy de Railway añade al final la IP que observa; la primera la puede inventar el
  cliente.
- **Dónde:** `certificados/views.py` línea 22 (`obtener_ip`).

### 32. `fecha_larga` pasa el mes a minúscula

- **Causa:** el catálogo `es_CO` de Django devuelve «Agosto»; en español va en minúscula.
- **Dónde:** `certificados/templatetags/formato.py` línea 19.

### 33. `crear_admin` corre en cada arranque

- **Regla:** si `ADMIN_PASSWORD` sigue definida, reescribe la contraseña del superusuario en cada
  despliegue. Borrarla tras el primero. Exige 10+ caracteres.

### 34. El contenedor del portal corre como root

- **Causa:** el volumen de Railway se monta con dueño root; un usuario sin privilegios no podría escribir
  los certificados.

---

## Herramientas y verificación en este equipo

### 35. Usar `python`, no `py`

- En el equipo de desarrollo (Windows 11), `py` apunta a Python 3.14 con pip roto
  (`AttributeError: module 'logging' has no attribute 'Logger'`). `python` es 3.13.7 y funciona.
  Alternativa: `py -3.13`.

### 36. `Invoke-WebRequest` (PowerShell 5.1) no muestra el cuerpo de los errores

- Un 404 correcto parece vacío. Para comprobar páginas de error usar `curl.exe -i`.

### 37. `$env:PORT` en la misma llamada que arranca Caddy

- En la herramienta de PowerShell el estado no persiste entre llamadas: si `$env:PORT` se define en otra,
  Caddy escucha en 8080 (`{$PORT:8080}`) y las pruebas fallan por conexión, no por configuración.
  Ejemplo: `$env:PORT = "8080"; Start-Process caddy -ArgumentList ...`.

### 38. Al medir desbordes horizontales, excluir `#navMenu`

- El panel móvil cerrado vive fuera de pantalla a propósito (`translateX(100%)`) y aparece como
  desborde falso en cualquier script que compare anchos.

### 39. Medir la aparición al hacer scroll con CDP

- Desactivar antes `scroll-behavior: smooth` (definido en `html`, `styles.css` línea 84); si no,
  `scrollTo` es animado y la prueba da falsos negativos.

### 40. Capturas con Chrome headless: viewport más ancho que la ventana

- Con `--force-device-scale-factor=2` (y a veces por defecto) el viewport de layout es más ancho que
  `--window-size` y la captura recorta el lado derecho (por ejemplo, la X del menú móvil).
- Capturar con una ventana más ancha, con escala 1, o emular el dispositivo por CDP y leer
  `getBoundingClientRect()` para confirmar que el elemento existe antes de tocar el CSS.

### 41. Validar Caddy sin Docker

- `caddy validate --config Caddyfile --adapter caddyfile`, y levantarlo con una copia del Caddyfile donde
  solo cambie `root * /srv` por la ruta local de `web/`. Así se comprueban la 404, el favicon, las
  cabeceras y la caché reales. Ver [05](05-despliegue-y-operacion.md#verificación-local).

### 42. Cloudinary: el *Key Name* no es el cloud name

- En el panel, «Root» es el nombre de la clave, no el cloud name (`dxpt1bcki`). Confundirlos da
  `Invalid cloud_name`.

### 43. `scripts/build_pages.mjs` no se debe ejecutar

- Lee fragmentos de una carpeta temporal de una sesión antigua (ruta absoluta en la línea 11) y contiene
  la dirección, el teléfono y el menú viejos. Las páginas se editan directamente.

## Panel del portal (tema de la spec 005, añadido el 17 de diciembre de 2026)

### 44. La hoja del tema debe cargar después de `responsive.css`

- **Síntoma:** en el celular, reglas del tema que no se aplican o que se aplican a medias.
- **Causa:** el bloque `extrastyle` de Django va **antes** de `responsive.css`; sus `@media` pisan al tema
  con la misma especificidad.
- **Regla:** `panel.css` se enlaza en el bloque `responsive` (`{{ block.super }}` primero). Por eso las
  reglas para celular del tema van en sus propias `@media` al final de `panel.css`: no se heredan de Django.
- **Dónde:** `portal/templates/admin/base_site.html`, `portal/static/panel/css/panel.css` §11.

### 45. La cabecera y la franja se encogen dentro de `#container`

- **Síntoma:** la franja roja y dorada bajo la cabecera no se ve; en el celular los enlaces del usuario se
  salen de la cabecera.
- **Causa:** `#container` es flex en columna con `height: 100%`; sus hijos se encogen.
- **Regla:** `flex-shrink: 0` en `#header`, `.br-franja`, `.br-nav` y `#footer`.

### 46. Bordes y mayúsculas heredados del admin de Django

- `fieldset .fieldset-heading` trae un borde de 1 px con `--header-bg` (navy): se quita en el tema.
- `.submit-row input.default` y, en el celular, `.login .submit-row input` ponen el texto en mayúsculas.
- `body.login` lleva `padding: 0 15px` en el celular y `#changelist .actions` tiene `width: 100%` con
  relleno: sin `box-sizing: border-box` se sale de la tarjeta.
- `select` tiene alto fijo y los `input` no usan `border-box`: con `min-height` y relleno quedan de 58 px.

### 47. El contraste de los bordes de los campos

- El gris de Django (y el `--br-borde-fuerte` del tema) da 1,6:1 sobre blanco; WCAG 1.4.11 pide 3:1 para
  el borde de un control. Los campos usan `--br-borde-campo` (3,06:1 en claro, 3,67:1 en oscuro).

### 48. Navegación del panel

- La columna de Django está apagada (`admin.site.enable_nav_sidebar = False`, `config/urls.py`); la barra
  se arma con `available_apps` en `templates/admin/panel/_navegacion.html`.
- Una app nueva aparece sola, al final; su orden y nombre corto se fijan en `ORDEN_SECCIONES` y
  `NOMBRE_CORTO` de `cuentas/templatetags/panel.py`.
- «Solicitudes» tiene enlace propio: estando en ella no se marca también «Certificados bomberiles»
  (`seccion_actual(app, excluir)`).
