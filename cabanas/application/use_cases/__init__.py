"""
APPLICATION RING (Casos de uso)
----------------------------------
Un archivo de casos de uso por tabla. Aca vive la LOGICA DE NEGOCIO:
que se hace con cada peticion, en que orden y que reglas se validan.
Cada caso de uso recibe el repositorio (el puerto, no una
implementacion concreta) por constructor -> inyeccion de dependencias.
"""

from .huesped_use_cases import (
    ListarHuespedesUseCase, ObtenerHuespedUseCase, CrearHuespedUseCase,
    ActualizarHuespedUseCase, EliminarHuespedUseCase,
)
from .cabana_use_cases import (
    ListarCabanasUseCase, ObtenerCabanaUseCase, CrearCabanaUseCase,
    ActualizarCabanaUseCase, EliminarCabanaUseCase,
)
from .servicio_extra_use_cases import (
    ListarServiciosExtraUseCase, ObtenerServicioExtraUseCase,
    CrearServicioExtraUseCase, ActualizarServicioExtraUseCase,
    EliminarServicioExtraUseCase,
)
from .reserva_use_cases import (
    ListarReservasUseCase, ObtenerReservaUseCase, CrearReservaUseCase,
    CambiarEstadoReservaUseCase, EliminarReservaUseCase,
)
from .detalle_servicio_use_cases import (
    ListarDetallesUseCase, ObtenerDetalleUseCase, AgregarDetalleUseCase,
    ActualizarDetalleUseCase, EliminarDetalleUseCase,
)
from .reporte_use_cases import ObtenerReporteOcupacionUseCase
