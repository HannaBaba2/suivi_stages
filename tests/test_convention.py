import datetime
import pytest
from django.contrib.auth.models import Group, Permission, User
from stages.models import (
    Competence, 
    Entreprise, 
    Etudiant,
    Candidature, 
    Offre, 
    TuteurEntreprise,
    EnseignantReferent, 
    Convention,
    Stage,
)
from unittest.mock import patch
from io import BytesIO
from django.urls import reverse
from pypdf import PdfReader
from django.db import IntegrityError




# Fonction utilitaire : crée 1 stage complet et valide à chaque appel

def creer_stage(offre, tuteur, numero):

    tuteur.save()
    user_ens, _ = User.objects.get_or_create(username="ens1")
    enseignant, _ = EnseignantReferent.objects.get_or_create(
        user=user_ens,
        defaults={
            "nom": "Kpodar",
            "prenom": "Yao",
            "sexe": "M",
            "date_naissance": datetime.date(1978, 1, 1),
            "email": "ens@ifnti.example",
        },
    )
    etudiant = Etudiant.objects.create(

        user=User.objects.create_user(username=f"ETD-{numero}"),
        nom=f"Nom{numero}",
        prenom="Prenom",
        sexe="M",
        date_naissance=datetime.date(2004, 1, 1),
        email=f"etd{numero}@ifnti.example",
        matricule=f"ETD-{numero}",
        promotion=2027,
    )
    candidature = Candidature.objects.create(
        etudiant=etudiant,
        offre=offre,
        statut=Candidature.Statut.RETENUE,
    )
    return Stage.objects.create(

        candidature=candidature,
        tuteur_entreprise=tuteur,
        enseignant_referent=enseignant,
        sujet=f"Sujet {numero}",
    )

# def test_creation_stage_valide(db, offre, tuteur):
#     tuteur.save()
#     enseignant = EnseignantReferent.objects.create(
#         user=User.objects.create_user(username="ens1"),
#         nom="Kpodar",
#         prenom="Yao",
#         sexe="M",
#         date_naissance=datetime.date(1978, 1, 1),
#         email="ens@ifnti.example",
#     )

#     stage1 = creer_stage(offre, tuteur, enseignant, 1)
#     assert stage1.pk is not None


# Test 1 : la première convention de 2027 est CONV-2027-001, la suivante CONV-2027-002

def test_premiere_et_suivante_convention_2027(db, offre, tuteur):
    with patch("stages.models.convention.date") as fausse_date:

        # On règle la fausse date en 2027
        fausse_date.today.return_value = datetime.date(2027, 5, 10)

        # On crée deux stages (avec 3 arguments : offre, tuteur, numero)
        stage1 = creer_stage(offre, tuteur, 1)
        stage2 = creer_stage(offre, tuteur, 2)

        # On crée deux conventions
        convention1 = Convention.objects.create(stage=stage1)
        convention2 = Convention.objects.create(stage=stage2)

        # On vérifie les numéros générés et que la date de signature est vide
        assert convention1.numero == "CONV-2027-001"
        assert convention2.numero == "CONV-2027-002"
        assert convention1.date_de_signature is None


# Test 2 : la première convention de 2028 est CONV-2028-001, même s'il en existe en 2027


def test_premiere_convention_2028_repart_a_001(db, offre, tuteur):

    with patch("stages.models.convention.date") as fausse_date:

        # 1. On se place en 2027 et on crée une première convention

        fausse_date.today.return_value = datetime.date(2027, 12, 31)
        stage1 = creer_stage(offre, tuteur, 1)
        convention_2027 = Convention.objects.create(stage=stage1)
        assert convention_2027.numero == "CONV-2027-001"

        # 2. On passe en 2028 et on crée une deuxième convention
        fausse_date.today.return_value = datetime.date(2028, 1, 1)
        stage2 = creer_stage(offre, tuteur, 2)
        convention_2028 = Convention.objects.create(stage=stage2)
        assert convention_2028.numero == "CONV-2028-001"



# Test 3 : enregistrer de nouveau une convention existante ne change pas son numéro
def test_re_enregistrer_convention_ne_change_pas_numero(db, offre, tuteur):

    with patch("stages.models.convention.date") as fausse_date:

        # 1. On crée la convention en 2027

        fausse_date.today.return_value = datetime.date(2027, 5, 10)
        stage1 = creer_stage(offre, tuteur, 1)
        convention = Convention.objects.create(stage=stage1)
        assert convention.numero == "CONV-2027-001"

        # 2. Plus tard (même en 2028), on la modifie et on la ré-enregistre
        fausse_date.today.return_value = datetime.date(2028, 2, 15)
        convention.date_de_signature = datetime.date(2028, 2, 15)
        convention.save()

        # 3. On recharge depuis la base et on vérifie que le numéro n'a pas bougé
        convention.refresh_from_db()
        assert convention.numero == "CONV-2027-001"


