"""Django busca los modelos de una app en `models.py`. Los modelos reales viven
en infrastructure/models/ (un archivo por tabla); aca solo se importan para que
Django los vea.

Sin este archivo la app queda "sin modelos" para Django: `migrate` no crea los
permisos (add / change / delete / view) de cada tabla y, sin permisos, no se
pueden armar los roles del sistema.
"""

from cabanas.infrastructure.models import (  # noqa: F401
    HuespedModel, CabanaModel, ServicioExtraModel, ReservaModel, DetalleServicioModel,
)
