"""
Crea los dos roles del sistema (grupos de Django) con sus permisos y un
usuario de prueba por rol. Se puede ejecutar varias veces sin duplicar nada.

    python manage.py crear_roles
    python manage.py crear_roles --password OtraClave123

Antes hay que haber ejecutado `python manage.py migrate`: los permisos
(add / change / delete / view de cada tabla) los crea esa orden.
"""

import os

from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand, CommandError

from cabanas.adaptadores.seguridad import ROL_ADMINISTRADOR, ROL_RECEPCIONISTA

MODELOS = ["huespedmodel", "cabanamodel", "servicioextramodel", "reservamodel", "detalleserviciomodel"]

# rol -> {modelo: acciones permitidas}
PERMISOS = {
    # administrador: permisos para todo
    ROL_ADMINISTRADOR: {m: ["add", "change", "delete", "view"] for m in MODELOS},
    # recepcionista: crea y modifica huespedes y reservas (confirmar = modificar el estado),
    # solo MIRA cabanas y servicios (no cambia tarifas) y no borra nada (limitamos el riesgo de errores o problemas involuntarios)
    ROL_RECEPCIONISTA: {
        "huespedmodel": ["add", "change", "view"],
        "cabanamodel": ["view"],
        "servicioextramodel": ["view"],
        "reservamodel": ["add", "change", "view"],
        "detalleserviciomodel": ["add", "change", "view"],
    },
}

USUARIOS_PRUEBA = {
    "admin_bosque": ROL_ADMINISTRADOR,
    "recepcion_bosque": ROL_RECEPCIONISTA,
}


class Command(BaseCommand):
    help = "Crea los grupos administrador y recepcionista y un usuario de prueba por rol."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password", default=os.getenv("PASSWORD_USUARIOS_PRUEBA", "Bosque2026!"),
            help="Clave de los usuarios de prueba (solo se usa al crearlos).",
        )
        parser.add_argument("--sin-usuarios", action="store_true",
                            help="Crea solo los grupos, sin usuarios de prueba.")

    def handle(self, *args, **opciones):
        for rol, matriz in PERMISOS.items():
            codenames = [f"{accion}_{modelo}" for modelo, acciones in matriz.items() for accion in acciones]
            permisos = Permission.objects.filter(content_type__app_label="cabanas", codename__in=codenames)
            if permisos.count() != len(codenames):
                raise CommandError(
                    "Faltan permisos de la app cabanas. Ejecuta primero: python manage.py migrate"
                )
            grupo, creado = Group.objects.get_or_create(name=rol)
            grupo.permissions.set(permisos)  # deja exactamente estos permisos
            if opciones["verbosity"] > 0:
                self.stdout.write(f"Grupo «{rol}» {'creado' if creado else 'actualizado'} "
                                  f"con {len(codenames)} permisos.")

        if opciones["sin_usuarios"]:
            return

        for username, rol in USUARIOS_PRUEBA.items():
            usuario, creado = User.objects.get_or_create(username=username, defaults={"is_staff": True})
            if creado:
                usuario.set_password(opciones["password"])
            usuario.is_staff = True  # necesario para entrar al panel /admin/
            usuario.save()
            usuario.groups.set([Group.objects.get(name=rol)])   
            if opciones["verbosity"] > 0:
                self.stdout.write(f"Usuario «{username}» ({rol}) {'creado' if creado else 'ya existia'}.")
        if opciones["verbosity"] > 0:
            self.stdout.write(self.style.SUCCESS("Roles listos."))
