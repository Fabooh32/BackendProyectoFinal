"""
Vistas de sesion para el navegador (ver autenticacion.py):
    GET  /api/auth/csrf/    -> {"csrfToken": "..."} (y cookie csrftoken)
    POST /api/auth/login/   -> {"username", "rol", "permisos", ...} (y cookie HttpOnly con el token)
    GET  /api/auth/me/      -> quien soy y con que rol (401 si no hay sesion)
    POST /api/auth/logout/  -> 204, borra el token y la cookie
"""

from django.conf import settings
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from cabanas.adaptadores.seguridad import obtener_rol


def _poner_cookie(response, token_key):
    c = settings.AUTH_COOKIE
    response.set_cookie(
        c["NAME"], token_key,
        max_age=c["MAX_AGE"], path=c["PATH"],
        httponly=True,  # JavaScript NO puede leer esta cookie
        secure=c["SECURE"], samesite=c["SAMESITE"],
    )


def _datos_usuario(usuario):
    return {
        "id": usuario.id,
        "username": usuario.username,
        "nombre": usuario.get_full_name() or usuario.username,
        "rol": obtener_rol(usuario),  # administrador | recepcionista | null
        # Permisos de la app cabanas, ej. "add_huespedmodel". El frontend los usa SOLO para
        # mostrar u ocultar botones; quien realmente decide es el backend (403).
        "permisos": sorted(
            p.split(".", 1)[1] for p in usuario.get_all_permissions() if p.startswith("cabanas.")
        ),
    }


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"csrfToken": get_token(request)})


class LoginView(APIView):
    # Sin autenticacion: una cookie vieja o invalida no debe impedir el login
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AuthTokenSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            # Mismo formato de error que el resto de la API (ver adaptadores/errores.py)
            return Response({"codigo": "credenciales_invalidas", "mensaje": "Usuario o contraseña incorrectos.", "campo": None},
                            status=status.HTTP_400_BAD_REQUEST)

        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)

        response = Response(_datos_usuario(user), status=status.HTTP_200_OK)
        _poner_cookie(response, token.key)
        return response


class MeView(APIView):
    # Sin authentication_classes propias: valen las de settings.py (cookie HttpOnly y,
    # si no hay cookie, el header "Authorization: Token ..." para Postman)
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(_datos_usuario(request.user))


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Borrar el token lo invalida en el servidor, aunque alguien
        # hubiera copiado la cookie
        request.auth.delete()
        response = Response(status=status.HTTP_204_NO_CONTENT)
        c = settings.AUTH_COOKIE
        response.delete_cookie(c["NAME"], path=c["PATH"], samesite=c["SAMESITE"])
        return response
