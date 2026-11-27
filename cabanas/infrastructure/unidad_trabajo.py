from django.db import router, transaction

from cabanas.domain.repositories import UnidadDeTrabajo
from cabanas.infrastructure.models import ReservaModel


class DjangoUnidadDeTrabajo(UnidadDeTrabajo):
    """Transaccion sobre la base del negocio (Oracle). El router decide cual es."""

    def atomico(self):
        return transaction.atomic(using=router.db_for_write(ReservaModel))
