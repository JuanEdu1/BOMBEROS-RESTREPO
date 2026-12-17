# Línea base de la spec 003

Con qué se compara Django antes del corte. Todo se midió en este equipo, con Chrome headless por CDP,
contra la web estática servida con `python -m http.server` y contra Django en modo producción
(`DEBUG=0`, WhiteNoise con manifest, `runserver` local).

## Texto (CE-01, CE-03)

`texto/<página>.txt`: volcado de `scripts/auditoria/texto_visible.mjs` de las 11 páginas de `main`
3cc5977 (16-dic). Para compararlo con Django:

```bash
node scripts/auditoria/texto_visible.mjs http://127.0.0.1:8794 <salida>
git -c core.autocrlf=false diff --no-index specs/003-unificacion-django/linea-base/texto <salida>
```

Diferencias buscadas, y las únicas que salen:

| Dónde | Estática | Django | Por qué |
|---|---|---|---|
| Todas | `/index.html` | `/` | D2 |
| Menú «Accesos» | portal en su subdominio | `/certificados/` y `/gestion/` | D3, T317 |
| Certificado | 2 enlaces a `certificados.bomberosrestrepo.org` | `/certificados/` y `/consulta/` | T317 |
| 404 | estado 200 | estado 404 | T319 |
| Prevención, JSON-LD | 4.ª respuesta con «Sí.» al inicio | igual al texto visible | plan §5 |

## Estructura (CE-01)

`scripts/auditoria/estructura_html.py` compara, elemento por elemento, etiqueta, clases, atributos y
cada SVG. Fase 2: las 10 páginas idénticas salvo la ruta de `main.js` (con hash). Sirvió para
encontrar dos iconos con los `<rect>` sin tamaño, que el texto no mostraba.

## Arnés responsive (CE-02)

`scripts/auditoria/auditoria_responsive.mjs`, 11 páginas × 8 anchos = 88 combinaciones.

| | Estática | Django, Fase 1 | Django, Fase 2 |
|---|---|---|---|
| Desbordes horizontales | 0 | 0 | 0 |
| Barra fija a 320–390 px | 105 px | 105 px | 105 px |
| Alto de página a 360 px | igual en las 11 | igual a la estática | igual a la estática |
| Ventana de detalle (Inicio, Certificado, Servicios) | abre | abre | abre, mismas medidas |

## Rendimiento (CE-04)

`scripts/auditoria/perf.mjs`: 360×800, red «4G lenta» emulada (150 ms, 1,6 Mbps) y CPU ×4. Es una
medición propia, no Lighthouse; entre corridas varía unos 150 ms porque el héroe sale de Cloudinary.

| Página | Estática LCP / CLS | Fase 1 LCP / CLS | Fase 2 LCP / CLS |
|---|---|---|---|
| Inicio | 1576 ms / 0 | 1580 ms / 0,078 | 1728 ms / 0 |
| Certificado y ventas | 1012 ms / 0,014 | — | 612 ms / 0,014 |
| Contacto | 892 ms / 0,035 | — | 584 ms / 0,034 |
| Servicios | 984 ms / 0 | — | 556 ms / 0,006 |

- Django pinta antes (FCP de Inicio 1044 ms contra 1576 en la Fase 1) porque WhiteNoise comprime el
  CSS. En Servicios baja de 83 KB a 27 KB.
- El CLS de 0,078 de la Fase 1 en Inicio fue el cambio de fuente al pintar antes; en la Fase 2 salió 0.
  Hay que mirarlo otra vez en la prueba de Railway (T341).
- El LCP de Inicio lo marca la foto del héroe (Cloudinary, unos 60 KB): está en el límite de CE-04
  (≤ 1,55 s) también en la web estática. La medida que cuenta es la de la prueba en Railway.
