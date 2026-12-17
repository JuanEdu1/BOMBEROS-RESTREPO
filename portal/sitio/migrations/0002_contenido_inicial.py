"""Carga el contenido que hoy tiene la web (spec 003, T331).

Lee `sitio/fixtures/contenido_inicial.json`, sacado de web/*.html por scripts/extraer_contenido.py,
y lo guarda con los modelos históricos. Cada modelo se carga solo si su tabla está vacía: correrla
otra vez, o sobre una base que ya tiene contenido, no cambia nada.

Si más adelante cambia un campo de estos modelos, esta migración debe seguir leyendo el archivo tal
como era: no se regenera el archivo, se agrega otra migración.
"""

import json
from pathlib import Path

from django.db import migrations

ARCHIVO = Path(__file__).resolve().parent.parent / "fixtures" / "contenido_inicial.json"


def cargar(apps, schema_editor):
    filas = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    por_modelo = {}
    for fila in filas:
        por_modelo.setdefault(fila["model"], []).append(fila)
    for etiqueta, lista in por_modelo.items():
        modelo = apps.get_model(etiqueta)
        if modelo.objects.exists():
            continue
        modelo.objects.bulk_create(modelo(pk=f["pk"], **f["fields"]) for f in lista)


class Migration(migrations.Migration):
    dependencies = [("sitio", "0001_inicial")]

    # Al revertir no se borra nada: el contenido pudo haberse editado después.
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
