from django.db.models import Count, IntegerField, OuterRef, Subquery, Sum
from django.db.models.functions import Coalesce

from stages.models import Candidature, Competence, Entreprise, Etudiant, Offre, Stage
from django.db.models import Count, IntegerField, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce

def stats_promotions():
    """Tableau 1 : Taux de placement par promotion, trié de la plus récente à la plus ancienne."""
    promotions = (
        Etudiant.objects.values("promotion")
        .annotate(
            nb_etudiants=Count("id", distinct=True),
            nb_places=Count("id", filter=Q(candidatures__stage__isnull=False), distinct=True),
        )
        .order_by("-promotion")
    )

    resultats = []
    for p in promotions:
        total = p["nb_etudiants"]
        places = p["nb_places"]
        taux = round((places * 100) / total) if total > 0 else 0
        resultats.append(
            {
                "promotion": p["promotion"],
                "nb_etudiants": total,
                "nb_places": places,
                "taux": taux,
            }
        )
    return resultats



def stats_entreprises():
    """Tableau 2 : Bilan par entreprise sans produit cartésien (via Subquery)."""
    sq_offres = (
        Offre.objects.filter(entreprise=OuterRef("pk"))
        .values("entreprise")
        .annotate(nb=Count("id"), places=Sum("nb_places"))
    )
    sq_candidatures = (
        Candidature.objects.filter(offre__entreprise=OuterRef("pk"))
        .values("offre__entreprise")
        .annotate(nb=Count("id"))
    )
    sq_stages = (
        Stage.objects.filter(candidature__offre__entreprise=OuterRef("pk"))
        .values("candidature__offre__entreprise")
        .annotate(nb=Count("id"))
    )

    return Entreprise.objects.annotate(
        nb_offres=Coalesce(Subquery(sq_offres.values("nb")[:1]), 0, output_field=IntegerField()),
        total_places=Coalesce(Subquery(sq_offres.values("places")[:1]), 0, output_field=IntegerField()),
        nb_candidatures=Coalesce(Subquery(sq_candidatures.values("nb")[:1]), 0, output_field=IntegerField()),
        nb_stages=Coalesce(Subquery(sq_stages.values("nb")[:1]), 0, output_field=IntegerField()),
    ).order_by("nom")


def stats_competences():
    """Tableau 3 : Les 5 compétences les plus demandées par les offres."""
    return Competence.objects.annotate(
        nb_offres=Count("offres", distinct=True),
        nb_etudiants=Count("etudiants", distinct=True),
    ).order_by("-nb_offres", "libelle")[:5]
