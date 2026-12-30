from stages.models import Entreprise

def entreprises_avec_au_moins_deux_places():
    # Ajout de .distinct() car le INNER JOIN sur offres duplique les entreprises ayant plusieurs offres >= 2 places
    return Entreprise.objects.filter(offres__nb_places__gte=2).distinct()
