"""Manejador GLOBAL de errores de la API (settings: REST_FRAMEWORK["EXCEPTION_HANDLER"]).

Todo error sale con el MISMO formato JSON, venga de donde venga:

    {
      "codigo":  "validacion",            # texto corto y estable, para que el frontend decida
      "mensaje": "El campo email no es valido",
      "campo":   "email",                 # dato que causo el error, o null
      "errores": [ {"campo": "email", "mensaje": "..."} ]   # solo en validacion (400)
    }

Traduccion de las excepciones de la capa application (que no saben de HTTP):

    NoEncontradoError   -> 404  no_encontrado
    DuplicadoError      -> 409  duplicado
    ReglaNegocioError   -> 409  regla_negocio     (R1, R2, R3, estados, borrados protegidos)
    PermisoDenegadoError-> 403  permiso_denegado
    IntegrityError (BD) -> 409  conflicto         (red de seguridad: ultima defensa)

Y las de DRF: 400 validacion/peticion_invalida, 401 no_autenticado, 403 prohibido,
404 no_encontrado, 405 metodo_no_permitido. Un error realmente inesperado sigue
siendo 500 (no se esconde un bug), pero nunca por una regla de negocio.
"""

from django.db import IntegrityError
from django.http import Http404
from rest_framework import exceptions as drf
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from cabanas.application import exceptions as exc


def _cuerpo(codigo, mensaje, campo=None, errores=None):
    cuerpo = {"codigo": codigo, "mensaje": mensaje, "campo": campo}
    if errores is not None:
        cuerpo["errores"] = errores
    return cuerpo


def _aplanar(detalle, prefijo=""):
    """Convierte el detalle de errores de DRF (dicts/listas anidados) en una lista
    plana [{"campo": "detalles[0].cantidad", "mensaje": "..."}]."""
    salida = []
    if isinstance(detalle, dict):
        for clave, valor in detalle.items():
            if str(clave).isdigit() and prefijo:       # posicion dentro de una lista anidada
                ruta = f"{prefijo}[{clave}]"
            else:
                ruta = f"{prefijo}.{clave}" if prefijo else str(clave)
            salida += _aplanar(valor, ruta)
    elif isinstance(detalle, (list, tuple)):
        for i, valor in enumerate(detalle):
            if isinstance(valor, (dict, list, tuple)):
                salida += _aplanar(valor, f"{prefijo}[{i}]")
            else:
                salida.append({"campo": prefijo or None, "mensaje": str(valor)})
    else:
        salida.append({"campo": prefijo or None, "mensaje": str(detalle)})
    return salida


def manejador_de_errores(error, contexto):
    # --- 1. Errores del negocio (application)
    if isinstance(error, exc.NoEncontradoError):
        return Response(_cuerpo("no_encontrado", str(error)), status=404)
    if isinstance(error, exc.DuplicadoError):
        return Response(_cuerpo("duplicado", str(error), getattr(error, "campo", None)), status=409)
    if isinstance(error, exc.ReglaNegocioError):
        return Response(_cuerpo("regla_negocio", str(error), getattr(error, "campo", None)), status=409)
    if isinstance(error, exc.PermisoDenegadoError):
        return Response(_cuerpo("permiso_denegado", str(error)), status=403)
    if isinstance(error, IntegrityError):
        return Response(_cuerpo(
            "conflicto", "La operación choca con datos existentes (dato repetido o en uso)."), status=409)

    # --- 2. Errores de DRF y de Django
    if isinstance(error, Http404):
        error = drf.NotFound()
    respuesta = drf_exception_handler(error, contexto)
    if respuesta is None:
        return None  # error inesperado: Django responde 500 (y deja el log)

    if isinstance(error, drf.ValidationError):
        errores = _aplanar(error.detail)
        primero = errores[0] if errores else {"campo": None, "mensaje": "Datos inválidos"}
        mensaje = primero["mensaje"] if len(errores) == 1 else f"Hay {len(errores)} datos inválidos"
        respuesta.data = _cuerpo("validacion", mensaje, primero["campo"], errores)
        return respuesta

    codigos = {
        drf.NotAuthenticated: "no_autenticado", drf.AuthenticationFailed: "no_autenticado",
        drf.PermissionDenied: "prohibido", drf.NotFound: "no_encontrado",
        drf.MethodNotAllowed: "metodo_no_permitido", drf.ParseError: "peticion_invalida",
        drf.UnsupportedMediaType: "peticion_invalida", drf.Throttled: "demasiadas_peticiones",
    }
    codigo = next((c for tipo, c in codigos.items() if isinstance(error, tipo)), "error")
    respuesta.data = _cuerpo(codigo, str(error.detail))
    return respuesta
