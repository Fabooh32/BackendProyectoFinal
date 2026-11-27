from django.db import models
from django.db.models.functions import Now

from .huesped import HuespedModel
from .cabana import CabanaModel


class ReservaModel(models.Model):
    # En Oracle es un VARCHAR2 con CHECK; en Django, CharField + choices
    ESTADOS = [
        ("pendiente", "Pendiente"), ("confirmada", "Confirmada"),
        ("finalizada", "Finalizada"), ("cancelada", "Cancelada"),
    ]

    id = models.AutoField(primary_key=True, db_column="id_reserva")
    # Claves foraneas: la columna real es id_huesped / id_cabana.
    # PROTECT = no se puede borrar un huesped o una cabana que tenga reservas
    # (igual que en Oracle).
    huesped = models.ForeignKey(
        HuespedModel, on_delete=models.PROTECT, db_column="id_huesped", related_name="reservas",
    )
    cabana = models.ForeignKey(
        CabanaModel, on_delete=models.PROTECT, db_column="id_cabana", related_name="reservas",
    )
    fecha_llegada = models.DateField()
    fecha_salida = models.DateField()
    n_personas = models.IntegerField()
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    estado = models.CharField(max_length=10, choices=ESTADOS, default="pendiente")
    fecha_creacion = models.DateTimeField(db_default=Now(), editable=False)

    class Meta:
        managed = False
        db_table = "reservas"
        verbose_name = "reserva"
        verbose_name_plural = "reservas"

    def __str__(self):
        return f"Reserva {self.id} - {self.estado}"