"""Puerto de salida para ServicioExtra."""

from abc import ABC, abstractmethod
from typing import List, Optional

from cabanas.domain.entities import ServicioExtra


class ServicioExtraRepository(ABC):

    @abstractmethod
    def listar(self) -> List[ServicioExtra]:
        ...

    @abstractmethod
    def obtener_por_id(self, servicio_id: int) -> Optional[ServicioExtra]:
        ...

    @abstractmethod
    def existe_nombre(self, nombre: str, excluir_id: Optional[int] = None) -> bool:
        ...

    @abstractmethod
    def tiene_reservas(self, servicio_id: int) -> bool:
        """True si el servicio ya fue contratado en alguna reserva."""
        ...

    @abstractmethod
    def guardar(self, servicio: ServicioExtra) -> ServicioExtra:
        """Crea el servicio si no tiene id, o lo actualiza si ya existe."""
        ...

    @abstractmethod
    def eliminar(self, servicio_id: int) -> bool:
        ...
