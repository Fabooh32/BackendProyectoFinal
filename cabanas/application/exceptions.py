"""Excepciones propias del dominio/aplicacion, sin depender de Django ni de
DRF. La capa adaptadores/ las traduce a codigos HTTP, pero aca no se sabe
que existe HTTP.

Tres grupos:
    NoEncontradoError -> 404   el registro pedido no existe
    DuplicadoError    -> 400   un dato que debe ser unico ya esta usado
    ReglaNegocioError -> 409   la operacion no esta permitida por una regla
"""


class NoEncontradoError(Exception):
    """El registro pedido no existe -> Error 404"""


class DuplicadoError(Exception):
    """Un dato que debe ser unico ya esta usado -> Error 400"""


class ReglaNegocioError(Exception):
    """La operacion no esta permitida por una regla de negocio -> Error 409"""


# --- Huespedes ---
class HuespedNoEncontradoError(NoEncontradoError):
    pass


class DocumentoDuplicadoError(DuplicadoError):
    """Ya hay un huesped con ese RUT o pasaporte."""


class EmailDuplicadoError(DuplicadoError):
    pass


class HuespedConReservasError(ReglaNegocioError):
    """No se borra un huesped que tiene reservas."""


# --- Cabanas ---
class CabanaNoEncontradaError(NoEncontradoError):
    pass


class CodigoCabanaDuplicadoError(DuplicadoError):
    pass


class CabanaConReservasError(ReglaNegocioError):
    """No se borra una cabana que tiene reservas (se puede desactivar)."""


class CabanaInactivaError(ReglaNegocioError):
    """No se puede reservar una cabana fuera de servicio."""


# --- Servicios extra ---
class ServicioNoEncontradoError(NoEncontradoError):
    pass


class NombreServicioDuplicadoError(DuplicadoError):
    pass


class ServicioEnUsoError(ReglaNegocioError):
    """No se borra un servicio que ya fue contratado en una reserva."""


