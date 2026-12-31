import datetime
import pytest
from django.contrib.auth.models import User
from stages.models import Candidature, Entreprise, Etudiant, Offre
from stages.requetes import (
    
    entreprises_avec_au_moins_deux_places,
    etudiants_jamais_refuses_a_kara,
    etudiants_retenus_a_kara,
    nb_candidatures_retenues_par_entreprise,
    offres_plus_de_candidatures_que_de_places,


)




@pytest.fixture
def monde(db):
    # 1. Entreprises
    sokode_num = Entreprise.objects.create(
        nom="Sokodé Numérique", ville="Sokodé", secteur="IT", contact="s@test.tg"
    )
    kara_log = Entreprise.objects.create(
        nom="Kara Logiciels", ville="Kara", secteur="IT", contact="k@test.tg"
    )
    lome_data = Entreprise.objects.create(
        nom="Lomé Data", ville="Lomé", secteur="IT", contact="l@test.tg"
    )

    # 2. Offres
    offre_django = Offre.objects.create(
        entreprise=sokode_num, titre="Django", description="D",
        date_debut=datetime.date(2027, 4, 1), date_fin=datetime.date(2027, 6, 1), nb_places=2
    )
    offre_reseau = Offre.objects.create(
        entreprise=sokode_num, titre="Réseau", description="R",
        date_debut=datetime.date(2027, 4, 1), date_fin=datetime.date(2027, 6, 1), nb_places=2
    )
    offre_python = Offre.objects.create(
        entreprise=kara_log, titre="Python", description="P",
        date_debut=datetime.date(2027, 4, 1), date_fin=datetime.date(2027, 6, 1), nb_places=1
    )

    # 3. Étudiants
    def creer_etd(prenom, matricule, promo):
        return Etudiant.objects.create(
            user=User.objects.create_user(username=matricule),
            matricule=matricule,
            nom="Test",
            prenom=prenom,
            sexe="F",
            date_naissance=datetime.date(2004, 1, 1),
            email=f"{matricule}@ifnti.example",
            promotion=promo,
        )

    afi = creer_etd("Afi", "ETD-AFI", 2027)
    kodjo = creer_etd("Kodjo", "ETD-KODJO", 2027)
    yawa = creer_etd("Yawa", "ETD-YAWA", 2027)
    essi = creer_etd("Essi", "ETD-ESSI", 2026)

    # 4. Candidatures
    Candidature.objects.create(etudiant=afi, offre=offre_django, statut=Candidature.Statut.RETENUE)
    Candidature.objects.create(etudiant=afi, offre=offre_python, statut=Candidature.Statut.REFUSEE)
    Candidature.objects.create(etudiant=kodjo, offre=offre_django, statut=Candidature.Statut.REFUSEE)
    Candidature.objects.create(etudiant=kodjo, offre=offre_python, statut=Candidature.Statut.RETENUE)
    Candidature.objects.create(etudiant=yawa, offre=offre_django, statut=Candidature.Statut.REFUSEE)
    Candidature.objects.create(etudiant=essi, offre=offre_reseau, statut=Candidature.Statut.RETENUE)
    Candidature.objects.create(etudiant=essi, offre=offre_python, statut=Candidature.Statut.DEPOSEE)

    return {
        "sokode_num": sokode_num,
        "kara_log": kara_log,
        "lome_data": lome_data,
        "offre_django": offre_django,
        "offre_reseau": offre_reseau,
        "offre_python": offre_python,
        "afi": afi,
        "kodjo": kodjo,
        "yawa": yawa,
        "essi": essi,
    }





def test_entreprises_avec_au_moins_deux_places(monde):
    """Sans distinct(), une entreprise ayant plusieurs offres de 2 places ou plus apparaît en double à cause de la jointure."""
    resultat = list(entreprises_avec_au_moins_deux_places())
    assert resultat == [monde["sokode_num"]]



def test_etudiants_retenus_a_kara(monde):
    """Chaîner deux filter() crée deux jointures distinctes sur candidatures et mélange une candidature retenue ailleurs avec une candidature refusée à Kara."""
    resultat = list(etudiants_retenus_a_kara())
    assert resultat == [monde["kodjo"]]


def test_etudiants_jamais_refuses_a_kara(monde):
    """exclude() avec deux conditions sur une relation multiple génère deux sous-requêtes NOT IN séparées au lieu de vérifier la conjonction sur une même candidature."""
    resultat = set(etudiants_jamais_refuses_a_kara())
    assert resultat == {monde["kodjo"], monde["yawa"], monde["essi"]}


def test_nb_candidatures_retenues_par_entreprise(monde):
    """Annoter avant filter() provoque un produit cartésien (5x2=10), tandis que filter() avant annotate() élimine Lomé Data qui a 0 candidature retenue."""
    comptes = {e.nom: e.nb for e in nb_candidatures_retenues_par_entreprise()}
    assert comptes == {
        "Sokodé Numérique": 2,
        "Kara Logiciels": 1,
        "Lomé Data": 0,
    }

def test_offres_plus_de_candidatures_que_de_places(monde):
    """La comparaison entre une agrégation Count() et une colonne F('nb_places') s'exécute en SQL via la clause HAVING (après GROUP BY) et non WHERE."""
    resultat = set(offres_plus_de_candidatures_que_de_places())
    assert resultat == {monde["offre_django"], monde["offre_python"]}

