"""Puerto de salida para DetalleServicio (una linea de una reserva).

La tabla tiene clave primaria compuesta (reserva, servicio): una linea se
identifica por esa pareja, no por un id propio."""

from abc import ABC, abstractmethod
from typing import List, Optional

from cabanas.domain.entities import DetalleServicio


class DetalleServicioRepository(ABC):

    @abstractmethod
    def listar_por_reserva(self, reserva_id: int) -> List[DetalleServicio]:
        ...

    @abstractmethod
    def obtener(self, reserva_id: int, servicio_id: int) -> Optional[DetalleServicio]:
        ...

    @abstractmethod
    def guardar(self, detalle: DetalleServicio) -> DetalleServicio:
        """Crea la linea si la pareja (reserva, servicio) no existe; si existe, la actualiza."""
        ...

    @abstractmethod
    def eliminar(self, reserva_id: int, servicio_id: int) -> bool:
        ...
