# Investigación: skills de agente para el rediseño mobile-first

Fecha: 2026-12-06 (presentación al cliente: 2026-12-07)
Alcance: sitio estático `web/` (HTML/CSS/JS puro, sin framework ni build), un solo `web/assets/css/styles.css` y `web/assets/js/main.js`.
No se instaló nada. Cifras tomadas el 2026-12-06 de la CLI `npx skills find` (API de skills.sh), de las páginas de skills.sh y de la API de GitHub.

## Recomendación final

1. **No hace falta instalar nada para mañana.** La mejor combinación ya está instalada: `mobile-native` (emilkowalski) como checklist del celular (hover pegado, flash al tocar, `100svh`/`dvh`, inputs de 16px, safe areas, `touch-action`) y `responsive-design` (wshobson) para el layout mobile-first, los breakpoints y la tipografía fluida con `clamp()`. Ambas son CSS puro.
2. **El único externo que vale la pena instalar es `vercel-labs/agent-skills@web-design-guidelines`** (951K instalaciones, 35.6K estrellas, 3 auditorías en verde). Es una auditoría ligera de solo lectura: un SKILL.md y unas 100 reglas que salen en formato `archivo:línea`. Sirve para la pasada final antes de mostrar el sitio. Se ignoran las pocas reglas propias de React (hydration, `useState`, nuqs).
3. `ui-ux-pro-max` sirve solo como consulta (`--domain ux`, sección 5 "Layout & Responsive" y sección 2 "Touch"). No se usa su `--stack`, porque solo trae `html-tailwind` y no CSS puro. No conviene usar `frontend-design` ni `apple-design` a un día de la presentación: la primera empuja a reinventar la estética y la segunda trata de gestos y animaciones con resortes.
4. `pbakaus/impeccable` (comandos `adapt`, `audit` y `polish`) es el externo más completo, pero es pesado (pide PRODUCT.md/DESIGN.md y descarga un binario) y tiene **Snyk: Fail**. Queda para después de la presentación, no para hoy.

## Línea base local (skills ya instaladas)

