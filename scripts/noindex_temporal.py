# -*- coding: utf-8 -*-
"""Activa o desactiva el noindex temporal de las paginas publicas.

Mientras bomberosrestrepo.org no este comprado, el sitio se sirve en la URL
provisional de Railway pero todas las etiquetas canonical/og:url apuntan al
dominio definitivo. Si Google indexara la URL provisional, al conectar el
dominio quedarian dos versiones compitiendo y habria que redirigir.

Con el noindex puesto, el sitio funciona y se puede compartir con normalidad;
solo se le pide a los buscadores que no lo indexen todavia.

Uso:
    python scripts/noindex_temporal.py estado    # que hay ahora mismo
    python scripts/noindex_temporal.py poner     # antes de tener dominio
    python scripts/noindex_temporal.py quitar    # al conectar el dominio

Al quitarlo, acuerdate tambien de devolver "Allow: /" en web/robots.txt.
"""
import re
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"

MARCA = (
    "  <!-- TEMPORAL: bomberosrestrepo.org aun no esta comprado. Sin esto, Google indexaria\n"
    "       la URL provisional de Railway con un canonical que no resuelve. Retirar al\n"
    "       conectar el dominio: python scripts/noindex_temporal.py quitar -->\n"
    '  <meta name="robots" content="noindex, follow" />\n'
)

# Estas ya tienen su propio noindex permanente y no dependen del dominio
CON_NOINDEX_PROPIO = {"politica-de-datos.html", "404.html"}


def paginas():
    return [p for p in sorted(WEB.glob("*.html")) if p.name not in CON_NOINDEX_PROPIO]


def poner():
    n = 0
    for p in paginas():
        s = p.read_text(encoding="utf-8")
        if 'name="robots"' in s:
            print("%-28s ya tenia una etiqueta robots" % p.name)
            continue
        s2, k = re.subn(r"(\n)(  <title>)", r"\1" + MARCA + r"\2", s, count=1)
        if k:
            p.write_text(s2, encoding="utf-8")
            n += 1
            print("%-28s noindex anadido" % p.name)
        else:
            print("%-28s NO SE PUDO: no se encontro el <title>" % p.name)
    return n


def quitar():
    n = 0
    for p in paginas():
        s = p.read_text(encoding="utf-8")
        s2 = s.replace(MARCA, "")
        if s2 != s:
            p.write_text(s2, encoding="utf-8")
            n += 1
            print("%-28s noindex retirado" % p.name)
        else:
            print("%-28s no tenia el noindex temporal" % p.name)
    return n


def estado():
    con = [p.name for p in paginas() if MARCA in p.read_text(encoding="utf-8")]
    sin = [p.name for p in paginas() if MARCA not in p.read_text(encoding="utf-8")]
    print("Con noindex temporal (%d): %s" % (len(con), ", ".join(con) or "ninguna"))
    print("Sin noindex temporal (%d): %s" % (len(sin), ", ".join(sin) or "ninguna"))
    robots = (WEB / "robots.txt").read_text(encoding="utf-8")
    print("robots.txt: %s" % ("Disallow (bloqueado)" if "Disallow: /" in robots else "Allow (abierto)"))


modo = sys.argv[1] if len(sys.argv) > 1 else ""
if modo == "poner":
    print("Total:", poner())
elif modo == "quitar":
    print("Total:", quitar())
elif modo == "estado":
    estado()
else:
    print(__doc__)
