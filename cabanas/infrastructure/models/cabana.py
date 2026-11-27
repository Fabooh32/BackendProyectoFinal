from django.db import models


class CabanaModel(models.Model):
    id = models.AutoField(primary_key=True, db_column="id_cabana")
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(null=True, blank=True)  # CLOB en Oracle
    capacidad = models.IntegerField()
    valor_noche = models.DecimalField(max_digits=10, decimal_places=2)
    # En Oracle es NUMBER(1) con CHECK (0 o 1); Django lo lee como True/False
    activa = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "cabanas"
        verbose_name = "cabaña"
        verbose_name_plural = "cabañas"

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"