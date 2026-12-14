from django.urls import reverse

from stages.models import Candidature, Offre


def test_un_anonyme_est_renvoyé_à_la_connexion(client, offre):
    response = client.post(
        reverse("stages:candidater", args=[offre.pk]),
    )

    assert response.status_code == 302
    assert response.headers["Location"].startswith(reverse("login"))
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


def test_un_tuteur_peut_approuver_une_candidature(client, tuteur, etudiants, offre):
    candidature = Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )

    client.force_login(tuteur.user)
    response = client.post(
        reverse("stages:changer_statut_candidature", args=[candidature.pk]),
        {"statut": "retenue"},
    )

    assert response.status_code == 302
    candidature.refresh_from_db()
    assert candidature.statut == Candidature.Statut.RETENUE


def test_un_tuteur_concurrent_ne_peut_pas_approuver_une_candidature(
    client, tuteur_concurrent, etudiants, offre
):
    candidature = Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )

    client.force_login(tuteur_concurrent.user)
    response = client.post(
        reverse("stages:changer_statut_candidature", args=[candidature.pk]),
        {"statut": "retenue"},
    )

    assert response.status_code == 404


def test_un_anonyme_ne_peut_pas_changer_le_statut_d_une_candidature(
    client, etudiants, offre
):
    candidature = Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )

    response = client.post(
        reverse("stages:changer_statut_candidature", args=[candidature.pk]),
        {"statut": "retenue"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].startswith(reverse("login"))
    candidature.refresh_from_db()
    assert candidature.statut == Candidature.Statut.DEPOSEE


def test_un_etudiant_ne_peut_pas_changer_le_statut_d_une_candidature(
    client, etudiants, offre
):
    candidature = Candidature.objects.create(
        etudiant=etudiants[0],
        offre=offre,
    )

    client.force_login(etudiants[0].user)
    response = client.post(
        reverse("stages:changer_statut_candidature", args=[candidature.pk]),
        {"statut": "retenue"},
    )

    assert response.status_code == 403
    candidature.refresh_from_db()
    assert candidature.statut == Candidature.Statut.DEPOSEE


DONNEES_OFFRE = {
    "titre": "Stage Python",
    "description": "Un stage.",
    "date_debut": "2027-04-05",
    "date_fin": "2027-06-25",
    "nb_places": 1,
}


def test_un_anonyme_ne_peut_pas_publier_une_offre(client, entreprise):
    response = client.post(reverse("stages:publier_offre"), DONNEES_OFFRE)

    assert response.status_code == 302
    assert response.headers["Location"].startswith(reverse("login"))
    assert not Offre.objects.filter(titre="Stage Python").exists()


def test_un_etudiant_ne_peut_pas_publier_une_offre(client, entreprise, etudiants):
    client.force_login(etudiants[0].user)
    response = client.post(reverse("stages:publier_offre"), DONNEES_OFFRE)

    assert response.status_code == 403
    assert not Offre.objects.filter(titre="Stage Python").exists()


def test_un_tuteur_publie_une_offre_pour_son_entreprise(client, entreprise, tuteur):
    client.force_login(tuteur.user)
    response = client.post(reverse("stages:publier_offre"), DONNEES_OFFRE)

    assert response.status_code == 302
    assert Offre.objects.get(titre="Stage Python").entreprise == entreprise


def test_l_offre_est_publiee_pour_l_entreprise_du_tuteur_connecte(
    client, entreprise, tuteur_concurrent
):
    client.force_login(tuteur_concurrent.user)
    response = client.post(reverse("stages:publier_offre"), DONNEES_OFFRE)

    assert response.status_code == 302
    offre = Offre.objects.get(titre="Stage Python")
    assert offre.entreprise == tuteur_concurrent.entreprise
    assert offre.entreprise != entreprise


def _page_offre_avec_une_candidature(client, offre, etudiant):
    Candidature.objects.create(etudiant=etudiant, offre=offre)
    return client.get(reverse("stages:detail_offre", args=[offre.pk]))


def test_le_tuteur_de_l_entreprise_voit_les_boutons_de_decision(
    client, offre, etudiants, tuteur
):
    client.force_login(tuteur.user)
    response = _page_offre_avec_une_candidature(client, offre, etudiants[0])

    assert "Retenir" in response.content.decode()


def test_un_anonyme_ne_voit_pas_les_boutons_de_decision(client, offre, etudiants):
    response = _page_offre_avec_une_candidature(client, offre, etudiants[0])

    assert "Retenir" not in response.content.decode()


def test_un_tuteur_concurrent_ne_voit_pas_les_boutons_de_decision(
    client, offre, etudiants, tuteur_concurrent
):
    client.force_login(tuteur_concurrent.user)
    response = _page_offre_avec_une_candidature(client, offre, etudiants[0])

    assert "Retenir" not in response.content.decode()
