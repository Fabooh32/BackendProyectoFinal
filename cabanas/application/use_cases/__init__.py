"""
APPLICATION RING ó Casos de uso
----------------------------------
Un archivo de casos de uso por tabla. Aca vive la LOGICA DE NEGOCIO:
que se hace con cada peticion, en que orden y que reglas se aplican del negocio
Cada caso de uso recibe el repositorio (que puerto usara cada uno; no una
implementacion concreta de cada caso de uso que se encuentra despues) por constructor -> inyeccion de dependencias
(el archivo dependencies injection.py se encarga de inyectar la implementacion del repositorio que se usara en cada caso de uso)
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