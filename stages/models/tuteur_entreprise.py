from django.conf import settings
from django.db import models

from .entreprise import Entreprise
from .personne import Personne


class TuteurEntreprise(Personne):
    """La personne qui encadre le stagiaire dans l'entreprise."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=False
    )
    entreprise = models.ForeignKey(
        Entreprise, on_delete=models.PROTECT, related_name="tuteurs"
    )

    class Meta(Personne.Meta):
        verbose_name = "tuteur en entreprise"
        verbose_name_plural = "tuteurs en entreprise"
