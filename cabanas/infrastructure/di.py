"""
Contenedor de inyeccion de dependencias; Es el UNICO
lugar de todo el proyecto que DECIDE que implementacion concreta
de cada repositorio se usa. Los casos de uso y los adaptadores de
entrada nunca instancian un DjangoXxxRepository directamente - piden
el repositorio a estas funciones solo para que se les inyecte la implementacion concreta que se usara.
"""

from .repositories import (
    DjangoHuespedRepository, DjangoCabanaRepository, DjangoServicioExtraRepository,
)


def get_huesped_repository():
    return DjangoHuespedRepository()


def get_cabana_repository():
    return DjangoCabanaRepository()


def get_servicio_extra_repository():
    return DjangoServicioExtraRepository()
