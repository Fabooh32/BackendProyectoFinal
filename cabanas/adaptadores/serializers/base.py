"""Piezas comunes de los serializers.

Se usan serializers.Serializer normales (NO ModelSerializer): el serializer solo
valida la forma del dato que llega (tipos, largos, rangos, formato) y da forma al
JSON que sale. Las reglas de negocio (unicos, R1-R3, estados) viven en los casos
de uso. Asi la capa web no depende de los modelos de Django/Oracle.
"""

import re

from rest_framework import serializers

_RUT = re.compile(r"^(\d{1,2})\.?(\d{3})\.?(\d{3})-([\dkK])$")
_PASAPORTE = re.compile(r"^[A-Za-z0-9]{5,20}$")


def _digito_verificador(cuerpo: str) -> str:
    """Modulo 11 del RUT chileno: multiplicadores 2..7 de derecha a izquierda."""
    suma = sum(int(d) * m for d, m in zip(reversed(cuerpo), [2, 3, 4, 5, 6, 7] * 3))
    resto = 11 - suma % 11
    return "0" if resto == 11 else "K" if resto == 10 else str(resto)


def validar_documento(valor: str) -> str:
    """RUT chileno (con digito verificador correcto) o pasaporte alfanumerico de 5 a 20
    caracteres. Devuelve el documento normalizado (RUT sin puntos y con K mayuscula)."""
    valor = valor.strip()
    m = _RUT.match(valor)
    if m:
        cuerpo, dv = m.group(1) + m.group(2) + m.group(3), m.group(4).upper()
        if _digito_verificador(cuerpo) != dv:
            raise serializers.ValidationError("El RUT no es válido (dígito verificador incorrecto)")
        return f"{cuerpo}-{dv}"
    if _PASAPORTE.match(valor):
        return valor.upper()
    raise serializers.ValidationError(
        "Debe ser un RUT (ej. 15234567-4) o un pasaporte de 5 a 20 letras/números"
    )


class VaciosANullMixin:
    """Un campo OPCIONAL enviado como "" se trata como null (la base guarda NULL,
    no un texto vacio). Pensado para formularios que mandan "" en vez de omitir el campo."""

    def to_internal_value(self, data):
        if hasattr(data, "items"):
            data = {k: (None if v == "" and k in self._opcionales() else v) for k, v in data.items()}
        return super().to_internal_value(data)

    def _opcionales(self):
        return {n for n, f in self.fields.items() if not f.required or f.allow_null}


class SerializerEntrada(VaciosANullMixin, serializers.Serializer):
    """Base de los serializers de ENTRADA: ademas rechaza campos desconocidos para que un
    error de tipeo (ej. «capacida») no se ignore en silencio."""

    def to_internal_value(self, data):
        if hasattr(data, "keys"):
            desconocidos = set(data.keys()) - set(self.fields)
            if desconocidos:
                raise serializers.ValidationError({
                    c: ["Campo no reconocido"] for c in sorted(desconocidos)
                })
        return super().to_internal_value(data)

    def create(self, validated_data):  # pragma: no cover - no se usa
        raise NotImplementedError

    def update(self, instance, validated_data):  # pragma: no cover - no se usa
        raise NotImplementedError
