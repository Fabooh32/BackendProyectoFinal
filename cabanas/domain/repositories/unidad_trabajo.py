"""Puerto de la transaccion.

Algunas operaciones tocan varias tablas (por ejemplo, agregar una linea a una
reserva Y actualizar el total de esa reserva). Deben hacerse "todo o nada".
El caso de uso no sabe de Django: solo pide un bloque atomico a este puerto."""

from abc import ABC, abstractmethod
from typing import ContextManager


class UnidadDeTrabajo(ABC):

    @abstractmethod
    def atomico(self) -> ContextManager[None]:
        """Uso:  with uow.atomico():  ...  Si algo falla dentro, se deshace todo."""
        ...
