from typing import List, Optional

from cabanas.domain.entities import Huesped
from cabanas.domain.repositories import HuespedRepository
from cabanas.infrastructure.models import HuespedModel, ReservaModel


def _to_entity(m: HuespedModel) -> Huesped:
    return Huesped(
        id=m.id, documento=m.documento, nombre=m.nombre, email=m.email,
        telefono=m.telefono, pais=m.pais, fecha_registro=m.fecha_registro,
    )


class DjangoHuespedRepository(HuespedRepository):

    def listar(self) -> List[Huesped]:
        return [_to_entity(m) for m in HuespedModel.objects.order_by("id")]

    def obtener_por_id(self, huesped_id: int) -> Optional[Huesped]:
        m = HuespedModel.objects.filter(id=huesped_id).first()
        return _to_entity(m) if m else None

    def existe_documento(self, documento: str, excluir_id: Optional[int] = None) -> bool:
        return HuespedModel.objects.filter(documento=documento).exclude(id=excluir_id).exists()

    def existe_email(self, email: str, excluir_id: Optional[int] = None) -> bool:
        return HuespedModel.objects.filter(email=email).exclude(id=excluir_id).exists()

    def tiene_reservas(self, huesped_id: int) -> bool:
        return ReservaModel.objects.filter(huesped_id=huesped_id).exists()

    def guardar(self, huesped: Huesped) -> Huesped:
        if huesped.id is None:
            m = HuespedModel.objects.create(
                documento=huesped.documento, nombre=huesped.nombre, email=huesped.email,
                telefono=huesped.telefono, pais=huesped.pais,
            )
            m.refresh_from_db()  # trae fecha_registro, que la pone Oracle
        else:
            m = HuespedModel.objects.get(id=huesped.id)
            m.documento, m.nombre, m.email = huesped.documento, huesped.nombre, huesped.email
            m.telefono, m.pais = huesped.telefono, huesped.pais
            m.save(update_fields=["documento", "nombre", "email", "telefono", "pais"])
        return _to_entity(m)

    def eliminar(self, huesped_id: int) -> bool:
        borrados, _ = HuespedModel.objects.filter(id=huesped_id).delete()
        return borrados > 0
