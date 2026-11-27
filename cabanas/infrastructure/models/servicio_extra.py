from django.db import models


class ServicioExtraModel(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_servicio")
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.CharField(max_length=200, null=True, blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = "servicios_extra"
        verbose_name = "servicio extra"
        verbose_name_plural = "servicios extra"

    def __str__(self):
        return self.nombre
