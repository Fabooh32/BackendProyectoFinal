"""Serializers de Reserva y de sus lineas (DetalleServicio).

SALIDA de la reserva: trae los detalles ANIDADOS y, ademas de los ids, los NOMBRES de lo
relacionado (huesped, cabana, servicio). Las entidades solo guardan ids, asi que la vista
pasa en el `context` unos diccionarios id -> nombre (ver views/reservas.py).
"""

from rest_framework import serializers

from cabanas.domain.entities import ESTADOS_RESERVA
from .base import SerializerEntrada


# ---------------- Entrada ----------------
class DetalleEntradaSerializer(SerializerEntrada):
    """Una linea al CREAR la reserva. El precio NO se recibe: lo pone el sistema."""
    servicio_id = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField(min_value=1, max_value=999)


class ReservaEntradaSerializer(SerializerEntrada):
    huesped_id = serializers.IntegerField(min_value=1)
    cabana_id = serializers.IntegerField(min_value=1)
    fecha_llegada = serializers.DateField()
    fecha_salida = serializers.DateField()
    n_personas = serializers.IntegerField(min_value=1, max_value=999)
    detalles = DetalleEntradaSerializer(many=True, required=False)

    def validate(self, datos):
        # Solo coherencia de la FORMA; R1, R2 y R3 las valida el caso de uso
        if datos["fecha_salida"] <= datos["fecha_llegada"]:
            raise serializers.ValidationError(
                {"fecha_salida": ["La fecha de salida debe ser posterior a la de llegada"]})
        servicios = [d["servicio_id"] for d in datos.get("detalles", [])]
        if len(servicios) != len(set(servicios)):
            raise serializers.ValidationError(
                {"detalles": ["Un servicio no puede repetirse en la misma reserva"]})
        datos.setdefault("detalles", [])
        return datos


class CambioEstadoSerializer(SerializerEntrada):
    estado = serializers.ChoiceField(choices=ESTADOS_RESERVA)


class DetalleAgregarSerializer(DetalleEntradaSerializer):
    """POST /reservas/<id>/detalles/ : servicio + cantidad."""


class DetalleCantidadSerializer(SerializerEntrada):
    """PUT/PATCH /reservas/<id>/detalles/<servicio_id>/ : solo cambia la cantidad."""
    cantidad = serializers.IntegerField(min_value=1, max_value=999)


# ---------------- Salida ----------------
class DetalleSalidaSerializer(serializers.Serializer):
    reserva_id = serializers.IntegerField()
    servicio_id = serializers.IntegerField()
    servicio_nombre = serializers.SerializerMethodField()
    cantidad = serializers.IntegerField()
    precio_unitario = serializers.DecimalField(max_digits=10, decimal_places=2)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2)

    def get_servicio_nombre(self, detalle):
        return self.context.get("servicios", {}).get(detalle.servicio_id)


class ReservaSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    huesped_id = serializers.IntegerField()
    huesped_nombre = serializers.SerializerMethodField()
    cabana_id = serializers.IntegerField()
    cabana_codigo = serializers.SerializerMethodField()
    cabana_nombre = serializers.SerializerMethodField()
    fecha_llegada = serializers.DateField()
    fecha_salida = serializers.DateField()
    noches = serializers.IntegerField()
    n_personas = serializers.IntegerField()
    estado = serializers.CharField()
    total = serializers.DecimalField(max_digits=12, decimal_places=2)
    fecha_creacion = serializers.DateTimeField(allow_null=True)
    detalles = DetalleSalidaSerializer(many=True)

    def get_huesped_nombre(self, reserva):
        return self.context.get("huespedes", {}).get(reserva.huesped_id)

    def get_cabana_codigo(self, reserva):
        return self.context.get("cabanas", {}).get(reserva.cabana_id, (None, None))[0]

    def get_cabana_nombre(self, reserva):
        return self.context.get("cabanas", {}).get(reserva.cabana_id, (None, None))[1]
