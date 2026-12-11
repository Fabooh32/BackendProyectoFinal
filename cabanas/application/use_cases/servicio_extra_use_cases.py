"""Casos de uso de ServicioExtra."""

from decimal import Decimal
from typing import List, Optional

from cabanas.domain.entities import ServicioExtra
from cabanas.domain.repositories import ServicioExtraRepository
from ._filtros import coincide
from cabanas.application.exceptions import (
    ServicioNoEncontradoError, NombreServicioDuplicadoError, ServicioEnUsoError,
)


def _validar_nombre(repo: ServicioExtraRepository, nombre: str, excluir_id=None) -> None:
    """El nombre del servicio no se puede repetir."""
    if repo.existe_nombre(nombre, excluir_id):
        raise NombreServicioDuplicadoError(f"Ya existe un servicio llamado {nombre}")


class ListarServiciosExtraUseCase:
    def __init__(self, repo: ServicioExtraRepository):
        self.repo = repo

    def ejecutar(self, buscar: Optional[str] = None, precio_max: Optional[Decimal] = None) -> List[ServicioExtra]:
        """`buscar` mira nombre y descripcion; `precio_max` deja los que cuestan hasta ese valor."""
        return [
            s for s in self.repo.listar()
            if coincide(buscar, s.nombre, s.descripcion)
            and (precio_max is None or s.precio <= precio_max)
        ]


class ObtenerServicioExtraUseCase:
    def __init__(self, repo: ServicioExtraRepository):
        self.repo = repo

    def ejecutar(self, servicio_id: int) -> ServicioExtra:
        servicio = self.repo.obtener_por_id(servicio_id)
        if servicio is None:
            raise ServicioNoEncontradoError(f"No existe un servicio con id {servicio_id}")
        return servicio


class CrearServicioExtraUseCase:
    def __init__(self, repo: ServicioExtraRepository):
        self.repo = repo

    def ejecutar(self, datos: dict) -> ServicioExtra:
        nombre = datos["nombre"].strip()
        _validar_nombre(self.repo, nombre)

        servicio = ServicioExtra(
            nombre=nombre, precio=datos["precio"],
            descripcion=datos.get("descripcion"),
        )
        return self.repo.guardar(servicio)


class ActualizarServicioExtraUseCase:
    def __init__(self, repo: ServicioExtraRepository):
        self.repo = repo

    def ejecutar(self, servicio_id: int, datos: dict) -> ServicioExtra:
        servicio = ObtenerServicioExtraUseCase(self.repo).ejecutar(servicio_id)

        servicio.nombre = datos.get("nombre", servicio.nombre).strip()
        # Cambiar el precio NO toca las reservas antiguas: cada linea de detalle
        # guarda el precio_unitario que se cobro en su momento.
        servicio.precio = datos.get("precio", servicio.precio)
        servicio.descripcion = datos.get("descripcion", servicio.descripcion)
        _validar_nombre(self.repo, servicio.nombre, excluir_id=servicio_id)
        return self.repo.guardar(servicio)


class EliminarServicioExtraUseCase:
    def __init__(self, repo: ServicioExtraRepository):
        self.repo = repo

    def ejecutar(self, servicio_id: int) -> None:
        ObtenerServicioExtraUseCase(self.repo).ejecutar(servicio_id)
        # Borrado protegido: no se borra un servicio que ya se contrato en una reserva
        if self.repo.tiene_reservas(servicio_id):
            raise ServicioEnUsoError("No se puede eliminar un servicio que ya fue contratado en una reserva")
        self.repo.eliminar(servicio_id)
