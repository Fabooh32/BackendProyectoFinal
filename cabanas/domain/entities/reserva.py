"""Entidad Reserva (tabla `reservas`), con sus lineas de DetalleServicio.

Aca viven las reglas que SOLO dependen de los datos de la propia reserva:
cuantas noches son, cuanto cuesta, a que estado puede pasar y si sus fechas
se cruzan con otras. Las reglas que necesitan consultar la base (por ejemplo
"hay otra reserva en esa cabana") van en los casos de uso."""

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from .detalle_servicio import DetalleServicio

ESTADOS_RESERVA = ("pendiente", "confirmada", "finalizada", "cancelada")

# Regla R3: estadia minima
MINIMO_NOCHES = 2

# A que estado puede pasar una reserva desde cada estado
TRANSICIONES = {
    "pendiente": ("confirmada", "cancelada"),
    "confirmada": ("finalizada", "cancelada"),
    "finalizada": (),
    "cancelada": (),
}


@dataclass
class Reserva:
    huesped_id: int
    cabana_id: int
    fecha_llegada: date
    fecha_salida: date
    n_personas: int
    detalles: List[DetalleServicio] = field(default_factory=list)
    estado: str = "pendiente"
    total: Decimal = Decimal("0")
    fecha_creacion: Optional[datetime] = None  # la asigna la base al crear
    id: Optional[int] = None

    @property
    def noches(self) -> int:
        return (self.fecha_salida - self.fecha_llegada).days

    def cumple_estadia_minima(self) -> bool:
        """Regla R3: minimo 2 noches."""
        return self.noches >= MINIMO_NOCHES

    def calcular_total(self, valor_noche: Decimal) -> Decimal:
        """Regla R3: total = noches x valor_noche + servicios."""
        servicios = sum((d.subtotal for d in self.detalles), Decimal("0"))
        return self.noches * valor_noche + servicios

    def puede_pasar_a(self, nuevo_estado: str) -> bool:
        return nuevo_estado in TRANSICIONES[self.estado]

    def bloquea_cabana(self) -> bool:
        """Una reserva cancelada deja libre la cabana (regla R1)."""
        return self.estado != "cancelada"

    def se_cruza_con(self, llegada: date, salida: date) -> bool:
        """Regla R1: dos estadias se cruzan si cada una empieza antes de que
        termine la otra. Salir el mismo dia que otra llega NO es cruce."""
        return self.fecha_llegada < salida and llegada < self.fecha_salida
