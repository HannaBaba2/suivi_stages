from django.conf import settings
from django.db import models

from .personne import Personne


class EnseignantReferent(Personne):
    """L'enseignant de l'IFNTI qui suit le stage."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=False
    )

    class Meta(Personne.Meta):
        verbose_name = "enseignant référent"
        verbose_name_plural = "enseignants référents"
