from django.urls import reverse
from stages.models import Candidature


def test_un_anonyme_est_renvoyé_à_la_connexion(client,offre,etudiants):


    response = client.post(
        reverse("stages:candidater_offre",args=[offre.pk]),
        data={"date_depot":"2026-09-10"}

    )

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/accounts/login")
    assert not Candidature.objects.exists()

def test_un_etudiant_candidate_en_son_propre_nom(client,offre,etudiants):

    etudiant = etudiants[0]
    client.force_login(etudiant.user)

    response = client.post(

        reverse("stages:candidater_offre",args=[offre.pk]),
        data={"date_depot":"2026-09-10"}

    )

    assert Candidature.objects.get().etudiant == etudiant









def test_un_tuteur_ne_peut_pas_candidater(client,offre,tuteur):

    client.force_login(tuteur.user)

    response = client.post(

        reverse("stages:candidater_offre",args=[offre.pk]),

    )

    assert response.status_code == 403



def test_un_tuteur_peut_approuver_une_candidature(client,tuteur,etudiants,offre):

    candidature = Candidature.objects.create(

        etudiant=etudiants[0],
        offre=offre,
        date_depot="2026-09-10",
    )

    client.force_login(tuteur.user)

    response = client.post(
        reverse("stages:changer_status", args=[candidature.pk]),

        {"statut":"accepter"}
    )

    assert response.status_code == 302
    

def test_un_tuteur_concurrent_ne_peut_pas_approuver_une_candidature(client,tuteur_concurrent,etudiants,offre):

    candidature=Candidature.objects.create(

        etudiant=etudiants[0],
        offre=offre,
        date_depot="2026-09-10",
    )
    client.force_login(tuteur_concurrent.user)
    reponse = client.post(
        reverse("stages:changer_status", args=[candidature.pk]),
        {"statut":"accepter"}
    )

    assert reponse.status_code == 404



def test_un_etudiant_ne_peut_pas_changer_statut_candidature(client, etudiants, offre):
    etudiant = etudiants[0]
    candidature = Candidature.objects.create(
        etudiant=etudiant,
        offre=offre,
        date_depot="2026-09-10",
    )

    client.force_login(etudiant.user)
    response = client.post(
        reverse("stages:changer_status", args=[candidature.pk]),
        {"statut": "accepter"}
    )

    assert response.status_code == 404
    candidature.refresh_from_db()
    assert candidature.statut == "en attente"
