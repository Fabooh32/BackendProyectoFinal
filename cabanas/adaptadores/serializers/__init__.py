"""Serializers de la API (capa adaptadores). Un archivo por entidad: entrada (valida) y salida (da forma al JSON)."""

from .huesped import HuespedEntradaSerializer, HuespedSalidaSerializer
from .cabana import CabanaEntradaSerializer, CabanaSalidaSerializer
from .servicio_extra import ServicioExtraEntradaSerializer, ServicioExtraSalidaSerializer
from .reserva import (
    ReservaEntradaSerializer, ReservaSalidaSerializer, CambioEstadoSerializer,
    DetalleAgregarSerializer, DetalleCantidadSerializer, DetalleSalidaSerializer,
)
from .reporte import ReporteOcupacionSerializer, ReporteOcupacionEntradaSerializer
