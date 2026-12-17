# Arnés de auditoría responsive

Mide y captura las 11 páginas de `web/` en Chrome headless controlado por CDP (Node 24, `WebSocket`
global, sin dependencias). Nació en la spec `specs/001-rediseno-mobile-first/` y sirve como chequeo
antes de cada despliegue.

| Script | Qué hace |
|---|---|
| `auditoria_responsive.mjs` | 11 páginas × 8 anchos (320, 360, 390, 768, 1024, 1280, 1440, 1920). Mide desborde horizontal, objetivos táctiles < 44 px, texto < 16 px, alto de la barra fija y posición de la CTA. Captura el primer pantallazo (y la página completa en 360/390/768/1440), el menú abierto y la ventana de detalle. Escribe `metrics.json`. |
| `resumen.mjs` | Convierte `metrics.json` en un resumen legible. |
| `perf.mjs` | FCP, LCP y CLS a 360×800 con red "4G lenta" emulada y CPU ×4. Es una medición propia, **no Lighthouse**. |
| `texto_visible.mjs` | Spec 003. Vuelca por página el texto visible, todos los nodos de texto, `id`, enlaces, imágenes, metadatos, formularios y JSON-LD, con el JavaScript de la página apagado. Se comparan dos volcados (web estática y Django) con `git diff --no-index` (CE-01, CE-03). |
| `estructura_html.py` | Spec 003. Compara elemento por elemento la etiqueta, las clases, los atributos y cada SVG del `<body>` de `web/` contra Django. Encuentra lo que no se lee, como un icono roto. Python con `bs4` y `lxml`. |

## Uso

```bash
# 1) Servir el sitio (desde la raíz del repo)
python -m http.server 8765 -d web

# 2) Chrome headless con depuración remota. Escala 1: si no, el viewport de layout queda más
#    ancho que la ventana y la captura recorta el lado derecho.
"C:/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu \
  --hide-scrollbars --force-device-scale-factor=1 --remote-debugging-port=9333 \
  --user-data-dir="<carpeta temporal>" about:blank

# 3) Auditoría y resumen (la salida va FUERA del repo)
node scripts/auditoria/auditoria_responsive.mjs "<carpeta de salida>"
node scripts/auditoria/resumen.mjs "<carpeta de salida>/metrics.json" > "<carpeta de salida>/resumen.txt"

# Solo algunas páginas
ONLY=index,certificado-y-ventas node scripts/auditoria/auditoria_responsive.mjs "<salida>"

# 4) Rendimiento (páginas separadas por coma)
node scripts/auditoria/perf.mjs index,certificado-y-ventas
```

Variables opcionales: `BASE_URL` (por defecto `http://127.0.0.1:8765/`) y `CDP_PORT` (por defecto
`9333`) en `perf.mjs`. `auditoria_responsive.mjs` los recibe como 2.º y 3.er argumento.

## Trampas al leer los resultados

- **Puerto ocupado sin error (Windows).** Windows deja que dos procesos escuchen en el mismo puerto:
  si otro servidor (p. ej. un `manage.py runserver` de otro proyecto) ya está en 8765,
  `http.server` arranca sin quejarse y las peticiones llegan al otro. El arnés audita entonces
  otro sitio (todas las páginas internas salen con el mismo alto: son su 404). Antes de correrlo,
  `netstat -ano | grep ":8765 " | grep LISTEN` debe mostrar un solo proceso; si no, usar otro
  puerto y pasarlo como 2.º argumento (`http://127.0.0.1:8791/`) o en `BASE_URL`.

- El panel del menú móvil cerrado vive fuera de pantalla a propósito (`translateX(100%)`): el arnés lo
  excluye del desborde. No contarlo como fallo.
- El desborde real se ve en `innerWidth` mayor que el ancho emulado (p. ej. 340 a 320 px), no solo en
  `scrollWidth`.
- El arnés desactiva `scroll-behavior: smooth` antes de recorrer la página; sin eso `scrollTo` anima y
  las mediciones del reveal dan falsos negativos.
- El mapa de Google (iframe diferido) sale en blanco en headless: no es un fallo.
- Nada de esto reemplaza la prueba en un teléfono real (hover pegado, flash de tap, zoom de iOS, notch
  y teclado no se reproducen en emulación).

La línea base del 2026-12-06 (antes del rediseño) está en
`specs/001-rediseno-mobile-first/auditoria/linea-base-resumen.txt`.
