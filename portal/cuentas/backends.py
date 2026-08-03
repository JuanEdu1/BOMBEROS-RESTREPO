"""Autenticación por documento (NIT o cédula) en vez de nombre de usuario."""

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

from .utils import normalizar_documento, sin_digito_verificacion


class DocumentoBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        documento = normalizar_documento(username or kwargs.get("documento"))
        Usuario = get_user_model()

        if not documento or password is None:
            return None

        usuario = self._buscar(Usuario, documento)
        if usuario is None:
            # Se calcula un hash igual que si existiera, para que un documento
            # inexistente no se delate por responder más rápido.
            Usuario().set_password(password)
            return None

        if usuario.check_password(password) and self.user_can_authenticate(usuario):
            return usuario
        return None

    def _buscar(self, Usuario, documento):
        """Busca la cuenta tolerando el dígito de verificación del NIT.

        Da igual si la cuenta se grabó como 8220065548 y la persona escribe
        822006554 (o al revés). Solo se acepta la coincidencia aproximada
        cuando es inequívoca: si hay dos candidatas, no se adivina.
        """
        try:
            return Usuario.objects.get(documento=documento)
        except Usuario.DoesNotExist:
            pass

        base = sin_digito_verificacion(documento)
        if base:
            # Escribió el NIT con DV y está guardado sin él.
            candidatos = list(Usuario.objects.filter(documento=base)[:2])
        elif documento.isdigit() and len(documento) == 9:
            # Escribió el NIT sin DV y está guardado con él.
            candidatos = [
                u
                for u in Usuario.objects.filter(documento__startswith=documento)[:5]
                if len(u.documento) == 10 and u.documento.isdigit()
            ]
        else:
            candidatos = []

        return candidatos[0] if len(candidatos) == 1 else None