# Test 4 : 5 conventions en 2027, on supprime la 3ème -> la suivante porte le numéro CONV-2027-006
def test_suppression_convention_ne_reutilise_pas_numero(db, offre, tuteur):

    with patch("stages.models.convention.date") as fausse_date:

        fausse_date.today.return_value = datetime.date(2027, 6, 1)

        # 1. On crée les 5 conventions (numérotées 001 à 005)
        c1 = Convention.objects.create(stage=creer_stage(offre, tuteur, 1))
        c2 = Convention.objects.create(stage=creer_stage(offre, tuteur, 2))
        c3 = Convention.objects.create(stage=creer_stage(offre, tuteur, 3))
        c4 = Convention.objects.create(stage=creer_stage(offre, tuteur, 4))
        c5 = Convention.objects.create(stage=creer_stage(offre, tuteur, 5))

        assert c5.numero == "CONV-2027-005"

        # 2. On supprime la 3ème convention (CONV-2027-003)
        c3.delete()

        # 3. La suivante doit porter le numéro CONV-2027-006
        c6 = Convention.objects.create(stage=creer_stage(offre, tuteur, 6))
        assert c6.numero == "CONV-2027-006"


# Test 5 : deux conventions ne peuvent pas porter le même numéro (contrainte base de données)
def test_deux_conventions_meme_numero_refuse_par_la_base(db, offre, tuteur):
    with patch("stages.models.convention.date") as fausse_date:
        fausse_date.today.return_value = datetime.date(2027, 6, 1)

        # 1. Création de la première convention
        c1 = Convention.objects.create(stage=creer_stage(offre, tuteur, 1))

        # 2. On force le même numéro sur une deuxième convention pour contourner le code Python
        c2 = Convention(stage=creer_stage(offre, tuteur, 2), numero=c1.numero)

        # 3. La base de données doit lever une IntegrityError
        with pytest.raises(IntegrityError):
            c2.save()


def extraire_texte_pdf(reponse) -> str:
    lecteur = PdfReader(BytesIO(reponse.content))
    return "\n".join(page.extract_text() for page in lecteur.pages)


def test_telechargement_et_contenu_pdf_convention(client, offre, tuteur):
    with patch("stages.models.convention.date") as fausse_date:
        fausse_date.today.return_value = datetime.date(2027, 5, 10)
        stage = creer_stage(offre, tuteur, 1)
        convention = Convention.objects.create(stage=stage)

    url = reverse("stages:convention_pdf", args=[stage.pk])

    # 1. L'étudiant, le tuteur et l'enseignant référent peuvent télécharger le PDF
    for utilisateur in [
        stage.candidature.etudiant.user,
        stage.tuteur_entreprise.user,
        stage.enseignant_referent.user,
    ]:
        client.force_login(utilisateur)
        reponse = client.get(url)

        assert reponse.status_code == 200
        assert reponse.headers["Content-Type"] == "application/pdf"
        assert reponse.headers["Content-Disposition"] == f'attachment; filename="{convention.numero}.pdf"'

    # 2. Vérification du texte à l'intérieur du PDF (non signée)
    texte = extraire_texte_pdf(reponse)
    assert convention.numero in texte
    assert stage.candidature.etudiant.nom in texte
    assert "IFNTI de Sokodé" in texte
    assert "PROJET (non signée)" in texte

    # 3. Une fois signée, le PDF affiche "Signée le" et non plus "PROJET"
    convention.date_de_signature = datetime.date(2027, 5, 20)
    convention.save()

    reponse_signee = client.get(url)
    texte_signe = extraire_texte_pdf(reponse_signee)
    assert "Signée le" in texte_signe
    assert "PROJET" not in texte_signe



def test_acces_refuses_convention_pdf(client, offre, tuteur):
    stage = creer_stage(offre, tuteur, 1)
    url = reverse("stages:convention_pdf", args=[stage.pk])

    # 1. Visiteur anonyme -> redirection vers la connexion (302)
    rep_anonyme = client.get(url)
    assert rep_anonyme.status_code == 302
    assert rep_anonyme.url.startswith("/comptes/login")

    # 2. Stage sans convention -> 404 même pour l'étudiant du stage
    client.force_login(stage.candidature.etudiant.user)
    assert client.get(url).status_code == 404

    # 3. On crée la convention, mais un autre tuteur de la même entreprise essaie d'y accéder -> 404
    Convention.objects.create(stage=stage)
    autre_tuteur = TuteurEntreprise.objects.create(
        user=User.objects.create_user(username="autre_tuteur"),
        entreprise=offre.entreprise,
        nom="Mensah",
        prenom="Koffi",
        sexe="M",
        date_naissance=datetime.date(1982, 1, 1),
        email="koffi@example.com",
    )
    client.force_login(autre_tuteur.user)
    assert client.get(url).status_code == 404


def test_nombre_requetes_sql_constant_convention_pdf(client, offre, tuteur, django_assert_num_queries):
    stage1 = creer_stage(offre, tuteur, 1)
    Convention.objects.create(stage=stage1)

    stage2 = creer_stage(offre, tuteur, 2)
    Convention.objects.create(stage=stage2)
    # On ajoute 3 compétences au deuxième étudiant
    for nom in ["Python", "Django", "SQL"]:
        competence, _ = Competence.objects.get_or_create(libelle=nom)
        stage2.candidature.etudiant.competences.add(competence)  

    # Le téléchargement doit exécuter exactement le même nombre de requêtes (ex: 3 requêtes avec session/user)
    client.force_login(stage1.candidature.etudiant.user)
    with django_assert_num_queries(3):
        client.get(reverse("stages:convention_pdf", args=[stage1.pk]))

    client.force_login(stage2.candidature.etudiant.user)
    with django_assert_num_queries(3):
        client.get(reverse("stages:convention_pdf", args=[stage2.pk]))
