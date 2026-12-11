"""Vistas de Huesped:  /api/huespedes/  y  /api/huespedes/<id>/"""

from cabanas.application.use_cases import (
    ListarHuespedesUseCase, ObtenerHuespedUseCase, CrearHuespedUseCase,
    ActualizarHuespedUseCase, EliminarHuespedUseCase,
)
from cabanas.infrastructure import di
from cabanas.adaptadores.serializers import HuespedEntradaSerializer, HuespedSalidaSerializer
from .base import MaestraListView, MaestraDetailView


class _Config:
    modelo = "huespedmodel"
    serializer_entrada = HuespedEntradaSerializer
    serializer_salida = HuespedSalidaSerializer


class HuespedListCreateView(_Config, MaestraListView):
    def listar(self, request):
        # Busqueda: ?buscar=maria (documento, nombre o email). Filtro: ?pais=Chile
        return ListarHuespedesUseCase(di.get_huesped_repository()).ejecutar(
            buscar=request.query_params.get("buscar"), pais=request.query_params.get("pais"))

    def crear(self, datos):
        return CrearHuespedUseCase(di.get_huesped_repository()).ejecutar(datos)


class HuespedDetailView(_Config, MaestraDetailView):
    def obtener(self, pk):
        return ObtenerHuespedUseCase(di.get_huesped_repository()).ejecutar(pk)

    def actualizar(self, pk, datos):
        return ActualizarHuespedUseCase(di.get_huesped_repository()).ejecutar(pk, datos)

    def eliminar(self, pk):
        EliminarHuespedUseCase(di.get_huesped_repository()).ejecutar(pk)
