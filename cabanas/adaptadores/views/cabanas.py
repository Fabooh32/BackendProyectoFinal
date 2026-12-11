"""Vistas de Cabana:  /api/cabanas/  y  /api/cabanas/<id>/"""

from rest_framework import serializers

from cabanas.application.use_cases import (
    ListarCabanasUseCase, ObtenerCabanaUseCase, CrearCabanaUseCase,
    ActualizarCabanaUseCase, EliminarCabanaUseCase,
)
from cabanas.infrastructure import di
from cabanas.adaptadores.serializers import CabanaEntradaSerializer, CabanaSalidaSerializer
from .base import MaestraListView, MaestraDetailView


class _Config:
    modelo = "cabanamodel"
    serializer_entrada = CabanaEntradaSerializer
    serializer_salida = CabanaSalidaSerializer


class CabanaListCreateView(_Config, MaestraListView):
    def listar(self, request):
        # ?buscar=lenga   ?activa=true   ?capacidad_min=4
        return ListarCabanasUseCase(di.get_cabana_repository()).ejecutar(
            buscar=request.query_params.get("buscar"),
            activa=self.parametro(request, "activa", serializers.BooleanField()),
            capacidad_min=self.parametro(request, "capacidad_min", serializers.IntegerField(min_value=1)),
        )

    def crear(self, datos):
        return CrearCabanaUseCase(di.get_cabana_repository()).ejecutar(datos)


class CabanaDetailView(_Config, MaestraDetailView):
    def obtener(self, pk):
        return ObtenerCabanaUseCase(di.get_cabana_repository()).ejecutar(pk)

    def actualizar(self, pk, datos):
        return ActualizarCabanaUseCase(di.get_cabana_repository()).ejecutar(pk, datos)

    def eliminar(self, pk):
        EliminarCabanaUseCase(di.get_cabana_repository()).ejecutar(pk)