Ubicación: `C:\Users\ardil\.claude\skills\`. `responsive-design`, `mobile-native`, `ui-ux-pro-max` y `frontend-design` son enlaces simbólicos a `C:\Users\ardil\.agents\skills\` (gestionadas por la CLI `skills`, ver `C:\Users\ardil\.agents\.skill-lock.json`). `apple-design` es una carpeta real con un solo `SKILL.md`. Las cinco existen.

| Skill | Fuente (lock file) | Estructura | Qué cubre de verdad | ¿Sirve para HTML/CSS puro? |
|---|---|---|---|---|
| `responsive-design` | wshobson/agents | SKILL.md corto (44 líneas) y 4 referencias (unas 2,170 líneas): `breakpoint-strategies.md`, `fluid-layouts.md`, `container-queries.md`, `details.md` | Mobile-first con `min-width`, breakpoints según el contenido, escalas fluidas con `clamp()` para tipografía y espaciado, grid con `auto-fit`, container queries, imágenes responsive, tablas, navegación adaptable, unidades de viewport, `@supports` y preferencias del usuario | Sí. Casi todo son bloques `css` (48). Unos 7 ejemplos en TSX y algunas menciones a Tailwind, que se pueden ignorar |
| `mobile-native` | emilkowalski/skills | Un solo SKILL.md (311 líneas) | Arreglos de "se siente web en el celular": `:hover` dentro de `@media (hover:hover) and (pointer:fine)`, `-webkit-tap-highlight-color`, `100svh` (hero) frente a `100dvh` (app), inputs de 16px para que iOS no haga zoom, `touch-action: manipulation`, `:active` como respuesta inmediata, `overscroll-behavior`, `viewport-fit=cover` con `env(safe-area-inset-*)`, `user-select` en controles, carruseles con `scroll-snap`, `theme-color` por esquema, no desactivar el zoom y probar en hardware real. Trae una tabla "Never Ship" | Sí, 100%. CSS y meta tags puros |
| `ui-ux-pro-max` | nextlevelbuilder/ui-ux-pro-max-skill | SKILL.md (214 líneas), `references/quick-reference.md` (119 reglas UX), `pro-rules.md`, datos CSV y `scripts/search.py` (Python) | Inteligencia UX/UI: paletas, tipografías, estilos, 119 guías UX por prioridad (accesibilidad, toques de 44px, rendimiento, layout responsive, tipografía, formularios, navegación) y generador de design system | Parcial. Las guías UX no dependen del stack. Entre las 22 stacks no hay "html/css puro", solo `html-tailwind`, así que `--stack` no aplica a este sitio |
| `frontend-design` | anthropics/skills | Un solo SKILL.md (42 líneas) | Dirección estética "audaz" y distintiva, contra la estética genérica de IA: tipografía con carácter, color, motion y composición | Sí, es agnóstica. Pero no trata de mobile-first ni de responsive, y su filosofía es reinventar la estética |
| `apple-design` | (carpeta local, sin entrada en el lock file; en skills.sh es emilkowalski/skills@apple-design) | Un solo SKILL.md (290 líneas) | Interfaces fluidas al estilo Apple: respuesta en pointer-down, manipulación directa, animaciones interrumpibles, resortes, momentum, rubber-banding, materiales y profundidad, reduced-motion y tipografía (tracking, leading) | Sí, en CSS/JS, pero se centra en gestos y animación. Aporta poco a "que se vea bien en celular" |

Otras skills instaladas y relacionadas, que no aplican aquí: `design-mobile-apps` (diseño de apps con Sleek), `flutter-build-responsive-layout` (Flutter) y `ui-styling` (shadcn/Tailwind).

## Tabla comparativa de candidatos

Instalaciones: CLI `skills find` o la página de skills.sh. Estrellas: API de GitHub, salvo que se indique otra cosa. **Las estrellas son del repo entero, no de la skill** (por ejemplo, awesome-copilot es una colección grande).

| Skill | Fuente | Instalaciones | Estrellas del repo | Auditorías skills.sh (GenTrust / Socket / Snyk) | Qué cubre | ¿HTML/CSS puro? | Solape con lo instalado | Veredicto |
|---|---|---|---|---|---|---|---|---|
| **web-design-guidelines** | vercel-labs/agent-skills | 951.3K (página); 950.6K (CLI) | 35,559 | Pass / Pass / Pass | Auditoría de código UI contra las Web Interface Guidelines de Vercel: accesibilidad, foco, formularios, animación, tipografía, imágenes, rendimiento, touch, safe areas, tema y meta `theme-color`, hover, textos y antipatrones (por ejemplo, `user-scalable=no`). Salida en formato `archivo:línea` | Sí, en su mayoría. Hay 3 reglas de "Hydration Safety" y alguna mención a `useState` o `<Link>` propias de React que se ignoran | Bajo o medio. Repite algunas reglas de touch y safe areas de `mobile-native`, pero añade una auditoría transversal que no está instalada | **Recomendado** (pasada final) |
| impeccable | pbakaus/impeccable | 465.3K (página); 464.1K (CLI) | 123,092 | Pass / **Warn** / **Fail** | Más de 20 comandos: `adapt` (adaptar a mobile web; `reference/adapt.md`, 318 líneas), `audit` (accesibilidad, rendimiento, responsive), `polish`, `critique`, `layout` y `typeset`. Verifica con capturas propias | Sí (`adapt.md` no menciona React ni Tailwind) | Medio o alto con `responsive-design`, `mobile-native` y `ui-ux-pro-max` | Opcional, después de la presentación. Necesita el lanzador `scripts/impeccable context`, que descarga un binario, y PRODUCT.md/DESIGN.md. Tiene Snyk en Fail |
| web-design-reviewer | github/awesome-copilot | 14.8K | 41,893 | Pass / Pass / **Warn** | Ciclo de revisión visual: captura, detecta overflow, alineación, breakpoints y contraste, corrige en el código y vuelve a verificar. Viewports de 375, 768, 1280 y 1920 px. Dice que soporta "Static sites (HTML/CSS/JS)" | Sí | Medio. Se parece al flujo local con Chrome headless que ya usa el proyecto | Opcional. Necesita Playwright MCP u otra automatización de navegador |
| responsiveness-check | jezweb/claude-skills | 2.0K | 1,137 | Pass / Pass / **Warn** | Barrido de anchos: estándar con 8 anchos (320, 375, 768, 1024, 1280, 1440, 1920 y 2560), "sweep" cada 160 px y rango dirigido. Informe de en qué ancho se rompe el layout y touch targets de menos de 44 px | Sí (trabaja sobre el navegador) | Bajo con las skills. Medio con el flujo de capturas local | Opcional. Necesita playwright-cli, Playwright MCP o Chrome MCP. Apenas pasa el umbral de 1K instalaciones |
| web-quality-audit | addyosmani/web-quality-skills | 42.5K | 3,177 | Pass / Pass / Pass | Auditoría de rendimiento, accesibilidad, SEO y buenas prácticas, con Lighthouse si está disponible | Sí | Bajo o medio | Opcional, por rendimiento y SEO. No es de diseño |
| accessibility | addyosmani/web-quality-skills | 78.4K | 3,177 | Pass / Pass / Pass | WCAG 2.2 (POUR), contraste, teclado, foco, formularios, target size | Sí, según la página. No se leyó el SKILL.md | Medio con las reglas de accesibilidad de `ui-ux-pro-max` | Opcional |
| responsive-design (ya instalada) | wshobson/agents | 23.8K | 43,291 | No revisado | Ver la línea base | Sí | (instalada) | **Usar** |
| mobile-native (ya instalada) | emilkowalski/skills | 184.2K | 63,306 | No revisado | Ver la línea base | Sí | (instalada) | **Usar** |
| ui-ux-pro-max (ya instalada) | nextlevelbuilder/ui-ux-pro-max-skill | 494.7K | 159,987 | No revisado | Ver la línea base | Parcial | (instalada) | Solo como consulta |
| frontend-design (ya instalada) | anthropics/skills | 1.2M | 205,189 | No revisado | Ver la línea base | Sí | (instalada) | No usar para esta tarea |
| apple-design (ya instalada) | emilkowalski/skills | 359.8K | 63,306 | No revisado | Ver la línea base | Sí | (instalada) | No usar para esta tarea |
| design-taste-frontend | leonxlnx/taste-skill | 872.4K | 126,454 | No revisado | Rediseño "anti-slop" con estilo figma.com/x.ai, compatible con HTML/CSS estático | Sí | Alto con `frontend-design` | **Descartado**: instala un hook `Stop` que ejecuta `gate.mjs`, necesita Node 22+ y Chrome, y empuja a un rediseño completo. Demasiado invasivo para mañana |
| ui-taste | uizze.sh | 1.2M | Sin repo de GitHub identificable | No revisado | Desconocido | Desconocido | Desconocido | **Descartado**: la fuente no es un repo verificable |
| responsive-design | owl-listener/designer-skills | 3.0K | 3,622 | Pass / Pass / Pass | Teoría (estrategias, rangos de breakpoints, patrones) sin código CSS | Sí, pero sin implementación | Alto con `responsive-design` (wshobson), que es mejor | Descartado |
| mobile-responsiveness | hoodini/ai-agents-skills | 1.4K | 306 | Pass / Pass / Pass | Mobile-first con CSS plano (solo se vio un fragmento) | Sí | Alto | Descartado por solape |
| responsive-patterns | yonatangross/orchestkit | 1.6K | 317 | Pass / Pass / Pass | Container queries y tipografía fluida "para React applications" | No del todo (enfocada en React) | Alto | Descartado |
| responsive-paradigms | dembrandt/dembrandt-skills | 1.2K | 253 (página de skills.sh) | Pass / Pass / Pass | Teoría por contexto (mobile y tablet) | Sin código | Alto | Descartado |
| Frontend Responsive Design Standards | am-will/codex-skills | No mostrado ("–"); 1.2K según la CLI | 1.0K (página de skills.sh) | Pass / Pass / Pass | Normas genéricas: mobile-first, unidades relativas, toques de 44px | Sí | Alto | Descartado por solape |
| tailwindcss-mobile-first | josiahsiegel/claude-plugin-marketplace | 2.2K | 67 | No revisado | Mobile-first con Tailwind | **No** (Tailwind) | — | Descartado |
| ux-css-layout | microsoft/vscode | 110 | No verificado | No revisado | Convenciones CSS internas de VS Code (SplitView, Grid) | No aplica | — | Descartado (se leyó el SKILL.md: es exclusivo de VS Code) |
| mobile-first-website-design | srinitude/skills | 324 | 2 | No revisado | — | — | — | Descartado (menos de 100 estrellas) |
| responsive-craft | kylezantos/responsive-craft | 874 | 85 | No revisado | — | — | — | Descartado (menos de 100 estrellas) |
| design-mobile-apps (ya instalada) | designed-by-ai/skills | 1.9M | 52 | No revisado | Diseño de apps con Sleek | No aplica | — | No aplica. Además, 1.9M instalaciones con 52 estrellas es una discrepancia sospechosa |

## Comandos de instalación de los externos recomendados u opcionales

No se ejecutó ninguno. Hay que correrlos desde el directorio donde se quiera instalar; revisar las opciones de la CLI para elegir global o proyecto.

| Skill | Comando | skills.sh |
|---|---|---|
| web-design-guidelines (**recomendado**) | `npx skills add https://github.com/vercel-labs/agent-skills --skill web-design-guidelines` | https://skills.sh/vercel-labs/agent-skills/web-design-guidelines |
| impeccable (opcional, después de la presentación) | `npx skills add https://github.com/pbakaus/impeccable --skill impeccable` | https://skills.sh/pbakaus/impeccable/impeccable |
| web-design-reviewer (opcional) | `npx skills add https://github.com/github/awesome-copilot --skill web-design-reviewer` | https://skills.sh/github/awesome-copilot/web-design-reviewer |
| responsiveness-check (opcional) | `npx skills add https://github.com/jezweb/claude-skills --skill responsiveness-check` | https://skills.sh/jezweb/claude-skills/responsiveness-check |
| web-quality-audit (opcional) | `npx skills add https://github.com/addyosmani/web-quality-skills --skill web-quality-audit` | https://skills.sh/addyosmani/web-quality-skills/web-quality-audit |

