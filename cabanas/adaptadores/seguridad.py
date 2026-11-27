"""Roles del sistema. Un rol es un GRUPO de Django (se crean con
`python manage.py crear_roles`).

    administrador : todo
    recepcionista : crea y confirma reservas; no cancela confirmadas ni cambia tarifas
                    (tarifas = valor_noche de las cabanas y precio de los servicios extra)

El superusuario cuenta como administrador.
"""

ROL_ADMINISTRADOR = "administrador"
ROL_RECEPCIONISTA = "recepcionista"


def obtener_rol(usuario):
    """Devuelve 'administrador', 'recepcionista' o None (usuario sin rol)."""
    if usuario.is_superuser:
        return ROL_ADMINISTRADOR
    nombres = set(usuario.groups.values_list("name", flat=True))
    if ROL_ADMINISTRADOR in nombres:
        return ROL_ADMINISTRADOR
    if ROL_RECEPCIONISTA in nombres:
        return ROL_RECEPCIONISTA
    return None


def es_administrador(usuario):
    return obtener_rol(usuario) == ROL_ADMINISTRADOR
