from django.core.exceptions import ValidationError
from django.db import models

from .competence import Competence
from .entreprise import Entreprise


class Offre(models.Model):
    entreprise = models.ForeignKey(
        Entreprise, on_delete=models.PROTECT, related_name="offres"
    )
    titre = models.CharField(max_length=150)
    description = models.TextField()
    date_debut = models.DateField("début du stage")
    date_fin = models.DateField("fin du stage")
    nb_places = models.PositiveSmallIntegerField("nombre de places", default=1)
    competences = models.ManyToManyField(
        Competence,
        related_name="offres",
        blank=True,
        verbose_name="compétences demandées",
    )

    def clean(self):
        if self.date_debut and self.date_fin and self.date_debut >= self.date_fin:
            raise ValidationError(
                {
                    "date_debut": "Le stage doit avoir une date de début antérieure à la date de fin",
                    "date_fin": "Le stage doit avoir une date de fin postérieure à la date de début",
                }
            )

    class Meta:
        ordering = ["-date_debut", "titre"]

    def __str__(self):
        return f"{self.titre} — {self.entreprise.nom}"

    @property
    def places_restantes(self):
        # La liste des offres annote nb_retenues pour toutes les offres en une
        # requête ; une offre chargée seule compte ses retenues elle-même.
        retenues = getattr(self, "nb_retenues", None)
        if retenues is None:
            # Candidature importe Offre : on passe par la relation pour
            # atteindre ses statuts, plutôt que d'écrire "retenue" en dur.
            retenue = self.candidatures.model.Statut.RETENUE
            retenues = self.candidatures.filter(statut=retenue).count()
        return max(self.nb_places - retenues, 0)
