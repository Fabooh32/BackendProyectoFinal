from datetime import date
from decimal import Decimal
from typing import List, Optional

from django.db import router, transaction

from cabanas.application.exceptions import FechasCruzadasError
from cabanas.domain.entities import Reserva, DetalleServicio
from cabanas.domain.repositories import ReservaRepository
from cabanas.infrastructure.models import (
    ReservaModel, DetalleServicioModel, CabanaModel,
)


def _detalle_to_entity(d: DetalleServicioModel) -> DetalleServicio:
    return DetalleServicio(
        reserva_id=d.reserva_id, servicio_id=d.servicio_id,
        cantidad=d.cantidad, precio_unitario=d.precio_unitario,
    )


def _to_entity(m: ReservaModel) -> Reserva:
    return Reserva(
        id=m.id, huesped_id=m.huesped_id, cabana_id=m.cabana_id,
        fecha_llegada=m.fecha_llegada, fecha_salida=m.fecha_salida,
        n_personas=m.n_personas, total=m.total, estado=m.estado,
        fecha_creacion=m.fecha_creacion,
        detalles=[_detalle_to_entity(d) for d in m.detalles.all()],
    )


class DjangoReservaRepository(ReservaRepository):

    def listar(self, estado: Optional[str] = None) -> List[Reserva]:
        qs = ReservaModel.objects.prefetch_related("detalles").order_by("-id")
        if estado is not None:
            qs = qs.filter(estado=estado)
        return [_to_entity(m) for m in qs]

    def obtener_por_id(self, reserva_id: int) -> Optional[Reserva]:
        m = ReservaModel.objects.prefetch_related("detalles").filter(id=reserva_id).first()
        return _to_entity(m) if m else None

    def existe_cruce(
        self, cabana_id: int, fecha_llegada: date, fecha_salida: date,
        excluir_id: Optional[int] = None,
    ) -> bool:
        # R1: dos estadias se cruzan si cada una empieza antes de que termine la otra
        # (salir el mismo dia que otra llega NO es cruce). Las canceladas no cuentan.
        qs = ReservaModel.objects.filter(
            cabana_id=cabana_id, fecha_llegada__lt=fecha_salida, fecha_salida__gt=fecha_llegada,
        ).exclude(estado="cancelada")
        if excluir_id is not None:
            qs = qs.exclude(id=excluir_id)
        return qs.exists()

    def registrar(self, reserva: Reserva) -> Reserva:
        """Reserva + lineas en UNA transaccion: si falla cualquier INSERT, se deshace todo."""
        with transaction.atomic(using=router.db_for_write(ReservaModel)):
            # Se bloquea la fila de la cabana y se repite el chequeo R1 ya con el
            # bloqueo puesto: asi dos recepcionistas que reservan a la vez la misma
            # cabana no pueden pasar los dos (el segundo espera y ve el cruce).
            CabanaModel.objects.select_for_update().get(id=reserva.cabana_id)
            if self.existe_cruce(reserva.cabana_id, reserva.fecha_llegada, reserva.fecha_salida):
                raise FechasCruzadasError("La cabaña ya está reservada en esas fechas")

            m = ReservaModel.objects.create(
                huesped_id=reserva.huesped_id, cabana_id=reserva.cabana_id,
                fecha_llegada=reserva.fecha_llegada, fecha_salida=reserva.fecha_salida,
                n_personas=reserva.n_personas, total=reserva.total, estado=reserva.estado,
            )
            for d in reserva.detalles:
                DetalleServicioModel.objects.create(
                    reserva_id=m.id, servicio_id=d.servicio_id,
                    cantidad=d.cantidad, precio_unitario=d.precio_unitario,
                )
        return self.obtener_por_id(m.id)

    def cambiar_estado(self, reserva: Reserva, nuevo_estado: str) -> Reserva:
        ReservaModel.objects.filter(id=reserva.id).update(estado=nuevo_estado)
        return self.obtener_por_id(reserva.id)

    def actualizar_total(self, reserva_id: int, total: Decimal) -> None:
        ReservaModel.objects.filter(id=reserva_id).update(total=total)

    def eliminar(self, reserva_id: int) -> bool:
        with transaction.atomic(using=router.db_for_write(ReservaModel)):
            # las lineas se borran primero (en Oracle tambien lo haria ON DELETE CASCADE)
            DetalleServicioModel.objects.filter(reserva_id=reserva_id).delete()
            borrados, _ = ReservaModel.objects.filter(id=reserva_id).delete()
        return borrados > 0
