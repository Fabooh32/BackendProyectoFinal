"""Casos de uso de Huesped. Aqui no se sabe COMO se guardan los datos,
solo el contrato (HuespedRepository) lo aplica (en teoria)."""

from typing import List

from cabanas.domain.entities import Huesped
from cabanas.domain.repositories import HuespedRepository
from cabanas.application.exceptions import (
    DocumentoDuplicadoError, EmailDuplicadoError,
    HuespedNoEncontradoError, HuespedConReservasError,
)


def _validar_unicos(repo: HuespedRepository, documento: str, email: str, excluir_id=None) -> None:
    """El documento y el email no se pueden repetir entre huespedes."""
    if repo.existe_documento(documento, excluir_id):
        raise DocumentoDuplicadoError(f"Ya existe un huésped con el documento {documento}")
    if repo.existe_email(email, excluir_id):
        raise EmailDuplicadoError(f"Ya existe un huésped con el email {email}")


def _limpiar(texto):
    """Quita espacios sobrantes; un texto vacio pasa a None (la base guarda NULL)."""
    if texto is None:
        return None
    texto = texto.strip()
    return texto or None


class ListarHuespedesUseCase:
    def __init__(self, repo: HuespedRepository):
        self.repo = repo

    def ejecutar(self) -> List[Huesped]:
        return self.repo.listar()


class ObtenerHuespedUseCase:
    def __init__(self, repo: HuespedRepository):
        self.repo = repo

    def ejecutar(self, huesped_id: int) -> Huesped:
        huesped = self.repo.obtener_por_id(huesped_id)
        if huesped is None:
            raise HuespedNoEncontradoError(f"No existe un huésped con id {huesped_id}")
        return huesped


class CrearHuespedUseCase:
    def __init__(self, repo: HuespedRepository):
        self.repo = repo

    def ejecutar(self, datos: dict) -> Huesped:
        documento = datos["documento"].strip()
        email = datos["email"].strip().lower()
        _validar_unicos(self.repo, documento, email)

        huesped = Huesped(
            documento=documento, nombre=datos["nombre"].strip(),
            email=email, pais=datos["pais"].strip(),
            telefono=_limpiar(datos.get("telefono")),
        )
        return self.repo.guardar(huesped)


class ActualizarHuespedUseCase:
    def __init__(self, repo: HuespedRepository):
        self.repo = repo

    def ejecutar(self, huesped_id: int, datos: dict) -> Huesped:
        huesped = ObtenerHuespedUseCase(self.repo).ejecutar(huesped_id)

        huesped.documento = datos.get("documento", huesped.documento).strip()
        huesped.nombre = datos.get("nombre", huesped.nombre).strip()
        huesped.email = datos.get("email", huesped.email).strip().lower()
        huesped.pais = datos.get("pais", huesped.pais).strip()
        huesped.telefono = _limpiar(datos.get("telefono", huesped.telefono))
        # excluir_id: el huesped no choca consigo mismo al conservar su documento/email
        _validar_unicos(self.repo, huesped.documento, huesped.email, excluir_id=huesped_id)
        return self.repo.guardar(huesped)


class EliminarHuespedUseCase:
    def __init__(self, repo: HuespedRepository):
        self.repo = repo

    def ejecutar(self, huesped_id: int) -> None:
        ObtenerHuespedUseCase(self.repo).ejecutar(huesped_id)
        # Borrado protegido: el historial de reservas no se pierde
        if self.repo.tiene_reservas(huesped_id):
            raise HuespedConReservasError("No se puede eliminar un huésped que tiene reservas")
        self.repo.eliminar(huesped_id)
