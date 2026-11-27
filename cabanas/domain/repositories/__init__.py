"""
PUERTOS (Ports) de salida
---------------------------
Un contrato (interfaz abstracta) por tabla. El dominio y los casos de
uso dependen de ESTAS interfaces, nunca de Django ORM directamente
(principio de inversion de dependencias). Las implementaciones viven
en infrastructure/repositories/ (adaptadores secundarios).

DetalleServicio no tiene puerto propio: sus lineas se guardan y se leen
siempre junto con su Reserva.
"""

from .huesped_repository import HuespedRepository
from .cabana_repository import CabanaRepository
from .servicio_extra_repository import ServicioExtraRepository
from .reserva_repository import ReservaRepository
from .detalle_servicio_repository import DetalleServicioRepository
from .unidad_trabajo import UnidadDeTrabajo