from django.db.models import Count, F, Q
from stages.models import Candidature, Entreprise, Etudiant,Offre


def entreprises_avec_au_moins_deux_places():
    # Ajout de .distinct() car le INNER JOIN sur offres duplique les entreprises ayant plusieurs offres >= 2 places
    return Entreprise.objects.filter(offres__nb_places__gte=2).distinct()

def etudiants_retenus_a_kara():
    # Les deux conditions dans un même filter() garantissent qu'elles portent sur la même candidature (1 seule jointure)
    return Etudiant.objects.filter(
        candidatures__statut="retenue",
        candidatures__offre__entreprise__ville="Kara",
    ).distinct()


def etudiants_jamais_refuses_a_kara():
    # On identifie d'abord les candidatures qui cumulent statut="refusee" ET ville="Kara",
    # puis on exclut les étudiants concernés (évite les deux sous-requêtes NOT IN séparées de exclude()).

    candidatures_refusees_kara = Candidature.objects.filter(
        statut="refusee",
        offre__entreprise__ville="Kara",
    )
    return Etudiant.objects.exclude(candidatures__in=candidatures_refusees_kara)


def nb_candidatures_retenues_par_entreprise():
    # Count(..., filter=Q(...)) génère un CASE WHEN en SQL : il conserve toutes les entreprises
    # (LEFT OUTER JOIN) et ne compte que les candidatures retenues sans produit cartésien.
    return Entreprise.objects.annotate(
        nb=Count(
            "offres__candidatures",
            filter=Q(offres__candidatures__statut="retenue"),
        )
    )

def offres_plus_de_candidatures_que_de_places():
    # F("nb_places") permet de comparer l'annotation Count(...) à la colonne nb_places en base.
    # En SQL, cette condition est placée dans la clause HAVING car elle porte sur un agrégat (COUNT).
    return Offre.objects.annotate(nb_candidatures=Count("candidatures")).filter(
        nb_candidatures__gt=F("nb_places")
    )