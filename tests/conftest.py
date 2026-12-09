import datetime

import pytest
from django.contrib.auth.models import Group, Permission, User

from stages.models import Competence, Entreprise, Etudiant, Offre, TuteurEntreprise


@pytest.fixture
def groupe_etudiant(db) -> Group:
    groupe = Group.objects.create(name="etudiants")
    groupe.permissions.set([Permission.objects.get(codename="add_candidature")])
    groupe.save()
    return groupe


@pytest.fixture
def groupe_tuteur(db) -> Group:
    groupe = Group.objects.create(name="tuteurs")
    groupe.permissions.set(
        Permission.objects.filter(codename__in=["change_candidature", "add_offre"])
    )
    groupe.save()
    return groupe


@pytest.fixture
def entreprise(db) -> Entreprise:
    entreprise = Entreprise.objects.create(
        nom="Sokodé Numérique",
        ville="Sokodé",
        secteur="Services informatiques",
        contact="contact@sokode-numerique.example",
    )
    entreprise.save()
    return entreprise


@pytest.fixture
def offre(entreprise) -> Offre:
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
def etudiants(db, groupe_etudiant):
    etudiants = []
    for numero, (prenom, nom, sexe) in enumerate(
        [
            ("Afi", "Mensah", "F"),
            ("Kodjo", "Agbeko", "M"),
            ("Yawa", "Tchalla", "F"),
        ]
    ):
        etudiants.append(
            Etudiant.objects.create(
                user=User.objects.create_user(username=f"IF--{numero:03}"),
                nom=nom,
                prenom=prenom,
                sexe=sexe,
                date_naissance=datetime.date(2004, 1, 1),
                email=f"{prenom.lower()}@ifnti.example",
                matricule=f"IF-{numero:03}",
                promotion=2027,
            )
        )

    groupe_etudiant.user_set.set(etudiant.user for etudiant in etudiants)
    return etudiants


@pytest.fixture
def tuteur(entreprise, groupe_tuteur):
    tuteur = TuteurEntreprise(
        user=User.objects.create_user(username="Super tuteur"),
        entreprise=entreprise,
        nom="Tuteur",
        prenom="Abdoul",
        sexe="M",
        date_naissance=datetime.date(1984, 1, 1),
        email="abdoul@entreprise.example",
    )
    tuteur.save()
    groupe_tuteur.user_set.add(tuteur.user)
    return tuteur


@pytest.fixture
def tuteur_concurrent(db, groupe_tuteur):
    entreprise_concurrente = Entreprise.objects.create(
        nom="Kara Numérique",
        ville="Kara",
        secteur="Services informatiques",
        contact="contact@kara-numerique.example",
    )
    concurrent = TuteurEntreprise(
        user=User.objects.create_user(username="Super tuteur concurrent"),
        entreprise=entreprise_concurrente,
        nom="Tuteur",
        prenom="Abdoul",
        sexe="M",
        date_naissance=datetime.date(1984, 1, 1),
        email="abdoul@entreprise_concurrente.example",
    )
    concurrent.save()
    groupe_tuteur.user_set.add(concurrent.user)
    return concurrent
