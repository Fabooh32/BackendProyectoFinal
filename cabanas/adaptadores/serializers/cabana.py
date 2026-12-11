"""Serializers de Cabana (entrada y salida)."""

from rest_framework import serializers

from .base import SerializerEntrada


class CabanaEntradaSerializer(SerializerEntrada):
    codigo = serializers.CharField(max_length=20)
    nombre = serializers.CharField(max_length=100)
    capacidad = serializers.IntegerField(min_value=1, max_value=999)          # NUMBER(3), > 0
    valor_noche = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    activa = serializers.BooleanField(required=False)
    descripcion = serializers.CharField(max_length=1000, required=False, allow_null=True, allow_blank=True)


class CabanaSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    codigo = serializers.CharField()
    nombre = serializers.CharField()
    capacidad = serializers.IntegerField()
    valor_noche = serializers.DecimalField(max_digits=10, decimal_places=2)
    activa = serializers.BooleanField()
    descripcion = serializers.CharField(allow_null=True)
