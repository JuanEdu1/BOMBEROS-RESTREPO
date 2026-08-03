"""Crea (o actualiza) la cuenta administrativa a partir del entorno.

Pensado para el arranque en Railway: si no hay variables definidas no hace nada,
así el despliegue no falla ni deja una cuenta con contraseña por defecto.

    python manage.py crear_admin
    python manage.py crear_admin --documento 1122334455 --password "..."
"""

import os

from django.core.management.base import BaseCommand, CommandError

from cuentas.models import Usuario
from cuentas.utils import normalizar_documento


class Command(BaseCommand):
    help = "Crea o actualiza la cuenta administrativa del portal."

    def add_arguments(self, parser):
        parser.add_argument("--documento", default=os.getenv("ADMIN_DOCUMENTO", ""))
        parser.add_argument("--password", default=os.getenv("ADMIN_PASSWORD", ""))
        parser.add_argument("--nombre", default=os.getenv("ADMIN_NOMBRE", "Administración"))

    def handle(self, *args, **opciones):
        documento = normalizar_documento(opciones["documento"])
        password = opciones["password"]

        if not documento or not password:
            self.stdout.write(
                "Sin ADMIN_DOCUMENTO/ADMIN_PASSWORD: no se toca ninguna cuenta."
            )
            return

        if len(password) < 10:
            raise CommandError("La contraseña administrativa debe tener 10+ caracteres.")

        usuario, creado = Usuario.objects.get_or_create(
            documento=documento,
            defaults={
                "tipo_documento": Usuario.TipoDocumento.CC,
                "responsable": opciones["nombre"],
                "establecimiento": opciones["nombre"],
            },
        )
        usuario.is_staff = True
        usuario.is_superuser = True
        usuario.es_administrativo = True
        usuario.is_active = True
        usuario.set_password(password)
        usuario.debe_cambiar_password = False
        usuario.save()

        verbo = "creada" if creado else "actualizada"
        self.stdout.write(
            self.style.SUCCESS(f"Cuenta administrativa {verbo}: {documento}")
        )
