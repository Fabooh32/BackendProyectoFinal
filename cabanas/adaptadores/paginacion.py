"""Paginacion de los listados: ?page=2&page_size=5 (por defecto 10 por pagina, maximo 100).

Respuesta: {"count": total, "next": url|null, "previous": url|null, "results": [...]}.
"""

from rest_framework.pagination import PageNumberPagination


class PaginacionEstandar(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100
