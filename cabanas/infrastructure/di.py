"""
Contenedor de inyeccion de dependencias, MUY simple. Es el unico
lugar de todo el proyecto que "decide" que implementacion concreta
de cada repositorio se usa. Los casos de uso y los adaptadores de
entrada nunca instancian un DjangoXxxRepository directamente - piden
el repositorio a estas funciones.
"""

from .repositories import (
    DjangoHuespedRepository, DjangoCabanaRepository, DjangoServicioExtraRepository,
    DjangoReservaRepository, DjangoDetalleServicioRepository,
)
from .unidad_trabajo import DjangoUnidadDeTrabajo


def get_huesped_repository():
    return DjangoHuespedRepository()


def get_cabana_repository():
    return DjangoCabanaRepository()


def get_servicio_extra_repository():
    return DjangoServicioExtraRepository()


def get_reserva_repository():
    return DjangoReservaRepository()


def get_detalle_servicio_repository():
    return DjangoDetalleServicioRepository()


def get_unidad_trabajo():
    return DjangoUnidadDeTrabajo()