## Cómo aplicarlo a este sitio (notas rápidas para plan.md y tasks.md)

Observaciones de una lectura rápida de `web/assets/css/styles.css` (981 líneas) y de `web/index.html`, para orientar el uso de las skills:

- El CSS **ya es mayoritariamente mobile-first** (`min-width`), pero usa unos **14 breakpoints distintos** (559, 599, 600, 640, 700, 767, 768, 860, 900, 960, 980, 1024, 1279 y 1280 px). `responsive-design` (`references/breakpoint-strategies.md`) y la regla `breakpoint-consistency` de `ui-ux-pro-max` recomiendan una escala corta y consistente. Unificarla reduce los casos raros entre anchos.
- El meta viewport es `width=device-width, initial-scale=1`, sin `viewport-fit=cover`. Según `mobile-native` §7, sin esa opción `env(safe-area-inset-*)` vale 0. Solo importa si hay elementos fijos (header, botón flotante) pegados a los bordes.
- Ya hay `@media (hover: hover)` (4 veces), `dvh` (3 veces) y `clamp()` (10 veces). La checklist "Never Ship" de `mobile-native` sirve para revisar lo que falte: `:hover` fuera de `(hover:hover)`, `100vh` en heroes, inputs de menos de 16px, `-webkit-tap-highlight-color` y `touch-action: manipulation`.
- Para comprobar, se puede usar el flujo local con Chrome headless que ya usa el proyecto (capturas a 360/375, 768 y 1280 px). `web-design-reviewer` y `responsiveness-check` automatizan exactamente eso si se quiere instalar Playwright MCP, pero no es necesario.

