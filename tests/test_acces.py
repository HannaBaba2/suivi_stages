from django.urls import reverse

from stages.models import Candidature


def test_un_anonyme_est_renvoyé_à_la_connexion(client, offre):
    response = client.post(
        reverse("stages:candidater", args=[offre.pk]),
    )

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/accounts/login")
    assert not Candidature.objects.exists()


def test_un_etudiant_candidate_en_son_propre_nom(client, offre, etudiants):
    etudiant = etudiants[0]
    client.force_login(etudiant.user)
    client.post(
        reverse("stages:candidater", args=[offre.pk]),
    )

    assert Candidature.objects.get().etudiant == etudiant


def test_un_tuteur_ne_peut_pas_candidater(client, offre, tuteur):
    client.force_login(tuteur.user)
    response = client.post(
        reverse("stages:candidater", args=[offre.pk]),
    )

    assert response.status_code == 403
