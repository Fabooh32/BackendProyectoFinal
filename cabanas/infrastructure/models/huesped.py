from django.db import models
from django.db.models.functions import Now


class HuespedModel(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_huesped")
    documento = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=120)
    email = models.EmailField(max_length=100, unique=True)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    pais = models.CharField(max_length=60)
    fecha_registro = models.DateTimeField(db_default=Now(), editable=False)

    class Meta:
        managed = False
        db_table = "huespedes"
        verbose_name = "huésped"
        verbose_name_plural = "huéspedes"

    def __str__(self):
        return f"{self.nombre} ({self.documento})"