import datetime
import pytest
from django.contrib.auth.models import Group, Permission, User
from django.urls import reverse

from stages.models import (
    Candidature,
    Competence,
    EnseignantReferent,
    Entreprise,
    Etudiant,
    Offre,
    Stage,
    TuteurEntreprise,
)
from stages.stats import stats_competences, stats_entreprises, stats_promotions
from io import BytesIO
from pypdf import PdfReader


@pytest.fixture
def enseignant_autorise(db):
    groupe, _ = Group.objects.get_or_create(name="enseignants")
    perm = Permission.objects.get(
        content_type__app_label="stages", codename="consulter_statistiques"
    )
    groupe.permissions.add(perm)

    user = User.objects.create_user(username="ens_stats")
    user.groups.add(groupe)
    return EnseignantReferent.objects.create(
        user=user,
        nom="Kpodar",
        prenom="Yao",
        sexe="M",
        date_naissance=datetime.date(1978, 1, 1),
        email="ens.stats@ifnti.example",
    )


# 1. Tests d'accès à /stages/statistiques/
def test_acces_page_statistiques(client, etudiants, tuteur, enseignant_autorise):
    url = reverse("stages:statistiques")

    # Anonyme -> 302 vers connexion
    rep_anonyme = client.get(url)
    assert rep_anonyme.status_code == 302
    assert rep_anonyme.url.startswith("/comptes/login")

    # Étudiant sans permission -> 403
    client.force_login(etudiants[0].user)
    assert client.get(url).status_code == 403

    # Enseignant référent autorisé -> 200
    client.force_login(enseignant_autorise.user)
    assert client.get(url).status_code == 200


# 2. Test du taux de placement par promotion
def test_stats_promotions_double_stage_et_zero_pourcent(db, offre, tuteur, enseignant_autorise):
    tuteur.save()
    offre2 = Offre.objects.create(
        entreprise=offre.entreprise,
        titre="Offre 2",
        description="Stage 2",
        date_debut=datetime.date(2027, 8, 1),
        date_fin=datetime.date(2027, 10, 1),
        nb_places=2,
    )

    # Promo 2027 : 2 étudiants, dont 1 qui fait 2 stages (doit compter 1 fois -> 50 %)
    e1 = Etudiant.objects.create(
        user=User.objects.create_user(username="P27-1"),
        matricule="P27-1",
        nom="A",
        prenom="A",
        sexe="M",
        date_naissance=datetime.date(2004, 1, 1),
        email="p27_1@example.com",
        promotion=2027,
    )
    e2 = Etudiant.objects.create(
        user=User.objects.create_user(username="P27-2"),
        matricule="P27-2",
        nom="B",
        prenom="B",
        sexe="F",
        date_naissance=datetime.date(2004, 1, 1),
        email="p27_2@example.com",
        promotion=2027,
    )
    c1 = Candidature.objects.create(etudiant=e1, offre=offre, statut=Candidature.Statut.RETENUE)
    c2 = Candidature.objects.create(etudiant=e1, offre=offre2, statut=Candidature.Statut.RETENUE)
    Stage.objects.create(candidature=c1, tuteur_entreprise=tuteur, enseignant_referent=enseignant_autorise, sujet="S1")
    Stage.objects.create(candidature=c2, tuteur_entreprise=tuteur, enseignant_referent=enseignant_autorise, sujet="S2")

    # Promo 2026 : 1 étudiant non placé -> 0 %
    Etudiant.objects.create(
        user=User.objects.create_user(username="P26-1"),
        matricule="P26-1",
        nom="C",
        prenom="C",
        sexe="M",
        date_naissance=datetime.date(2003, 1, 1),
        email="p26_1@example.com",
        promotion=2026,
    )

    res = stats_promotions()
    # Trié de la plus récente (2027) à la plus ancienne (2026)
    assert res[0] == {"promotion": 2027, "nb_etudiants": 2, "nb_places": 1, "taux": 50}
    assert res[1] == {"promotion": 2026, "nb_etudiants": 1, "nb_places": 0, "taux": 0}


