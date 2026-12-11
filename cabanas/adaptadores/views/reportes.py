"""Reporte de ocupacion:  GET /api/reportes/ocupacion/?mes=12-2026

La vista solo valida el parametro y llama al caso de uso; el calculo esta en
application/use_cases/reporte_use_cases.py. Se exige poder VER reservas.
"""

from rest_framework.response import Response

from cabanas.application.use_cases import ObtenerReporteOcupacionUseCase
from cabanas.infrastructure import di
from cabanas.adaptadores.serializers import ReporteOcupacionSerializer, ReporteOcupacionEntradaSerializer
from .base import BaseAPIView


class ReporteOcupacionView(BaseAPIView):
    modelo = "reservamodel"

    def get(self, request):
        datos = self.validar(ReporteOcupacionEntradaSerializer, request.query_params)
        mes, anio = (int(x) for x in datos["mes"].split("-"))
        reporte = ObtenerReporteOcupacionUseCase(
            di.get_reserva_repository(), di.get_cabana_repository()).ejecutar(anio, mes)
        return Response(ReporteOcupacionSerializer(reporte).data)
