"""Casos de uso de Cabana."""

from typing import List, Optional

from cabanas.domain.entities import Cabana
from cabanas.domain.repositories import CabanaRepository
from ._filtros import coincide
from cabanas.application.exceptions import (
    CabanaNoEncontradaError, CodigoCabanaDuplicadoError, CabanaConReservasError,
)


def _validar_codigo(repo: CabanaRepository, codigo: str, excluir_id=None) -> None:
    """El codigo de la cabana no se puede repetir."""
    if repo.existe_codigo(codigo, excluir_id):
        raise CodigoCabanaDuplicadoError(f"Ya existe una cabaña con el código {codigo}")


class ListarCabanasUseCase:
    def __init__(self, repo: CabanaRepository):
        self.repo = repo

    def ejecutar(self, buscar: Optional[str] = None, activa: Optional[bool] = None, capacidad_min: Optional[int] = None) -> List[Cabana]:
        """`buscar` mira codigo, nombre y descripcion; `activa` filtra en servicio / fuera
        de servicio; `capacidad_min` deja las que admiten al menos esa cantidad de personas."""
        return [
            c for c in self.repo.listar()
            if coincide(buscar, c.codigo, c.nombre, c.descripcion)
            and (activa is None or c.activa == activa)
            and (capacidad_min is None or c.capacidad >= capacidad_min)
        ]

class ObtenerCabanaUseCase:
    def __init__(self, repo: CabanaRepository):
        self.repo = repo

    def ejecutar(self, cabana_id: int) -> Cabana:
        cabana = self.repo.obtener_por_id(cabana_id)
        if cabana is None:
            raise CabanaNoEncontradaError(f"No existe una cabaña con id {cabana_id}")
        return cabana

class CrearCabanaUseCase:
    def __init__(self, repo: CabanaRepository):
        self.repo = repo

    def ejecutar(self, datos: dict) -> Cabana:
        codigo = datos["codigo"].strip().upper()
        _validar_codigo(self.repo, codigo)

        cabana = Cabana(
            codigo=codigo, nombre=datos["nombre"].strip(),
            capacidad=datos["capacidad"], valor_noche=datos["valor_noche"],
            activa=datos.get("activa", True),
            descripcion=datos.get("descripcion"),
        )
        return self.repo.guardar(cabana)


class ActualizarCabanaUseCase:
    def __init__(self, repo: CabanaRepository):
        self.repo = repo

    def ejecutar(self, cabana_id: int, datos: dict) -> Cabana:
        cabana = ObtenerCabanaUseCase(self.repo).ejecutar(cabana_id)

        cabana.codigo = datos.get("codigo", cabana.codigo).strip().upper()
        cabana.nombre = datos.get("nombre", cabana.nombre).strip()
        cabana.capacidad = datos.get("capacidad", cabana.capacidad)
        cabana.valor_noche = datos.get("valor_noche", cabana.valor_noche)
        cabana.activa = datos.get("activa", cabana.activa)
        cabana.descripcion = datos.get("descripcion", cabana.descripcion)
        _validar_codigo(self.repo, cabana.codigo, excluir_id=cabana_id)
        return self.repo.guardar(cabana)


class EliminarCabanaUseCase:
    def __init__(self, repo: CabanaRepository):
        self.repo = repo

    def ejecutar(self, cabana_id: int) -> None:
        ObtenerCabanaUseCase(self.repo).ejecutar(cabana_id)
        # Borrado protegido: con reservas se puede desactivar (activa = False), no borrar
        if self.repo.tiene_reservas(cabana_id):
            raise CabanaConReservasError(
                "No se puede eliminar una cabaña que tiene reservas: desactívala en su lugar"
            )
        self.repo.eliminar(cabana_id)
