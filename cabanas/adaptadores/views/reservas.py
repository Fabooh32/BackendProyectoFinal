"""Vistas de Reserva (entidad principal) y de sus lineas de servicio.

    GET/POST          /api/reservas/                                   listar (filtros) / crear CON detalles
    GET/PATCH/DELETE  /api/reservas/<id>/                              ver / cambiar de estado / eliminar (solo pendiente)
    GET/POST          /api/reservas/<id>/detalles/                     lineas de la reserva / agregar una
    GET/PATCH/DELETE  /api/reservas/<id>/detalles/<servicio_id>/       ver / cambiar cantidad / quitar

Aqui se CONECTA la regla de rol: al cambiar el estado se le pasa al caso de uso
`es_administrador(request.user)`; si un recepcionista intenta cancelar una reserva
confirmada, el caso de uso lanza CancelacionNoPermitidaError y el manejador responde 403.
"""

from datetime import date

from rest_framework import serializers, status
from rest_framework.response import Response

from cabanas.application.use_cases import (
    ListarReservasUseCase, ObtenerReservaUseCase, CrearReservaUseCase,
    CambiarEstadoReservaUseCase, EliminarReservaUseCase,
    ListarHuespedesUseCase, ListarCabanasUseCase, ListarServiciosExtraUseCase,
    ListarDetallesUseCase, ObtenerDetalleUseCase, AgregarDetalleUseCase,
    ActualizarDetalleUseCase, EliminarDetalleUseCase,
)
from cabanas.infrastructure import di
from cabanas.adaptadores.seguridad import es_administrador
from cabanas.adaptadores.serializers import (
    ReservaEntradaSerializer, ReservaSalidaSerializer, CambioEstadoSerializer,
    DetalleAgregarSerializer, DetalleCantidadSerializer, DetalleSalidaSerializer,
)
from .base import BaseAPIView


def _contexto():
    """Diccionarios id -> nombre para que el JSON de salida lleve los nombres
    de huesped, cabana y servicio (no solo sus ids)."""
    return {
        "huespedes": {h.id: h.nombre for h in ListarHuespedesUseCase(di.get_huesped_repository()).ejecutar()},
        "cabanas": {c.id: (c.codigo, c.nombre) for c in ListarCabanasUseCase(di.get_cabana_repository()).ejecutar()},
        "servicios": {s.id: s.nombre for s in ListarServiciosExtraUseCase(di.get_servicio_extra_repository()).ejecutar()},
    }


def _responder(reserva, codigo=status.HTTP_200_OK):
    return Response(ReservaSalidaSerializer(reserva, context=_contexto()).data, status=codigo)


class ReservaListCreateView(BaseAPIView):
    modelo = "reservamodel"

    def get(self, request):
        # Filtros: ?estado=pendiente  ?cabana=2  ?huesped=5  ?desde=2026-12-01  ?hasta=2026-12-31
        reservas = ListarReservasUseCase(di.get_reserva_repository()).ejecutar(
            estado=request.query_params.get("estado") or None,
            cabana_id=self.parametro(request, "cabana", serializers.IntegerField(min_value=1)),
            huesped_id=self.parametro(request, "huesped", serializers.IntegerField(min_value=1)),
            desde=self.parametro(request, "desde", serializers.DateField()),
            hasta=self.parametro(request, "hasta", serializers.DateField()),
        )
        return self.paginar(request, reservas, ReservaSalidaSerializer, _contexto())

    def post(self, request):
        datos = self.validar(ReservaEntradaSerializer, request.data)
        reserva = CrearReservaUseCase(
            di.get_reserva_repository(), di.get_huesped_repository(),
            di.get_cabana_repository(), di.get_servicio_extra_repository(),
        ).ejecutar(datos)
        return _responder(reserva, status.HTTP_201_CREATED)


class ReservaDetailView(BaseAPIView):
    modelo = "reservamodel"

    def get(self, request, pk):
        return _responder(ObtenerReservaUseCase(di.get_reserva_repository()).ejecutar(pk))

    def _cambiar_estado(self, request, pk):
        datos = self.validar(CambioEstadoSerializer, request.data)
        reserva = CambiarEstadoReservaUseCase(di.get_reserva_repository()).ejecutar(
            pk, datos["estado"], es_administrador=es_administrador(request.user))
        return _responder(reserva)

    # Una reserva "se actualiza" cambiando su estado: PUT y PATCH hacen lo mismo
    put = patch = _cambiar_estado

    def delete(self, request, pk):
        EliminarReservaUseCase(di.get_reserva_repository()).ejecutar(pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


class DetalleListCreateView(BaseAPIView):
    modelo = "detalleserviciomodel"

    def get(self, request, pk):
        detalles = ListarDetallesUseCase(
            di.get_detalle_servicio_repository(), di.get_reserva_repository()).ejecutar(pk)
        return self.paginar(request, detalles, DetalleSalidaSerializer, _contexto())

    def post(self, request, pk):
        datos = self.validar(DetalleAgregarSerializer, request.data)
        detalle = AgregarDetalleUseCase(
            di.get_detalle_servicio_repository(), di.get_reserva_repository(),
            di.get_servicio_extra_repository(), di.get_unidad_trabajo(),
        ).ejecutar(pk, datos["servicio_id"], datos["cantidad"])
        return Response(DetalleSalidaSerializer(detalle, context=_contexto()).data,
                        status=status.HTTP_201_CREATED)


class DetalleDetailView(BaseAPIView):
    modelo = "detalleserviciomodel"

    def get(self, request, pk, servicio_id):
        detalle = ObtenerDetalleUseCase(di.get_detalle_servicio_repository()).ejecutar(pk, servicio_id)
        return Response(DetalleSalidaSerializer(detalle, context=_contexto()).data)

    def _cambiar_cantidad(self, request, pk, servicio_id):
        datos = self.validar(DetalleCantidadSerializer, request.data)
        detalle = ActualizarDetalleUseCase(
            di.get_detalle_servicio_repository(), di.get_reserva_repository(), di.get_unidad_trabajo(),
        ).ejecutar(pk, servicio_id, datos["cantidad"])
        return Response(DetalleSalidaSerializer(detalle, context=_contexto()).data)

    put = patch = _cambiar_cantidad

    def delete(self, request, pk, servicio_id):
        EliminarDetalleUseCase(
            di.get_detalle_servicio_repository(), di.get_reserva_repository(), di.get_unidad_trabajo(),
        ).ejecutar(pk, servicio_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
