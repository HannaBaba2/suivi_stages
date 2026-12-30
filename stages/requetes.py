from stages.models import Entreprise, Etudiant

def entreprises_avec_au_moins_deux_places():
    # Ajout de .distinct() car le INNER JOIN sur offres duplique les entreprises ayant plusieurs offres >= 2 places
    return Entreprise.objects.filter(offres__nb_places__gte=2).distinct()

def etudiants_retenus_a_kara():
    # Les deux conditions dans un même filter() garantissent qu'elles portent sur la même candidature (1 seule jointure)
    return Etudiant.objects.filter(
        candidatures__statut="retenue",
        candidatures__offre__entreprise__ville="Kara",
    ).distinct()
