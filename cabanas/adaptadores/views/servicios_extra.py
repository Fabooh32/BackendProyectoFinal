"""Vistas de ServicioExtra:  /api/servicios-extra/  y  /api/servicios-extra/<id>/"""

from rest_framework import serializers

from cabanas.application.use_cases import (
    ListarServiciosExtraUseCase, ObtenerServicioExtraUseCase, CrearServicioExtraUseCase,
    ActualizarServicioExtraUseCase, EliminarServicioExtraUseCase,
)
from cabanas.infrastructure import di
from cabanas.adaptadores.serializers import ServicioExtraEntradaSerializer, ServicioExtraSalidaSerializer
from .base import MaestraListView, MaestraDetailView


class _Config:
    modelo = "servicioextramodel"
    serializer_entrada = ServicioExtraEntradaSerializer
    serializer_salida = ServicioExtraSalidaSerializer


class ServicioExtraListCreateView(_Config, MaestraListView):
    def listar(self, request):
        # ?buscar=tinaja   ?precio_max=20000
        return ListarServiciosExtraUseCase(di.get_servicio_extra_repository()).ejecutar(
            buscar=request.query_params.get("buscar"),
            precio_max=self.parametro(
                request, "precio_max", serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)),
        )

    def crear(self, datos):
        return CrearServicioExtraUseCase(di.get_servicio_extra_repository()).ejecutar(datos)


class ServicioExtraDetailView(_Config, MaestraDetailView):
    def obtener(self, pk):
        return ObtenerServicioExtraUseCase(di.get_servicio_extra_repository()).ejecutar(pk)

    def actualizar(self, pk, datos):
        return ActualizarServicioExtraUseCase(di.get_servicio_extra_repository()).ejecutar(pk, datos)

    def eliminar(self, pk):
        EliminarServicioExtraUseCase(di.get_servicio_extra_repository()).ejecutar(pk)
