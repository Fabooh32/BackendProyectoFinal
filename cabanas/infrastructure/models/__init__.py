"""
Modelos de Django ORM: un archivo por tabla. Es el detalle de persistencia - la UNICA parte del proyecto
que sabe que existe Oracle. Solo se usan aca dentro (infrastructure/)
y en admin.py; el resto de la app solo conoce las entidades de
domain/entities/. Con esto se logra que la logica de negocio no dependa de Django ni de Oracle, aislando la logica de negocio de la infraestructura. 
Por eso se llaman "puertos" a los repositorios: son interfaces que definen el contrato de persistencia;
y las implementaciones concretas (Django ORM + Oracle) viven en infrastructure/models/ y se inyectan en los casos de uso.

Todas las tablas YA EXISTEN en tu esquema de Oracle (las crea el
script sql/01_crear_tablas.sql, no Django): managed = False hace que
las migraciones no las creen, modifiquen ni borren. db_table dice el
nombre exacto de cada tabla.

Se importan todos aca para que Django los registre.
"""

from .huesped import HuespedModel
from .cabana import CabanaModel
from .servicio_extra import ServicioExtraModel
from .reserva import ReservaModel
from .detalle_servicio import DetalleServicioModel
