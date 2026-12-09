from django.urls import reverse

from stages.models import Offre


def test_la_liste_des_offres_montre_l_entreprise(client, offre):
    reponse = client.get(reverse("stages:liste_offres"))

    assert reponse.status_code == 200
    contenu = reponse.content.decode()
    assert offre.titre in contenu
    assert offre.entreprise.nom in contenu


def test_le_detail_d_une_offre_montre_ses_competences(client, offre):
    reponse = client.get(reverse("stages:detail_offre", args=[offre.pk]))

    assert "Django" in reponse.content.decode()


def test_une_offre_inexistante_repond_404(client, db):
    reponse = client.get(reverse("stages:detail_offre", args=[999999]))

    assert reponse.status_code == 404


def test_la_liste_des_entreprises_les_montre(client, entreprise):
    reponse = client.get(reverse("stages:liste_entreprises"))

    assert "Sokodé Numérique" in reponse.content.decode()


def test_le_detail_d_une_entreprise_liste_ses_offres(client, offre):
    reponse = client.get(
        reverse("stages:detail_entreprise", args=[offre.entreprise.pk])
    )

    assert offre.titre in reponse.content.decode()


def test_une_offre_sans_place_apparait_complete(client, offre, etudiants):
    for etudiant in etudiants[:2]:
        offre.candidatures.create(etudiant=etudiant, statut="retenue")

    contenu = client.get(reverse("stages:liste_offres")).content.decode()

    assert "complète" in contenu


def test_une_offre_avec_des_places_n_apparait_pas_complete(client, offre):
    contenu = client.get(reverse("stages:liste_offres")).content.decode()

    assert "complète" not in contenu
    assert "2 sur 2" in contenu


def test_la_liste_des_offres_ne_coute_pas_une_requete_par_offre(
    client, offre, etudiants, django_assert_num_queries
):
    for numero in range(5):
        autre = Offre.objects.create(
            entreprise=offre.entreprise,
            titre=f"Offre {numero}",
            description="Une de plus.",
            date_debut=offre.date_debut,
            date_fin=offre.date_fin,
        )
        autre.candidatures.create(etudiant=etudiants[0], statut="retenue")

    with django_assert_num_queries(2):
        client.get(reverse("stages:liste_offres"))


def test_le_tuteur_voit_le_bouton_creer_une_offre_en_haut_de_la_liste(
    client, entreprise, tuteur
):
    client.force_login(tuteur.user)
    reponse = client.get(reverse("stages:liste_offres"))

    contenu = reponse.content.decode()
    assert "Créer une offre" in contenu
    assert reverse("stages:publier_offre") in contenu
    assert contenu.index("Créer une offre") < contenu.index("<table")


def test_un_anonyme_ne_voit_pas_le_bouton_creer_une_offre(client, entreprise):
    reponse = client.get(reverse("stages:liste_offres"))

    assert "Créer une offre" not in reponse.content.decode()


def test_un_etudiant_ne_voit_pas_le_bouton_creer_une_offre(
    client, entreprise, etudiants
):
    client.force_login(etudiants[0].user)
    reponse = client.get(reverse("stages:liste_offres"))

    assert "Créer une offre" not in reponse.content.decode()


def test_la_page_entreprise_n_a_plus_de_lien_de_publication(client, entreprise, tuteur):
    client.force_login(tuteur.user)
    reponse = client.get(reverse("stages:detail_entreprise", args=[entreprise.pk]))

    url = reverse("stages:publier_offre")
    assert url not in reponse.content.decode()
