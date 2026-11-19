"""Entidad DetalleServicio (tabla `detalle_servicio`): linea de la reserva.

NO TIENE ID PROPIO: se identifica por la pareja (reserva, servicio). Por eso
no tiene repositorio propio creado y se guarda y se lee SIEMPRE junto con su Reserva respectiva
(la Reserva es la "raiz" que agrupa a sus detalles especificos)."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class DetalleServicio:
    servicio_id: int
    cantidad: int
    precio_unitario: Decimal  # precio congelado al momento de reservar
    reserva_id: Optional[int] = None

    @property
    def subtotal(self) -> Decimal:
        """Misma formula que la columna virtual de Oracle."""
        return self.cantidad * self.precio_unitario
