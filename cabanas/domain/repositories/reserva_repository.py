"""Puerto de salida para Reserva (incluye sus detalles).

Hoy solo se define el contrato; su implementacion y sus casos de uso
llegan junto con la entidad principal al ser una entidad que depende de otros como DetalleServicio."""

from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional

from cabanas.domain.entities import Reserva


class ReservaRepository(ABC):

    @abstractmethod
    def listar(self) -> List[Reserva]:
        ...

    @abstractmethod
    def obtener_por_id(self, reserva_id: int) -> Optional[Reserva]:
        ...

    @abstractmethod
    def existe_cruce(
        self, cabana_id: int, fecha_llegada: date, fecha_salida: date,
        excluir_id: Optional[int] = None,
    ) -> bool:
        """Regla R1: True si la cabana ya tiene una reserva NO cancelada
        cuyas fechas se cruzan con las pedidas."""
        ...

    @abstractmethod
    def registrar(self, reserva: Reserva) -> Reserva:
        """Guarda la reserva con sus detalles, TODO o NADA: si algo falla,
        no se guarda nada."""
        ...

    @abstractmethod
    def cambiar_estado(self, reserva: Reserva, nuevo_estado: str) -> Reserva:
        ...

    @abstractmethod
    def eliminar(self, reserva_id: int) -> bool:
        """Borra la reserva; sus detalles se borran en cascada."""
        ...
