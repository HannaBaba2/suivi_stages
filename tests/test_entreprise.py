from stages.models import Entreprise
def test_une_entreprise_s_affiche_avec_sa_ville(db):
    entreprise = Entreprise.objects.create(
        nom="Sokodé Numérique",
        ville = "Sokodé",
        secteur = "Service informatiques",
        contact = "contact@sokode-numerique.example",
    )
    assert str(entreprise) == "Sokodé Numérique - (Sokodé) - Service informatiques - contact@sokode-numerique.example"