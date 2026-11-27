import django.db.models.expressions
import django.db.models.functions.datetime
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="CabanaModel",
            fields=[
                (
                    "id",
                    models.AutoField(
                        db_column="id_cabana", primary_key=True, serialize=False
                    ),
                ),
                ("codigo", models.CharField(max_length=20, unique=True)),
                ("nombre", models.CharField(max_length=100)),
                ("descripcion", models.TextField(blank=True, null=True)),
                ("capacidad", models.IntegerField()),
                ("valor_noche", models.DecimalField(decimal_places=2, max_digits=10)),
                ("activa", models.BooleanField(default=True)),
            ],
            options={
                "verbose_name": "cabaña",
                "verbose_name_plural": "cabañas",
                "db_table": "cabanas",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="DetalleServicioModel",
            fields=[
                (
                    "pk",
                    models.CompositePrimaryKey(
                        "reserva",
                        "servicio",
                        blank=True,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ("cantidad", models.IntegerField()),
                (
                    "precio_unitario",
                    models.DecimalField(decimal_places=2, max_digits=10),
                ),
                (
                    "subtotal",
                    models.GeneratedField(
                        db_persist=False,
                        expression=django.db.models.expressions.CombinedExpression(
                            models.F("cantidad"), "*", models.F("precio_unitario")
                        ),
                        output_field=models.DecimalField(
                            decimal_places=2, max_digits=12
                        ),
                    ),
                ),
            ],
            options={
                "verbose_name": "línea de servicio",
                "verbose_name_plural": "líneas de servicio",
                "db_table": "detalle_servicio",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="HuespedModel",
            fields=[
                (
                    "id",
                    models.AutoField(
                        db_column="id_huesped", primary_key=True, serialize=False
                    ),
                ),
                ("documento", models.CharField(max_length=20, unique=True)),
                ("nombre", models.CharField(max_length=120)),
                ("email", models.EmailField(max_length=100, unique=True)),
                ("telefono", models.CharField(blank=True, max_length=20, null=True)),
                ("pais", models.CharField(max_length=60)),
                (
                    "fecha_registro",
                    models.DateTimeField(
                        db_default=django.db.models.functions.datetime.Now(),
                        editable=False,
                    ),
                ),
            ],
            options={
                "verbose_name": "huésped",
                "verbose_name_plural": "huéspedes",
                "db_table": "huespedes",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="ReservaModel",
            fields=[
                (
                    "id",
                    models.AutoField(
                        db_column="id_reserva", primary_key=True, serialize=False
                    ),
                ),
                ("fecha_llegada", models.DateField()),
                ("fecha_salida", models.DateField()),
                ("n_personas", models.IntegerField()),
                (
                    "total",
                    models.DecimalField(decimal_places=2, default=0, max_digits=12),
                ),
                (
                    "estado",
                    models.CharField(
                        choices=[
                            ("pendiente", "Pendiente"),
                            ("confirmada", "Confirmada"),
                            ("finalizada", "Finalizada"),
                            ("cancelada", "Cancelada"),
                        ],
                        default="pendiente",
                        max_length=10,
                    ),
                ),
                (
                    "fecha_creacion",
                    models.DateTimeField(
                        db_default=django.db.models.functions.datetime.Now(),
                        editable=False,
                    ),
                ),
            ],
            options={
                "verbose_name": "reserva",
                "verbose_name_plural": "reservas",
                "db_table": "reservas",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="ServicioExtraModel",
            fields=[
                (
                    "id",
                    models.AutoField(
                        db_column="id_servicio", primary_key=True, serialize=False
                    ),
                ),
                ("nombre", models.CharField(max_length=80, unique=True)),
                (
                    "descripcion",
                    models.CharField(blank=True, max_length=200, null=True),
                ),
                ("precio", models.DecimalField(decimal_places=2, max_digits=10)),
            ],
            options={
                "verbose_name": "servicio extra",
                "verbose_name_plural": "servicios extra",
                "db_table": "servicios_extra",
                "managed": False,
            },
        ),
    ]