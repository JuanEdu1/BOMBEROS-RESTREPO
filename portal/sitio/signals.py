"""Al guardar o borrar contenido de la web se vacía la caché de páginas (plan D9)."""

from django.core.cache import caches
from django.db.models.signals import post_delete, post_save


def vaciar_paginas(**kwargs):
    caches["paginas"].clear()


def conectar(modelos):
    for modelo in modelos:
        post_save.connect(vaciar_paginas, sender=modelo, dispatch_uid=f"paginas-save-{modelo.__name__}")
        post_delete.connect(vaciar_paginas, sender=modelo, dispatch_uid=f"paginas-delete-{modelo.__name__}")
