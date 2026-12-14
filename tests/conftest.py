import datetime

import pytest

from django.contrib.auth.models import Group,Permission,User

from stages.models import Competence, Entreprise, Etudiant, Offre,TuteurEntreprise


@pytest.fixture
def groupe_etudiant(db)-> Group:

    groupe= Group.objects.create(name="etudiants")
    groupe.permissions.set(

        [Permission.objects.get(codename="add_candidature")]
    )

    return groupe

@pytest.fixture
def entreprise(db) -> Entreprise:

    return Entreprise.objects.create(
        nom="Sokodé Numérique",
        ville="Sokodé",
        secteur="Services informatiques",
        contact="contact@sokode-numerique.example",
    )
    entreprise.save()
    return entreprise


@pytest.fixture
def offre(entreprise):
    offre = Offre.objects.create(
        entreprise=entreprise,
        titre="Développeur Django junior",
        description="Stage de fin d'études.",
        date_debut=datetime.date(2027, 4, 5),
        date_fin=datetime.date(2027, 6, 25),
        nb_places=2,
    )
    offre.competences.add(Competence.objects.create(libelle="Django"))
    offre.save()
    return offre


@pytest.fixture
def etudiants(db,groupe_etudiant):

    etudiants=[]

    for numero, (prenom,nom,sexe) in enumerate (

        [
            ("Afi", "Mensah", "F"),
            ("Kodjo", "Agbeko", "M"),
            ("Yawa", "Tchalla", "F"),

        ]

        
    ):etudiants.append(
            Etudiant.objects.create(
                user=User.objects.create_user(username=f"IF---{numero:03}"),
                nom=nom,
                prenom=prenom,
                sexe=sexe,
                date_naissance=datetime.date(2004, 1, 1),
                email=f"{prenom.lower()}.@ifnti.example",
                matricule=f"IF---{numero:03}",
                promotion=2027,
            )
        )
    groupe_etudiant.user_set.set(etudiant.user for etudiant in etudiants)
    return etudiants




@pytest.fixture
def tuteur(entreprise):
    tuteur= TuteurEntreprise(

        user=User.objects.create_user(username="tuteur"),
        entreprise=entreprise,
        nom="Tchagba",
        prenom="Kossi",
        sexe="M",
        date_naissance=datetime.date(1980, 1, 1),
        email="tuteur@entreprise.example",
    )
    tuteur.save()
    return tuteur


@pytest.fixture
def tuteur_concurrent(db,entreprise):
    entreprise_concurrente = Entreprise.objects.create(
        nom="Kara Numérique",
        ville="Kara",
        secteur="Services informatiques",
        contact="contact@kara-numerique.example",

    )
    tuteur_concurrent= TuteurEntreprise.objects.create(
        user=User.objects.create_user(username="tuteur concurrent", email="tuteur_concurrent@entreprise.example", password="password123",),
        nom="dieudonne",
        prenom="donne",
        sexe="M",
        date_naissance=datetime.date(1985, 5, 15),
        email="tuteur_concurrent@entreprise.example",
        entreprise=entreprise_concurrente
    )
    tuteur_concurrent.save()
    return tuteur_concurrent