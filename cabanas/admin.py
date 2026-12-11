"""Panel de administracion (/admin/). Trabaja con la sesion de Django.

Registra las entidades del negocio con columnas utiles, busqueda y filtros.
Reglas de este panel:
- Las RESERVAS son de solo lectura (no se editan campos a mano): se CREAN por la API
    (POST /api/reservas/) y su ESTADO se cambia por la API o con las ACCIONES de este
    panel (Confirmar / Finalizar / Cancelar), que pasan por el mismo caso de uso
    (transiciones y regla «recepcionista no cancela confirmadas»). Si se editaran
    campos aqui, se saltarian las reglas de negocio R1, R2 y R3.
    
- DetalleServicio no se registra aparte: el admin de Django 5.2 no admite
    modelos con clave primaria compuesta. Sus lineas se ven DENTRO de cada reserva.
    
- Que puede hacer cada usuario lo deciden los permisos de su grupo
    (ver `python manage.py crear_roles`): por ejemplo, el recepcionista solo
    puede VER cabanas y servicios, asi que no puede cambiar tarifas.
"""

from django.contrib import admin, messages

from cabanas.adaptadores.seguridad import es_administrador
from cabanas.application.exceptions import (
    NoEncontradoError, ReglaNegocioError, PermisoDenegadoError,
)
from cabanas.application.use_cases import CambiarEstadoReservaUseCase
from cabanas.infrastructure import di
from cabanas.infrastructure.models import (
    HuespedModel, CabanaModel, ServicioExtraModel, ReservaModel,
)

admin.site.site_header = "Cabañas «Bosque Nativo»"
admin.site.site_title = "Bosque Nativo"
admin.site.index_title = "Administración del complejo"


@admin.register(HuespedModel)
class HuespedAdmin(admin.ModelAdmin):
    list_display = ("id", "documento", "nombre", "email", "telefono", "pais")
    list_display_links = ("id", "documento")
    list_filter = ("pais",)
    search_fields = ("documento", "nombre", "email")
    ordering = ("id",)

    def get_readonly_fields(self, request, obj=None):
        if request.user.is_superuser and obj is not None:
            return ("fecha_registro",)

        return ()

    def get_exclude(self, request, obj=None):
        if obj is None or not request.user.is_superuser:
            return ("fecha_registro",)

        return ()


@admin.register(CabanaModel)
class CabanaAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "nombre", "capacidad", "valor_noche", "activa")
    list_display_links = ("id", "codigo")
    list_filter = ("activa", "capacidad")
    search_fields = ("codigo", "nombre")
    ordering = ("codigo",)


@admin.register(ServicioExtraModel)
class ServicioExtraAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "descripcion", "precio")
    list_display_links = ("id", "nombre")
    search_fields = ("nombre", "descripcion")
    ordering = ("nombre",)


@admin.register(ReservaModel)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("id", "huesped", "cabana", "fecha_llegada", "fecha_salida", "n_personas", "total", "estado", "lineas")
    list_display_links = ("id",)
    list_filter = ("estado", "cabana", "fecha_llegada")
    search_fields = ("huesped__nombre", "huesped__documento", "cabana__codigo", "cabana__nombre")
    date_hierarchy = "fecha_llegada"
    ordering = ("-id",)
    list_select_related = ("huesped", "cabana")
    fields = ("huesped", "cabana", "fecha_llegada", "fecha_salida", "n_personas", "total", "estado", "fecha_creacion", "lineas")
    readonly_fields = fields
    actions = ["confirmar", "finalizar", "cancelar"]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("detalles__servicio")

    @admin.display(description="Servicios contratados")
    def lineas(self, obj):
        if obj is None or obj.pk is None:
            return "-"
        texto = ", ".join(
            f"{d.servicio.nombre} x {d.cantidad} = ${d.subtotal:,.0f}".replace(",", ".")
            for d in obj.detalles.all()
        )
        return texto or "Sin servicios extra"
    
    # ---- Acciones de cambio de estado (pasan por el caso de uso, no tocan la tabla directo)
    def has_cambiar_estado_permission(self, request):
        # Mismo permiso que usa la API para cambiar el estado: change_reservamodel
        return request.user.has_perm("cabanas.change_reservamodel")

    def _cambiar_estado(self, request, queryset, nuevo_estado):
        caso_de_uso = CambiarEstadoReservaUseCase(di.get_reserva_repository())
        for reserva in queryset:
            try:
                caso_de_uso.ejecutar(reserva.pk, nuevo_estado, es_administrador=es_administrador(request.user))
                self.message_user(request, f"Reserva {reserva.pk}: ahora está «{nuevo_estado}».", messages.SUCCESS)
            except (NoEncontradoError, ReglaNegocioError, PermisoDenegadoError) as error:
                self.message_user(request, f"Reserva {reserva.pk}: {error}", messages.ERROR)

    @admin.action(description="Confirmar reservas seleccionadas", permissions=["cambiar_estado"])
    def confirmar(self, request, queryset):
        self._cambiar_estado(request, queryset, "confirmada")

    @admin.action(description="Finalizar reservas seleccionadas", permissions=["cambiar_estado"])
    def finalizar(self, request, queryset):
        self._cambiar_estado(request, queryset, "finalizada")

    @admin.action(description="Cancelar reservas seleccionadas", permissions=["cambiar_estado"])
    def cancelar(self, request, queryset):
        self._cambiar_estado(request, queryset, "cancelada")

    # Solo lectura: las reservas se crean y cambian por la API (casos de uso)
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
