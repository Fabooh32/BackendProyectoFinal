"""Puerto de salida para Reserva (incluye sus detalles).

Contrato que usan los casos de uso de la entidad principal; la
implementacion con Django/Oracle esta en infrastructure/repositories/."""

from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal
from typing import List, Optional

from cabanas.domain.entities import Reserva


class ReservaRepository(ABC):

    @abstractmethod
    def listar(self, estado: Optional[str] = None) -> List[Reserva]:
        """Todas las reservas (con sus detalles); si se da `estado`, solo las de ese estado."""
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
    def actualizar_total(self, reserva_id: int, total: Decimal) -> None:
        """Guarda el nuevo total (se usa al agregar/quitar lineas de servicio)."""
        ...

    @abstractmethod
    def eliminar(self, reserva_id: int) -> bool:
        """Borra la reserva; sus detalles se borran en cascada."""
        ...
