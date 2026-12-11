"""Rutas de la API del negocio (se montan bajo /api/ en cabanas_project/urls.py).

Recursos en plural y sin verbos; el verbo lo pone el metodo HTTP.
"""

from django.urls import path

from . import views

urlpatterns = [
    path("huespedes/", views.HuespedListCreateView.as_view(), name="huesped-list"),
    path("huespedes/<int:pk>/", views.HuespedDetailView.as_view(), name="huesped-detail"),

    path("cabanas/", views.CabanaListCreateView.as_view(), name="cabana-list"),
    path("cabanas/<int:pk>/", views.CabanaDetailView.as_view(), name="cabana-detail"),

    path("servicios-extra/", views.ServicioExtraListCreateView.as_view(), name="servicio-list"),
    path("servicios-extra/<int:pk>/", views.ServicioExtraDetailView.as_view(), name="servicio-detail"),

    path("reservas/", views.ReservaListCreateView.as_view(), name="reserva-list"),
    path("reservas/<int:pk>/", views.ReservaDetailView.as_view(), name="reserva-detail"),
    path("reservas/<int:pk>/detalles/", views.DetalleListCreateView.as_view(), name="detalle-list"),
    path("reservas/<int:pk>/detalles/<int:servicio_id>/", views.DetalleDetailView.as_view(), name="detalle-detail"),

    path("reportes/ocupacion/", views.ReporteOcupacionView.as_view(), name="reporte-ocupacion"),
]
