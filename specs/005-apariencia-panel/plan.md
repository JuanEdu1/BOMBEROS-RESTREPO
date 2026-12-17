# 005 · Apariencia del panel administrativo — Plan

| | |
|---|---|
| **Spec** | [spec.md](spec.md) · **Tareas** [tasks.md](tasks.md) |
| **Rama** | `portal-certificados` |

## Decisiones

| # | Decisión | Por qué | Spec |
|---|---|---|---|
| **D1** | Tema propio (plantillas + una hoja de estilos), **sin paquete de temas**. | jazzmin y unfold reemplazan las plantillas del admin y piden cambiar las clases `ModelAdmin`; chocarían con las plantillas que ya hay (aviso de solicitudes, botones de la solicitud) y con el formulario de entrada con freno. Un tema propio no añade dependencias y deja todo bajo control. | §3, §5 |
| **D2** | Las variables de Django se mapean a tokens propios (`--br-*`), con la misma estructura de temas que Django (claro, automático, oscuro). | Los selectores tienen la misma especificidad que los de `base.css` y `dark_mode.css` y la hoja carga después, así que ganan sin `!important`. Cambiar de tema cambia solo los tokens. | HU-1, §5 |
| **D3** | Se apaga la columna de navegación de Django (`enable_nav_sidebar = False`) y se pone una barra de secciones bajo la cabecera, armada con `available_apps`. | Devuelve unos 300 px a las tablas (HU-4, CE-3). Cada sección es un menú desplegable (`<details>`), accesible con teclado sin JS; un script corto cierra el abierto con Escape o al hacer clic fuera. | HU-3, HU-4 |
| **D4** | Cifras de la portada con una etiqueta de plantilla (`cuentas/templatetags/panel.py`) que revisa `has_perm` por cada cifra. | La portada debe ocultar lo que el usuario no puede ver (HU-2). `cuentas` ya es dueña del acceso al panel (formulario con freno). | HU-2, CE-2 |
| **D5** | Letras del sitio: Archivo (títulos, con el eje de ancho expandido) e Inter (texto). | Misma identidad que el sitio y el portal. | §1 |
| **D6** | Firma visual: una franja diagonal roja y dorada bajo la cabecera, como las franjas reflectivas de las máquinas de bomberos. Se usa solo ahí y en la entrada. | Da identidad sin recargar las pantallas de trabajo. | §2 |
| **D7** | Los listados se titulan con el nombre de la sección (`change_list.html`). | «Escoja certificado bomberil a modificar» no es como habla la estación. | §1 |
| **D8** | La barra de botones de los formularios queda fija al fondo al bajar (`position: sticky`). | HU-4. | HU-4 |

## Archivos

| Archivo | Cambio |
|---|---|
| `portal/static/panel/css/panel.css` | Nuevo. Tokens, mapeo de variables de Django, cabecera, navegación, portada, entrada, listados, formularios, mensajes, responsive. Reemplaza el `<style>` en línea de `base_site.html`. |
| `portal/static/panel/js/panel.js` | Nuevo. Cierra los menús de la navegación (Escape, clic fuera, uno a la vez) y el botón «Mostrar» de la clave en la entrada. |
| `portal/templates/admin/base_site.html` | Marca con logo, enlaces de usuario en español, navegación por secciones, pie, fuentes y favicon. |
| `portal/templates/admin/login.html` | Nuevo. Entrada en dos paneles (marca y formulario). Mismos nombres de campo y misma acción. |
| `portal/templates/admin/index.html` | Portada nueva: saludo, aviso, cifras, accesos rápidos, secciones y actividad reciente. Conserva el texto del aviso que usan las pruebas. |
| `portal/templates/admin/change_list.html` | Nuevo. Título con el nombre de la sección. |
| `portal/cuentas/templatetags/panel.py` | Nuevo. `resumen_panel`, `accesos_panel` y `saludo_panel`. |
| `portal/config/urls.py` | `enable_nav_sidebar = False`; textos del sitio. |
| `portal/cuentas/tests.py` | Pruebas de la portada (cifras según permisos) y de la entrada. |

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Una actualización de Django cambia clases del admin y algo se descuadra. | Los estilos se apoyan en las variables y en clases estables (`#header`, `.module`, `#result_list`, `.submit-row`); se repite el recorrido de capturas al actualizar Django. |
| Google Fonts no carga. | Las pilas de fuentes caen a `system-ui`; nada depende del tamaño exacto de la letra. |
| Los menús desplegables tapan contenido en el celular. | En pantallas angostas la barra pasa a varias filas y el menú abierto ocupa el ancho disponible. |

## Verificación

1. Suite completa y `makemigrations --check`.
2. Recorrido por CDP con base temporal (entrada, error de clave, portada, listados, alta, solicitud, cuentas,
   cambio de clave) a 1280 px claro y oscuro y a 390 px, comparado con las capturas «antes».
3. Contraste AA calculado sobre los tokens de los dos temas.
