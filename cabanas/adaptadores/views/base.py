"""Clases base de las vistas de la API.

BaseAPIView        autenticacion (cookie o token) + permiso por rol + helpers.
MaestraListView    GET (lista paginada con busqueda/filtros) y POST (crear) de una entidad simple.
MaestraDetailView  GET, PUT, PATCH y DELETE de un registro.

Las vistas SOLO traducen HTTP <-> caso de uso: validan con el serializer, llaman al caso de
uso y devuelven JSON. No tienen reglas de negocio. Los errores NO se capturan aqui: los
traduce el manejador global (adaptadores/errores.py).
"""

from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from cabanas_project.autenticacion import CookieTokenAuthentication
from cabanas.adaptadores.paginacion import PaginacionEstandar
from cabanas.adaptadores.permisos import PermisoPorRol


class BaseAPIView(APIView):
    authentication_classes = [CookieTokenAuthentication, TokenAuthentication]
    permission_classes = [PermisoPorRol]
    modelo = None  # nombre del modelo en minusculas: lo usa PermisoPorRol

    # ---- helpers ----
    def validar(self, serializer_class, datos, parcial=False):
        """Valida el cuerpo de la peticion; si falla, DRF lanza ValidationError (-> 400)."""
        serializer = serializer_class(data=datos, partial=parcial)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def parametro(self, request, nombre, campo):
        """Lee y valida un parametro de la URL (?nombre=valor). Devuelve None si no viene."""
        valor = request.query_params.get(nombre)
        if valor in (None, ""):
            return None
        try:
            return campo.run_validation(valor)
        except serializers.ValidationError as e:
            raise serializers.ValidationError({nombre: e.detail})

    def paginar(self, request, items, serializer_class, contexto=None):
        """Pagina una lista ya filtrada y la serializa: {count, next, previous, results}."""
        paginador = PaginacionEstandar()
        pagina = paginador.paginate_queryset(items, request, view=self)
        datos = serializer_class(pagina, many=True, context=contexto or {}).data
        return paginador.get_paginated_response(datos)


class MaestraListView(BaseAPIView):
    serializer_entrada = None
    serializer_salida = None

    def listar(self, request):
        raise NotImplementedError

    def crear(self, datos):
        raise NotImplementedError

    def get(self, request):
        return self.paginar(request, self.listar(request), self.serializer_salida)

    def post(self, request):
        datos = self.validar(self.serializer_entrada, request.data)
        creado = self.crear(datos)
        return Response(self.serializer_salida(creado).data, status=status.HTTP_201_CREATED)


class MaestraDetailView(BaseAPIView):
    serializer_entrada = None
    serializer_salida = None

    def obtener(self, pk):
        raise NotImplementedError

    def actualizar(self, pk, datos):
        raise NotImplementedError

    def eliminar(self, pk):
        raise NotImplementedError

    def get(self, request, pk):
        return Response(self.serializer_salida(self.obtener(pk)).data)

    def put(self, request, pk):
        datos = self.validar(self.serializer_entrada, request.data)
        return Response(self.serializer_salida(self.actualizar(pk, datos)).data)

    def patch(self, request, pk):
        datos = self.validar(self.serializer_entrada, request.data, parcial=True)
        return Response(self.serializer_salida(self.actualizar(pk, datos)).data)

    def delete(self, request, pk):
        self.eliminar(pk)
        return Response(status=status.HTTP_204_NO_CONTENT)
