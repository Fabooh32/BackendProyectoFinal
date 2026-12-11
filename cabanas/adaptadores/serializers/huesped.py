"""Serializers de Huesped: uno de ENTRADA (valida lo que llega) y uno de SALIDA (da forma al JSON)."""

from rest_framework import serializers

from .base import SerializerEntrada, validar_documento


class HuespedEntradaSerializer(SerializerEntrada):
    documento = serializers.CharField(max_length=20)       # RUT o pasaporte
    nombre = serializers.CharField(max_length=120)
    email = serializers.EmailField(max_length=100)
    pais = serializers.CharField(max_length=60)
    telefono = serializers.CharField(max_length=20, required=False, allow_null=True, allow_blank=True)

    def validate_documento(self, valor):
        return validar_documento(valor)


class HuespedSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    documento = serializers.CharField()
    nombre = serializers.CharField()
    email = serializers.EmailField()
    pais = serializers.CharField()
    telefono = serializers.CharField(allow_null=True)
    fecha_registro = serializers.DateTimeField(allow_null=True)