## Consultas ejecutadas y resultados

Todas se ejecutaron desde el scratchpad `C:\Users\ardil\AppData\Local\Temp\claude\s\820969312040\scratchpad` con `npx -y skills find "<consulta>"`, stdin cerrado y timeout de 90 a 120 s. Ninguna se colgó ni pidió interacción.

| Consulta | Resultado | Destacados (instalaciones) |
|---|---|---|
| `responsive design` | **Falló: "No skills found"**. La búsqueda con espacio no devuelve nada; se repitió como `responsive` y `responsive-design` | — |
| `responsive` | OK | flutter-build-responsive-layout 49.2K; wshobson responsive-design 23.8K; owl-listener responsive-design 3K; jezweb responsiveness-check 2K; yonatangross responsive-patterns 1.5K; hoodini mobile-responsiveness 1.4K; dembrandt responsive-paradigms 1.2K; am-will 1.2K; aj-geddes responsive-web-design 1.1K; mindrally responsive-design 905; kylezantos responsive-craft 874; secondsky responsive-web-design 742 |
| `responsive-design` | OK | wshobson 23.8K; owl-listener 3K; am-will 1.2K; mindrally 905; akillness 459; patricio0312rev 361; thebushidocollective tailwind-responsive-design 236; el resto con menos de 120 |
| `mobile first` | OK | josiahsiegel tailwindcss-mobile-first 2.2K; aj-geddes mobile-first-design 890; secondsky 640; srinitude 324; ceorkm mobile-app-ui-design 14.9K (apps); el resto con menos de 100 |
| `web design` | OK | **vercel-labs web-design-guidelines 950.6K**; github web-design-reviewer 14.8K; wshobson web-component-design 14.3K; conardli web-design-engineer 10.9K; nexu-io web-design-guidelines 4.4K; tristanmanchester designing-beautiful-websites 2.9K (repo con 4 estrellas) |
| `css layout` | OK | josiahsiegel tailwindcss-advanced-layouts 8.2K; microsoft/vscode ux-css-layout 110; emilkowalski mobile-native 184.2K; ibelick fixing-motion-performance 30.4K; heydamir unslop 8.7K |
| `mobile web` | OK | designed-by-ai design-mobile-apps 1.8M; ui-ux-pro-max 494.7K; mobile-native 184.2K; srinitude mobile-first-website-design 324; el resto no es relevante (Expo, QA, auth) |
| `landing page` | OK | Mayoría de copias de "superpowers/landing-page-design" en muchos repos (35K a 73K cada una, fuentes repetidas y de poca confianza); autonnel landing-page-conversion-audit 155K (conversión, no diseño responsive); mengto landing-page 3.4K |
| `ui ux` | OK | ui-ux-pro-max 494.7K; uxpilot-ai ui-design 255.2K (repo con 210 estrellas); varias copias de ui-ux-pro-max en otros repos |
| `css` | OK | Casi todo Tailwind o animación; vojtaholik good-css 2.3K (415 estrellas); mindrally scss-best-practices 1.8K |
| `frontend design` | OK | anthropics frontend-design 1.2M; leonxlnx design-taste-frontend 871.1K; pbakaus/impeccable frontend-design 53.2K; cline 10.1K |
| `accessibility` | OK | addyosmani accessibility 78.3K; jakubkrehel better-accessibility 44.5K; ibelick fixing-accessibility 25.1K; wshobson accessibility-compliance 16K |
| `design review` | OK | github web-design-reviewer 14.8K; uizze.sh ui-taste 1.2M; emilkowalski emil-design-eng 513.4K y review-animations 364.9K; **pbakaus impeccable 464.1K** |
| `web interface` | OK | vercel web-design-guidelines; anthropics frontend-design; emilkowalski apple-design 359.8K |
| `mobile` | OK | design-mobile-apps 1.8M; leonxlnx imagegen-frontend-mobile 373.8K; mobile-native 184.2K; wshobson mobile-ios-design y mobile-android-design (nativas) |

