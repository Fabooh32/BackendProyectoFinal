from typing import List, Optional

from cabanas.domain.entities import DetalleServicio
from cabanas.domain.repositories import DetalleServicioRepository
from cabanas.infrastructure.models import DetalleServicioModel


def _to_entity(m: DetalleServicioModel) -> DetalleServicio:
    return DetalleServicio(
        reserva_id=m.reserva_id, servicio_id=m.servicio_id,
        cantidad=m.cantidad, precio_unitario=m.precio_unitario,
    )


class DjangoDetalleServicioRepository(DetalleServicioRepository):

    def listar_por_reserva(self, reserva_id: int) -> List[DetalleServicio]:
        qs = DetalleServicioModel.objects.filter(reserva_id=reserva_id).order_by("servicio_id")
        return [_to_entity(m) for m in qs]

    def obtener(self, reserva_id: int, servicio_id: int) -> Optional[DetalleServicio]:
        m = DetalleServicioModel.objects.filter(reserva_id=reserva_id, servicio_id=servicio_id).first()
        return _to_entity(m) if m else None

    def guardar(self, detalle: DetalleServicio) -> DetalleServicio:
        # La clave es la pareja (reserva, servicio): si existe se actualiza, si no se crea
        m, _ = DetalleServicioModel.objects.update_or_create(
            reserva_id=detalle.reserva_id, servicio_id=detalle.servicio_id,
            defaults={"cantidad": detalle.cantidad, "precio_unitario": detalle.precio_unitario},
        )
        return _to_entity(m)

    def eliminar(self, reserva_id: int, servicio_id: int) -> bool:
        borrados, _ = DetalleServicioModel.objects.filter(
            reserva_id=reserva_id, servicio_id=servicio_id,
        ).delete()
        return borrados > 0