# 3. Test du bilan par entreprise (piège du produit cartésien : 3 + 2 = 5 places et 3 candidatures)
def test_stats_entreprises_sans_produit_cartesien(db, etudiants):
    ent_active = Entreprise.objects.create(nom="AlphaTech", ville="Sokodé", secteur="IT", contact="a@alpha.tg")
    ent_vide = Entreprise.objects.create(nom="BetaVide", ville="Lomé", secteur="IT", contact="b@beta.tg")

    o1 = Offre.objects.create(
        entreprise=ent_active,
        titre="Offre 3 places",
        description="D1",
        date_debut=datetime.date(2027, 4, 1),
        date_fin=datetime.date(2027, 6, 1),
        nb_places=3,
    )
    Offre.objects.create(
        entreprise=ent_active,
        titre="Offre 2 places",
        description="D2",
        date_debut=datetime.date(2027, 4, 1),
        date_fin=datetime.date(2027, 6, 1),
        nb_places=2,
    )

    # La 1ère offre reçoit 3 candidatures, la 2ème aucune
    for etd in etudiants:
        Candidature.objects.create(etudiant=etd, offre=o1)

    bilan = {e.nom: e for e in stats_entreprises()}

    assert bilan["AlphaTech"].nb_offres == 2
    assert bilan["AlphaTech"].total_places == 5  # Et non 11 !
    assert bilan["AlphaTech"].nb_candidatures == 3
    assert bilan["AlphaTech"].nb_stages == 0

    # L'entreprise sans offre apparaît avec des zéros
    assert bilan["BetaVide"].nb_offres == 0
    assert bilan["BetaVide"].total_places == 0
    assert bilan["BetaVide"].nb_candidatures == 0
    assert bilan["BetaVide"].nb_stages == 0


# 4. Test du top 5 des compétences (ordre décroissant puis alphabétique)
def test_stats_competences_top_5(db, entreprise, etudiants):
    c_python = Competence.objects.create(libelle="Python")
    c_java = Competence.objects.create(libelle="Java")
    c_c = Competence.objects.create(libelle="C")
    c_sql = Competence.objects.create(libelle="SQL")
    c_html = Competence.objects.create(libelle="HTML")
    c_php = Competence.objects.create(libelle="PHP")

    etudiants[0].competences.add(c_python, c_java)
    etudiants[1].competences.add(c_python)

    # Python : 2 offres ; C et Java : 1 offre chacune (C avant Java alphabétiquement)
    o1 = Offre.objects.create(
        entreprise=entreprise, titre="O1", description="D",
        date_debut=datetime.date(2027, 4, 1), date_fin=datetime.date(2027, 6, 1),
    )
    o1.competences.add(c_python, c_java)

    o2 = Offre.objects.create(
        entreprise=entreprise, titre="O2", description="D",
        date_debut=datetime.date(2027, 4, 1), date_fin=datetime.date(2027, 6, 1),
    )
    o2.competences.add(c_python, c_c)

    top5 = list(stats_competences())
    assert len(top5) == 5
    assert top5[0].libelle == "Python"
    assert top5[0].nb_offres == 2
    assert top5[0].nb_etudiants == 2
    assert top5[1].libelle == "C"
    assert top5[2].libelle == "Java"


# 5. Test du nombre constant de requêtes SQL (3 entreprises vs 300 entreprises)
def test_nombre_requetes_sql_constant_statistiques(client, enseignant_autorise, django_assert_num_queries):
    url = reverse("stages:statistiques")
    client.force_login(enseignant_autorise.user)

    # Jeu de données 1 : 3 entreprises
    for i in range(3):
        Entreprise.objects.create(nom=f"EntA_{i}", ville="Sokodé", secteur="IT", contact=f"a{i}@test.tg")

    with django_assert_num_queries(7):
        client.get(url)

    # Jeu de données 2 : on ajoute 297 entreprises (300 au total)
    Entreprise.objects.bulk_create([
        Entreprise(nom=f"EntB_{i}", ville="Sokodé", secteur="IT", contact=f"b{i}@test.tg")
        for i in range(297)
    ])

    with django_assert_num_queries(7):
        client.get(url)


def test_rapport_statistiques_pdf(client, etudiants, enseignant_autorise, offre, tuteur):
    url = reverse("stages:statistiques_pdf")

    # 1. Refus pour anonyme (302) et étudiant (403)
    assert client.get(url).status_code == 302
    client.force_login(etudiants[0].user)
    assert client.get(url).status_code == 403

    # 2. On place 1 étudiant sur 3 de la promotion 2027 -> taux attendu : 33 %
    tuteur.save()
    cand = Candidature.objects.create(etudiant=etudiants[0], offre=offre, statut=Candidature.Statut.RETENUE)
    Stage.objects.create(candidature=cand, tuteur_entreprise=tuteur, enseignant_referent=enseignant_autorise, sujet="Sujet")

    # 3. L'enseignant référent télécharge le PDF
    client.force_login(enseignant_autorise.user)
    reponse = client.get(url)

    assert reponse.status_code == 200
    assert reponse.headers["Content-Type"] == "application/pdf"

    lecteur = PdfReader(BytesIO(reponse.content))
    texte = "\n".join(page.extract_text() for page in lecteur.pages)
    assert "33 %" in texte
    assert "Édité le" in texte
