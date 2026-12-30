from django.urls import path

from . import views

app_name = "stages"

urlpatterns = [
    
    path("", views.liste_offres, name="liste_offres"),
    path("offres/publier/", views.publier_offre, name="publier_offre"),
    path("offres/<int:pk>/", views.detail_offre, name="detail_offre"),
    path("entreprises/", views.liste_entreprises, name="liste_entreprises"),
    path("entreprises/<int:pk>/", views.detail_entreprise, name="detail_entreprise"),
    path(
        "candidatures/<int:offre_id>/candidater",
        views.candidater,
        name="candidater",
    ),
    path(
        "candidatures/<int:candidature_id>/changer_statut",
        views.changer_statut_candidature,
        name="changer_statut_candidature",
    ),
    path(
        "stages/<int:stage_id>/convention.pdf",
        views.telecharger_convention,
        name="convention_pdf"
    ),
    path(

        "stages/statistiques/", 
        views.page_statistiques, 
        name="statistiques"
        
        ),
    path(

        "stages/statistiques.pdf", 
        views.statistiques_pdf, 
        name="statistiques_pdf"
        
        ),


]
