from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import OffreForm
from ..models import Candidature, Entreprise, Offre


def liste_offres(request):
    offres = (
        Offre.objects.select_related("entreprise")
        .prefetch_related("competences")
        # Les retenues de toutes les offres en une seule requête : sans cela,
        # places_restantes compterait les siennes offre par offre.
        .annotate(
            nb_retenues=Count(
                "candidatures",
                filter=Q(candidatures__statut=Candidature.Statut.RETENUE),
            )
        )
    )
    return render(request, "stages/liste_offres.html", {"offres": offres})


def detail_offre(request, pk):
    offre = get_object_or_404(
        Offre.objects.select_related("entreprise").prefetch_related(
            "competences",
            "candidatures",
            "candidatures__etudiant",
        ),
        pk=pk,
    )
    # Confort d'affichage seulement : c'est la vue changer_statut_candidature
    # qui refuse, et ce sont ses tests qui le garantissent.
    peut_decider = (
        request.user.has_perm("stages.change_candidature")
        and offre.entreprise.tuteurs.filter(user=request.user).exists()
    )
    return render(
        request,
        "stages/detail_offre.html",
        {
            "offre": offre,
            "candidatures_nb": offre.candidatures.count(),
            "peut_decider": peut_decider,
        },
    )


@login_required
@permission_required("stages.add_offre", raise_exception=True)
def publier_offre(request: HttpRequest) -> HttpResponse:
    # L'entreprise se déduit du tuteur connecté, jamais de l'URL.
    entreprise = get_object_or_404(Entreprise, tuteurs__user=request.user)

    if request.method == "POST":
        form = OffreForm(request.POST)
        if form.is_valid():
            offre = form.save(commit=False)
            offre.entreprise = entreprise
            offre.save()
            form.save_m2m()

            return redirect("stages:detail_offre", offre.pk)

    else:
        form = OffreForm()

    return render(
        request,
        "stages/publier_offre.html",
        {"entreprise": entreprise, "form": form},
    )
