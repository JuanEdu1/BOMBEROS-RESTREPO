"""Grupo «Editor de contenido» (spec 003, T337, CE-07).

Puede ver y cambiar todo el contenido de la web; agregar y borrar solo donde hay listas (tarjetas,
publicaciones, galerías, consejos y preguntas). La configuración, las páginas y las imágenes
destacadas son filas fijas: se cambian, no se agregan ni se borran. No toca nada del portal de
certificados ni de las cuentas.
"""

from django.contrib.auth.management import create_permissions
from django.db import migrations

GRUPO = "Editor de contenido"
LISTAS = ("tarjeta", "publicacion", "imagengaleria", "consejo", "preguntafrecuente")
FIJAS = ("configuracionsitio", "pagina", "imagendestacada")


def codenames():
    for modelo in LISTAS:
        for accion in ("view", "add", "change", "delete"):
            yield f"{accion}_{modelo}"
    for modelo in FIJAS:
        for accion in ("view", "change"):
            yield f"{accion}_{modelo}"


def crear_grupo(apps, schema_editor):
    # En una base nueva los permisos se crean al final de migrate: aquí se crean antes.
    config = apps.get_app_config("sitio")
    config.models_module = True
    create_permissions(config, apps=apps, verbosity=0)
    config.models_module = None

    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    grupo, _ = Group.objects.get_or_create(name=GRUPO)
    permisos = Permission.objects.filter(content_type__app_label="sitio", codename__in=list(codenames()))
    grupo.permissions.set(permisos)


def borrar_grupo(apps, schema_editor):
    apps.get_model("auth", "Group").objects.filter(name=GRUPO).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("sitio", "0002_contenido_inicial"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [migrations.RunPython(crear_grupo, borrar_grupo)]
