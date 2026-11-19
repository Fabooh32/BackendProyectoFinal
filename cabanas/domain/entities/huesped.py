"""Entidad Huesped (tabla `huespedes`): la persona que reserva.

El documento es el RUT (chilenos) o el pasaporte (extranjeros) y no se repite."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Huesped:
    documento: str
    nombre: str
    email: str
    pais: str
    telefono: Optional[str] = None
    id: Optional[int] = None
    fecha_registro: Optional[datetime] = None  # la asigna la base al crear
