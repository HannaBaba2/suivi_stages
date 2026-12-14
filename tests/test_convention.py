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

def creer_stage(offre, tuteur, enseignant, numero):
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
        date_depot=datetime.date(2027, 2, 1),
    )
    return Stage.objects.create(
        candidature=candidature,
        tuteur_entreprise=tuteur,
        enseignant_referent=enseignant,
        sujet=f"Sujet {numero}",
    )

def test_creation_stage_valide(db, offre, tuteur):
    tuteur.save()
    enseignant = EnseignantReferent.objects.create(
        user=User.objects.create_user(username="ens1"),
        nom="Kpodar",
        prenom="Yao",
        sexe="M",
        date_naissance=datetime.date(1978, 1, 1),
        email="ens@ifnti.example",
    )

    stage1 = creer_stage(offre, tuteur, enseignant, 1)
    assert stage1.pk is not None
