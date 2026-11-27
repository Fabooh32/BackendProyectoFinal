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

class PermisoDenegadoError(Exception):
    """El rol del usuario no puede hacer esta accion -> 403"""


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


# --- Reservas (las usan los casos de uso de la entidad principal)
class ReservaNoEncontradaError(NoEncontradoError):
    pass


class FechasCruzadasError(ReglaNegocioError):
    """R1: la cabana ya tiene una reserva no cancelada en esas fechas."""


class CapacidadExcedidaError(ReglaNegocioError):
    """R2: hay mas personas que la capacidad de la cabana."""


class EstadiaMinimaError(ReglaNegocioError):
    """R3: la estadia no llega al minimo de 2 noches."""


class ReservaInvalidaError(ReglaNegocioError):
    """Fechas invertidas, servicio repetido en la misma reserva..."""


class CambioEstadoInvalidoError(ReglaNegocioError):
    """Transicion de estado no permitida (por ejemplo, cancelada -> confirmada)."""


class ReservaNoEliminableError(ReglaNegocioError):
    """Solo se pueden eliminar reservas en estado pendiente."""


class ReservaNoModificableError(ReglaNegocioError):
    """Las lineas de servicio solo se cambian mientras la reserva esta pendiente."""


# --- Detalle de la reserva (lineas de servicios extra)
class DetalleNoEncontradoError(NoEncontradoError):
    """La reserva no tiene una linea con ese servicio."""


class DetalleDuplicadoError(DuplicadoError):
    """El servicio ya esta en la reserva (la clave es la pareja reserva + servicio)."""


# --- Permisos por rol (los detecta el caso de uso, no la vista)
class CancelacionNoPermitidaError(PermisoDenegadoError):
    """El recepcionista no puede cancelar una reserva ya confirmada."""

