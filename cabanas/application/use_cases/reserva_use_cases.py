"""Casos de uso de Reserva, la ENTIDAD PRINCIPAL.

Aca viven las reglas del problema:
    R1  una cabana no puede tener dos reservas no canceladas con fechas que se crucen
    R2  el numero de personas no supera la capacidad de la cabana
    R3  total = noches x valor_noche + servicios; minimo 2 noches
y las transiciones de estado:
    pendiente -> confirmada -> finalizada      pendiente / confirmada -> cancelada

Para esta entidad "crear" es crear la reserva CON sus lineas en una sola
transaccion, y "actualizar" es cambiar de estado. Eliminar solo se permite
en el estado inicial (pendiente).
"""

from datetime import date
from typing import List, Optional

from cabanas.domain.entities import (
    Reserva, DetalleServicio, ESTADOS_RESERVA, MINIMO_NOCHES,
)
from cabanas.domain.repositories import (
    ReservaRepository, HuespedRepository, CabanaRepository, ServicioExtraRepository,
)
from cabanas.application.exceptions import (
    ReservaNoEncontradaError, HuespedNoEncontradoError, CabanaNoEncontradaError,
    ServicioNoEncontradoError, CabanaInactivaError, ReservaInvalidaError,
    EstadiaMinimaError, CapacidadExcedidaError, FechasCruzadasError,
    CambioEstadoInvalidoError, CancelacionNoPermitidaError, ReservaNoEliminableError,
)


class ListarReservasUseCase:
    def __init__(self, repo: ReservaRepository):
        self.repo = repo

    def ejecutar(
        self, estado: Optional[str] = None, cabana_id: Optional[int] = None,
        huesped_id: Optional[int] = None, desde: Optional[date] = None,
        hasta: Optional[date] = None,
    ) -> List[Reserva]:
        """Filtros opcionales: estado, cabana, huesped y un rango de fechas
        (`desde`/`hasta` dejan las reservas cuya estadia toca ese rango)."""
        if estado is not None and estado not in ESTADOS_RESERVA:
            raise ReservaInvalidaError(
                f"Estado desconocido: {estado}. Use uno de: {', '.join(ESTADOS_RESERVA)}"
            )
        if desde and hasta and hasta < desde:
            raise ReservaInvalidaError("La fecha «hasta» no puede ser anterior a «desde»")
        return [
            r for r in self.repo.listar(estado)
            if (cabana_id is None or r.cabana_id == cabana_id)
            and (huesped_id is None or r.huesped_id == huesped_id)
            and (desde is None or r.fecha_salida > desde)
            and (hasta is None or r.fecha_llegada <= hasta)
        ]


class ObtenerReservaUseCase:
    def __init__(self, repo: ReservaRepository):
        self.repo = repo

    def ejecutar(self, reserva_id: int) -> Reserva:
        reserva = self.repo.obtener_por_id(reserva_id)
        if reserva is None:
            raise ReservaNoEncontradaError(f"No existe una reserva con id {reserva_id}")
        return reserva


