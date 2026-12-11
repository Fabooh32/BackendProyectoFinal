"""Serializers de ServicioExtra (entrada y salida)."""

from rest_framework import serializers

from .base import SerializerEntrada


class ServicioExtraEntradaSerializer(SerializerEntrada):
    nombre = serializers.CharField(max_length=80)
    precio = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    descripcion = serializers.CharField(max_length=200, required=False, allow_null=True, allow_blank=True)


class ServicioExtraSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nombre = serializers.CharField()
    precio = serializers.DecimalField(max_digits=10, decimal_places=2)
    descripcion = serializers.CharField(allow_null=True)
