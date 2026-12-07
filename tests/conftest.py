import datetime

import pytest
from django.contrib.auth.models import User

from stages.models import Competence, Entreprise, Etudiant, Offre


@pytest.fixture
def entreprise(db):
    return Entreprise.objects.create(
        nom="Sokodé Numérique",
        ville="Sokodé",
        secteur="Services informatiques",
        contact="contact@sokode-numerique.example",
    )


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
    return offre


@pytest.fixture
def etudiants(db):
    return [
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
        for numero, (prenom, nom, sexe) in enumerate(
            [
                ("Afi", "Mensah", "F"),
                ("Kodjo", "Agbeko", "M"),
                ("Yawa", "Tchalla", "F"),
            ]
        )
    ]
