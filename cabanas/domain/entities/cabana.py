"""Entidad Cabana (tabla `cabanas`)."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class Cabana:
    codigo: str
    nombre: str
    capacidad: int
    valor_noche: Decimal  # dinero: siempre Decimal, nunca float
    activa: bool = True  # False = fuera de servicio, no se puede reservar
    descripcion: Optional[str] = None
    id: Optional[int] = None

    def admite(self, n_personas: int) -> bool:
        """Regla R2: el numero de personas no supera la capacidad."""
        return n_personas <= self.capacidad

    def costo_estadia(self, noches: int) -> Decimal:
        """Parte del alojamiento en el total de la reserva (regla R3)."""
        return self.valor_noche * noches
