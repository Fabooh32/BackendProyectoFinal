"""Reporte de ocupacion por cabana en un mes.

    ocupacion = noches ocupadas en el mes / noches (dias) del mes

Reglas del calculo:
  - cuentan las reservas que BLOQUEAN la cabana (pendiente, confirmada,
    finalizada); las canceladas no ocupan nada (misma idea que R1);
  - una reserva que empieza antes del mes o termina despues solo aporta las
    noches que caen DENTRO del mes;
  - la noche de la fecha de salida no cuenta (sale ese dia), igual que en R1;
  - se informan TODAS las cabanas, tambien las que tuvieron 0 noches.

El calculo se hace aqui (caso de uso) y no en la vista ni en el serializer.
"""

import calendar
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict

from cabanas.domain.repositories import ReservaRepository, CabanaRepository
from cabanas.application.exceptions import ReservaInvalidaError


def _noches_en_mes(reserva, inicio: date, fin: date) -> int:
    """Noches de la reserva que caen en [inicio, fin) (fin = primer dia del mes siguiente)."""
    desde = max(reserva.fecha_llegada, inicio)
    hasta = min(reserva.fecha_salida, fin)
    return max((hasta - desde).days, 0)


class ObtenerReporteOcupacionUseCase:
    def __init__(self, reserva_repo: ReservaRepository, cabana_repo: CabanaRepository):
        self.reserva_repo = reserva_repo
        self.cabana_repo = cabana_repo

    def ejecutar(self, anio: int, mes: int) -> Dict[str, Any]:
        if not (1 <= mes <= 12):
            raise ReservaInvalidaError("El mes debe estar entre 1 y 12")
        if not (2000 <= anio <= 2100):
            raise ReservaInvalidaError("El año debe estar entre 2000 y 2100")

        dias_mes = calendar.monthrange(anio, mes)[1]
        inicio = date(anio, mes, 1)
        fin = date(anio + 1, 1, 1) if mes == 12 else date(anio, mes + 1, 1)

        noches_por_cabana: Dict[int, int] = {}
        reservas_por_cabana: Dict[int, int] = {}
        for reserva in self.reserva_repo.listar():
            if not reserva.bloquea_cabana():
                continue
            noches = _noches_en_mes(reserva, inicio, fin)
            if noches:
                noches_por_cabana[reserva.cabana_id] = noches_por_cabana.get(reserva.cabana_id, 0) + noches
                reservas_por_cabana[reserva.cabana_id] = reservas_por_cabana.get(reserva.cabana_id, 0) + 1

        cabanas = []
        for cabana in sorted(self.cabana_repo.listar(), key=lambda c: c.codigo):
            ocupadas = noches_por_cabana.get(cabana.id, 0)
            cabanas.append({
                "cabana_id": cabana.id,
                "codigo": cabana.codigo,
                "nombre": cabana.nombre,
                "reservas": reservas_por_cabana.get(cabana.id, 0),
                "noches_ocupadas": ocupadas,
                "noches_mes": dias_mes,
                "porcentaje_ocupacion": _porcentaje(ocupadas, dias_mes),
            })

        total_ocupadas = sum(c["noches_ocupadas"] for c in cabanas)
        total_disponibles = dias_mes * len(cabanas)
        return {
            "mes": f"{mes:02d}-{anio:04d}",
            "noches_mes": dias_mes,
            "cabanas": cabanas,
            "total_noches_ocupadas": total_ocupadas,
            "total_noches_disponibles": total_disponibles,
            "porcentaje_ocupacion_total": _porcentaje(total_ocupadas, total_disponibles),
        }


def _porcentaje(parte: int, total: int) -> Decimal:
    if total == 0:
        return Decimal("0.00")
    return (Decimal(parte) * 100 / Decimal(total)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
