"""Serializer de SALIDA del reporte de ocupacion (el calculo lo hace el caso de uso)."""

from rest_framework import serializers


class OcupacionCabanaSerializer(serializers.Serializer):
    cabana_id = serializers.IntegerField()
    codigo = serializers.CharField()
    nombre = serializers.CharField()
    reservas = serializers.IntegerField()
    noches_ocupadas = serializers.IntegerField()
    noches_mes = serializers.IntegerField()
    porcentaje_ocupacion = serializers.DecimalField(max_digits=5, decimal_places=2)


class ReporteOcupacionSerializer(serializers.Serializer):
    mes = serializers.CharField()
    noches_mes = serializers.IntegerField()
    cabanas = OcupacionCabanaSerializer(many=True)
    total_noches_ocupadas = serializers.IntegerField()
    total_noches_disponibles = serializers.IntegerField()
    porcentaje_ocupacion_total = serializers.DecimalField(max_digits=5, decimal_places=2)


class ReporteOcupacionEntradaSerializer(serializers.Serializer):
    """Valida el parametro ?mes=MM-AAAA de la URL."""
    mes = serializers.RegexField(r"^(0[1-9]|1[0-2])-\d{4}$", error_messages={
        "invalid": "Use el formato MM-AAAA (ejemplo: 12-2026)",
        "required": "Indique el mes: ?mes=MM-AAAA"})
