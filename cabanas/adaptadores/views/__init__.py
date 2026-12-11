"""Vistas de la API (capa adaptadores). Un archivo por entidad."""

from .huespedes import HuespedListCreateView, HuespedDetailView
from .cabanas import CabanaListCreateView, CabanaDetailView
from .servicios_extra import ServicioExtraListCreateView, ServicioExtraDetailView
from .reservas import (
    ReservaListCreateView, ReservaDetailView, DetalleListCreateView, DetalleDetailView,
)
from .reportes import ReporteOcupacionView