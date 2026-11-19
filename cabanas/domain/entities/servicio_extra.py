"""Entidad ServicioExtra (tabla `servicios_extra`): tinaja, desayuno, leña..."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class ServicioExtra:
    nombre: str
    precio: Decimal  # dinero: siempre Decimal, nunca float
    descripcion: Optional[str] = None
    id: Optional[int] = None
