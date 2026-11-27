"""Rutas del proyecto: panel de administracion y API (todo bajo /api/)."""

from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

from .auth_views import CsrfView, LoginView, MeView, LogoutView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("cabanas.adaptadores.urls")),
    # Login para el navegador: deja el token en una cookie HttpOnly
    path("api/auth/csrf/", CsrfView.as_view(), name="auth-csrf"),
    path("api/auth/login/", LoginView.as_view(), name="auth-login"),
    path("api/auth/me/", MeView.as_view(), name="auth-me"),
    path("api/auth/logout/", LogoutView.as_view(), name="auth-logout"),
    # Para Postman/curl: POST {"username": "...", "password": "..."} -> devuelve {"token": "..."}
    path("api/token/", obtain_auth_token, name="api-token"),
]