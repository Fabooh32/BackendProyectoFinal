from typing import List, Optional

from cabanas.domain.entities import ServicioExtra
from cabanas.domain.repositories import ServicioExtraRepository
from cabanas.infrastructure.models import ServicioExtraModel, DetalleServicioModel


def _to_entity(m: ServicioExtraModel) -> ServicioExtra:
    return ServicioExtra(id=m.id, nombre=m.nombre, descripcion=m.descripcion, precio=m.precio)


class DjangoServicioExtraRepository(ServicioExtraRepository):

    def listar(self) -> List[ServicioExtra]:
        return [_to_entity(m) for m in ServicioExtraModel.objects.order_by("nombre")]

    def obtener_por_id(self, servicio_id: int) -> Optional[ServicioExtra]:
        m = ServicioExtraModel.objects.filter(id=servicio_id).first()
        return _to_entity(m) if m else None

    def existe_nombre(self, nombre: str, excluir_id: Optional[int] = None) -> bool:
        return ServicioExtraModel.objects.filter(nombre=nombre).exclude(id=excluir_id).exists()

    def tiene_reservas(self, servicio_id: int) -> bool:
        return DetalleServicioModel.objects.filter(servicio_id=servicio_id).exists()

    def guardar(self, servicio: ServicioExtra) -> ServicioExtra:
        if servicio.id is None:
            m = ServicioExtraModel.objects.create(
                nombre=servicio.nombre, descripcion=servicio.descripcion, precio=servicio.precio,
            )
        else:
            m = ServicioExtraModel.objects.get(id=servicio.id)
            m.nombre, m.descripcion, m.precio = servicio.nombre, servicio.descripcion, servicio.precio
            m.save(update_fields=["nombre", "descripcion", "precio"])
        return _to_entity(m)

    def eliminar(self, servicio_id: int) -> bool:
        borrados, _ = ServicioExtraModel.objects.filter(id=servicio_id).delete()
        return borrados > 0
