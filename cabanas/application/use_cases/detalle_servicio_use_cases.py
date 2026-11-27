"""Casos de uso de DetalleServicio: las lineas de servicios extra de una reserva.

Reglas:
  - solo se cambian lineas mientras la reserva esta PENDIENTE;
  - el precio de la linea se congela al agregarla (viene del servicio, no del cliente);
  - cada cambio actualiza el total de la reserva (R3). Linea + total se guardan
    en UNA transaccion (puerto UnidadDeTrabajo): o se guardan los dos o ninguno.
"""

from typing import List

from cabanas.domain.entities import DetalleServicio, Reserva
from cabanas.domain.repositories import (
    DetalleServicioRepository, ReservaRepository, ServicioExtraRepository, UnidadDeTrabajo,
)
from cabanas.application.exceptions import (
    ReservaNoEncontradaError, ServicioNoEncontradoError, DetalleNoEncontradoError,
    DetalleDuplicadoError, ReservaNoModificableError, ReservaInvalidaError,
)


def _reserva_pendiente(reserva_repo: ReservaRepository, reserva_id: int) -> Reserva:
    reserva = reserva_repo.obtener_por_id(reserva_id)
    if reserva is None:
        raise ReservaNoEncontradaError(f"No existe una reserva con id {reserva_id}")
    if reserva.estado != "pendiente":
        raise ReservaNoModificableError(
            f"La reserva está «{reserva.estado}»: solo se cambian servicios en reservas pendientes"
        )
    return reserva


def _validar_cantidad(cantidad: int) -> None:
    if cantidad < 1:
        raise ReservaInvalidaError("La cantidad debe ser al menos 1")


class ListarDetallesUseCase:
    def __init__(self, detalle_repo: DetalleServicioRepository, reserva_repo: ReservaRepository):
        self.detalle_repo = detalle_repo
        self.reserva_repo = reserva_repo

    def ejecutar(self, reserva_id: int) -> List[DetalleServicio]:
        if self.reserva_repo.obtener_por_id(reserva_id) is None:
            raise ReservaNoEncontradaError(f"No existe una reserva con id {reserva_id}")
        return self.detalle_repo.listar_por_reserva(reserva_id)


class ObtenerDetalleUseCase:
    def __init__(self, detalle_repo: DetalleServicioRepository):
        self.detalle_repo = detalle_repo

    def ejecutar(self, reserva_id: int, servicio_id: int) -> DetalleServicio:
        detalle = self.detalle_repo.obtener(reserva_id, servicio_id)
        if detalle is None:
            raise DetalleNoEncontradoError(
                f"La reserva {reserva_id} no tiene el servicio {servicio_id}"
            )
        return detalle


class AgregarDetalleUseCase:
    def __init__(
        self, detalle_repo: DetalleServicioRepository, reserva_repo: ReservaRepository,
        servicio_repo: ServicioExtraRepository, uow: UnidadDeTrabajo,
    ):
        self.detalle_repo = detalle_repo
        self.reserva_repo = reserva_repo
        self.servicio_repo = servicio_repo
        self.uow = uow

    def ejecutar(self, reserva_id: int, servicio_id: int, cantidad: int) -> DetalleServicio:
        reserva = _reserva_pendiente(self.reserva_repo, reserva_id)
        _validar_cantidad(cantidad)
        servicio = self.servicio_repo.obtener_por_id(servicio_id)
        if servicio is None:
            raise ServicioNoEncontradoError(f"No existe un servicio con id {servicio_id}")
        if self.detalle_repo.obtener(reserva_id, servicio_id) is not None:
            raise DetalleDuplicadoError(
                "Ese servicio ya está en la reserva: modifica su cantidad en vez de agregarlo de nuevo"
            )

        linea = DetalleServicio(
            reserva_id=reserva_id, servicio_id=servicio_id,
            cantidad=cantidad, precio_unitario=servicio.precio,
        )
        with self.uow.atomico():  # linea + total, todo o nada
            guardada = self.detalle_repo.guardar(linea)
            self.reserva_repo.actualizar_total(reserva_id, reserva.total + linea.subtotal)
        return guardada


class ActualizarDetalleUseCase:
    """Cambia la cantidad de una linea (el precio congelado no cambia)."""

    def __init__(self, detalle_repo: DetalleServicioRepository, reserva_repo: ReservaRepository,
                 uow: UnidadDeTrabajo):
        self.detalle_repo = detalle_repo
        self.reserva_repo = reserva_repo
        self.uow = uow

    def ejecutar(self, reserva_id: int, servicio_id: int, cantidad: int) -> DetalleServicio:
        reserva = _reserva_pendiente(self.reserva_repo, reserva_id)
        _validar_cantidad(cantidad)
        linea = ObtenerDetalleUseCase(self.detalle_repo).ejecutar(reserva_id, servicio_id)

        subtotal_antes = linea.subtotal
        linea.cantidad = cantidad
        with self.uow.atomico():
            guardada = self.detalle_repo.guardar(linea)
            # el total cambia solo en la diferencia: la parte del alojamiento no se recalcula
            self.reserva_repo.actualizar_total(
                reserva_id, reserva.total - subtotal_antes + linea.subtotal
            )
        return guardada


class EliminarDetalleUseCase:
    def __init__(self, detalle_repo: DetalleServicioRepository, reserva_repo: ReservaRepository,
                 uow: UnidadDeTrabajo):
        self.detalle_repo = detalle_repo
        self.reserva_repo = reserva_repo
        self.uow = uow

    def ejecutar(self, reserva_id: int, servicio_id: int) -> None:
        reserva = _reserva_pendiente(self.reserva_repo, reserva_id)
        linea = ObtenerDetalleUseCase(self.detalle_repo).ejecutar(reserva_id, servicio_id)
        with self.uow.atomico():
            self.detalle_repo.eliminar(reserva_id, servicio_id)
            self.reserva_repo.actualizar_total(reserva_id, reserva.total - linea.subtotal)
