"""Spec 003: compara la estructura del <body> de la web estática con la que sirve Django.

Complementa a texto_visible.mjs, que compara el texto: aquí se compara, elemento por elemento, la
etiqueta, las clases y los atributos (menos `href` y `action`, que cambian a propósito), y cada SVG
completo. Así salen los cambios que no se leen, como un icono con un <rect> sin tamaño.

Uso (Python con bs4 y lxml; desde la raíz del repositorio):
    python -I scripts/auditoria/estructura_html.py web http://127.0.0.1:8794 <carpeta_salida>

Escribe <pagina>.estatico.txt y <pagina>.django.txt en la carpeta de salida, para compararlos con
`git diff --no-index`. La única diferencia esperada es la ruta de main.js (con hash en Django).
"""

import re
import sys
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")
PAGINAS = ["index", "servicios", "quienes-somos", "certificado-y-ventas", "prevencion", "comunidad",
           "voluntariado", "donaciones", "contacto", "politica-de-datos"]
IGNORAR = {"href", "action"}


def norm(valor):
    if isinstance(valor, list):
        valor = " ".join(valor)
    return re.sub(r"\s+", " ", valor).strip()


def lineas(html):
    sopa = BeautifulSoup(html, "lxml")
    salida = []
    for el in sopa.body.find_all(True):
        if el.find_parent("svg"):
            continue
        if el.name == "svg":
            attrs = " ".join(f"{k}={norm(v)}" for k, v in sorted(el.attrs.items()))
            hijos = re.sub(r"\s+", " ", "".join(str(h) for h in el.children)).strip()
            salida.append(f"svg {attrs} :: {hijos}")
            continue
        attrs = " ".join(f"{k}={norm(v)}" for k, v in sorted(el.attrs.items()) if k not in IGNORAR)
        salida.append(f"{el.name} {attrs}".rstrip())
    return salida


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    web, url, salida = Path(sys.argv[1]), sys.argv[2].rstrip("/"), Path(sys.argv[3])
    salida.mkdir(parents=True, exist_ok=True)
    total = 0
    for pagina in PAGINAS:
        estatico = lineas((web / f"{pagina}.html").read_text(encoding="utf-8"))
        ruta = "/" if pagina == "index" else f"/{pagina}.html"
        django = lineas(urllib.request.urlopen(url + ruta).read().decode("utf-8"))
        (salida / f"{pagina}.estatico.txt").write_text("\n".join(estatico) + "\n", encoding="utf-8")
        (salida / f"{pagina}.django.txt").write_text("\n".join(django) + "\n", encoding="utf-8")
        distintas = sum(1 for a, b in zip(estatico, django) if a != b) + abs(len(estatico) - len(django))
        total += distintas
        print(f"{pagina:22} estático={len(estatico):4} django={len(django):4} líneas distintas={distintas}")
    print("total", total)


if __name__ == "__main__":
    main()
