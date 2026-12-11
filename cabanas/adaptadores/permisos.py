"""Permisos por rol para la API.

Cada vista declara `modelo = "huespedmodel"` (nombre del modelo Django en minusculas).
El metodo HTTP decide la accion y se consulta el permiso de Django del grupo del usuario:

    GET -> view_<modelo>    POST -> add_<modelo>
    PUT/PATCH -> change_<modelo>    DELETE -> delete_<modelo>

Los permisos de cada rol se definen en `python manage.py crear_roles`.
Sin permiso responde 403 (el handler le da el formato JSON). Superusuario: todo.
Un usuario autenticado sin grupo no tiene permisos, asi que tambien recibe 403.
"""

from rest_framework.permissions import BasePermission

ACCION_POR_METODO = {
    "GET": "view", "HEAD": "view", "OPTIONS": "view",
    "POST": "add", "PUT": "change", "PATCH": "change", "DELETE": "delete",
}


class PermisoPorRol(BasePermission):
    message = "Tu rol no tiene permiso para esta acción."

    def has_permission(self, request, view):
        usuario = request.user
        if not (usuario and usuario.is_authenticated):
            return False  # DRF responde 401 por la clase de autenticacion
        accion = ACCION_POR_METODO.get(request.method)
        modelo = getattr(view, "modelo", None)
        if accion is None or modelo is None:
            return False
        return usuario.has_perm(f"cabanas.{accion}_{modelo}")