class CrearReservaUseCase:
    """Valida TODAS las reglas y recien despues guarda (reserva + lineas, en una transaccion)."""

    def __init__(
        self, repo: ReservaRepository, huesped_repo: HuespedRepository,
        cabana_repo: CabanaRepository, servicio_repo: ServicioExtraRepository,
    ):
        self.repo = repo
        self.huesped_repo = huesped_repo
        self.cabana_repo = cabana_repo
        self.servicio_repo = servicio_repo

    def ejecutar(self, datos: dict) -> Reserva:
        # --- 1. Que existan el huesped y la cabana, y que la cabana este en servicio
        if self.huesped_repo.obtener_por_id(datos["huesped_id"]) is None:
            raise HuespedNoEncontradoError(f"No existe un huésped con id {datos['huesped_id']}")
        cabana = self.cabana_repo.obtener_por_id(datos["cabana_id"])
        if cabana is None:
            raise CabanaNoEncontradaError(f"No existe una cabaña con id {datos['cabana_id']}")
        if not cabana.activa:
            raise CabanaInactivaError(f"La cabaña {cabana.codigo} está fuera de servicio")

        reserva = Reserva(
            huesped_id=datos["huesped_id"], cabana_id=cabana.id,
            fecha_llegada=datos["fecha_llegada"], fecha_salida=datos["fecha_salida"],
            n_personas=datos["n_personas"],
        )

        # --- 2. Datos coherentes (antes de aplicar las reglas del negocio)
        if reserva.n_personas < 1:
            raise ReservaInvalidaError("La reserva debe ser para al menos 1 persona")
        if reserva.fecha_salida <= reserva.fecha_llegada:
            raise ReservaInvalidaError("La fecha de salida debe ser posterior a la de llegada")

        # --- 3. R3 (parte 1): estadia minima
        if not reserva.cumple_estadia_minima():
            raise EstadiaMinimaError(
                f"La estadía mínima es de {MINIMO_NOCHES} noches (se pidieron {reserva.noches})"
            )

        # --- 4. R2: capacidad de la cabana
        if not cabana.admite(reserva.n_personas):
            raise CapacidadExcedidaError(
                f"La cabaña {cabana.codigo} admite hasta {cabana.capacidad} personas "
                f"(se pidieron {reserva.n_personas})"
            )

        # --- 5. R1: sin cruce con otra reserva no cancelada de la misma cabana
        if self.repo.existe_cruce(cabana.id, reserva.fecha_llegada, reserva.fecha_salida):
            raise FechasCruzadasError(
                f"La cabaña {cabana.codigo} ya está reservada en esas fechas"
            )

        # --- 6. Lineas de servicios: el PRECIO lo pone el sistema, no quien reserva
        reserva.detalles = self._armar_detalles(datos.get("detalles") or [])

        # --- 7. R3 (parte 2): total = noches x valor_noche + servicios
        reserva.total = reserva.calcular_total(cabana.valor_noche)

        # --- 8. Guardar todo junto (una transaccion en el repositorio)
        return self.repo.registrar(reserva)

    def _armar_detalles(self, lineas: List[dict]) -> List[DetalleServicio]:
        detalles, vistos = [], set()
        for linea in lineas:
            servicio_id, cantidad = linea["servicio_id"], linea["cantidad"]
            if cantidad < 1:
                raise ReservaInvalidaError("La cantidad de cada servicio debe ser al menos 1")
            if servicio_id in vistos:
                raise ReservaInvalidaError("Un servicio no puede repetirse en la misma reserva")
            vistos.add(servicio_id)
            servicio = self.servicio_repo.obtener_por_id(servicio_id)
            if servicio is None:
                raise ServicioNoEncontradoError(f"No existe un servicio con id {servicio_id}")
            detalles.append(DetalleServicio(
                servicio_id=servicio_id, cantidad=cantidad,
                precio_unitario=servicio.precio,  # precio congelado al reservar
            ))
        return detalles


class CambiarEstadoReservaUseCase:
    """Unica forma de 'actualizar' una reserva: pasar al estado siguiente permitido."""

    def __init__(self, repo: ReservaRepository):
        self.repo = repo

    def ejecutar(self, reserva_id: int, nuevo_estado: str, es_administrador: bool = False) -> Reserva:
        reserva = ObtenerReservaUseCase(self.repo).ejecutar(reserva_id)

        if nuevo_estado not in ESTADOS_RESERVA:
            raise ReservaInvalidaError(
                f"Estado desconocido: {nuevo_estado}. Use uno de: {', '.join(ESTADOS_RESERVA)}"
            )
        if not reserva.puede_pasar_a(nuevo_estado):
            raise CambioEstadoInvalidoError(
                f"No se puede pasar de «{reserva.estado}» a «{nuevo_estado}»"
            )
        # Regla de rol: el recepcionista no cancela reservas ya confirmadas
        if nuevo_estado == "cancelada" and reserva.estado == "confirmada" and not es_administrador:
            raise CancelacionNoPermitidaError(
                "Solo un administrador puede cancelar una reserva confirmada"
            )
        return self.repo.cambiar_estado(reserva, nuevo_estado)


class EliminarReservaUseCase:
    def __init__(self, repo: ReservaRepository):
        self.repo = repo

    def ejecutar(self, reserva_id: int) -> None:
        reserva = ObtenerReservaUseCase(self.repo).ejecutar(reserva_id)
        if reserva.estado != "pendiente":
            raise ReservaNoEliminableError(
                "Solo se pueden eliminar reservas pendientes (para las demás, cámbiales el estado)"
            )
        self.repo.eliminar(reserva_id)