## Verificación y límites de los datos

- **Leaderboard** (https://skills.sh/): revisado. Entre los relevantes aparecen frontend-design (#16, 1.2M), ui-taste (#17, 1.2M), web-design-guidelines (#58, 951.3K) y design-taste-frontend (#84, 872.4K).
- **SKILL.md leídos** del candidato o de su referencia: vercel web-design-guidelines (SKILL.md y `references/command.md`), github web-design-reviewer, jezweb responsiveness-check, pbakaus impeccable (SKILL.md y `reference/adapt.md`), emilkowalski emil-design-eng (solo el encabezado), leonxlnx taste-skill, addyosmani web-quality-audit y microsoft/vscode ux-css-layout. Para el resto se usó el resumen de la página de skills.sh.
- **Estrellas no verificadas**: la API de GitHub dejó de responder por límite de peticiones (60/h sin autenticación; `gh` no está autenticado). Las de dembrandt (253) y am-will (1.0K) salen de la página de skills.sh. Las de **mindrally/skills** y **microsoft/vscode** quedaron sin verificar.
- **Instalaciones no verificadas**: las de am-will "Frontend Responsive Design Standards" aparecen como "–" en su página, aunque la CLI dice 1.2K.
- **Auditorías de seguridad** de las skills ya instaladas: no se revisaron en skills.sh.
- La CLI y las páginas difieren un poco porque se consultaron en momentos distintos (por ejemplo, 950.6K frente a 951.3K). Las diferencias no cambian ninguna conclusión.
- Algunas cifras de instalaciones parecen infladas o poco fiables frente a las estrellas: design-mobile-apps (1.9M con 52 estrellas), ui-taste (1.2M sin repo) y las copias de "superpowers/landing-page-design". No se tomaron como señal de calidad.
