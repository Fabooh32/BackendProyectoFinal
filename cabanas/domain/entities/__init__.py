"""
DOMINIO (Core Domain) - Entidades
-----------------------------------
Una entidad por archivo, una por cada tabla de la base. Cada una son dataclasses
Puras: no heredan de models.Model, no importan nada de Django y no saben
que existe Oracle ni HTTP. Quien habla con la base es infrastructure/.

Se re-exportan aca para poder escribir:
    from cabanas.domain.entities import Huesped, Cabana, Reserva
    
Dando mayor facilidad de acceso a las entidades desde cualquier lugar del proyecto.
"""

from .huesped import Huesped
from .cabana import Cabana
from .servicio_extra import ServicioExtra
from .detalle_servicio import DetalleServicio
from .reserva import Reserva, ESTADOS_RESERVA, TRANSICIONES, MINIMO_NOCHES
