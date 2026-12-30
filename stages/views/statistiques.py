from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from stages.stats import stats_competences, stats_entreprises, stats_promotions


@login_required
@permission_required("stages.consulter_statistiques", raise_exception=True)
def page_statistiques(request: HttpRequest) -> HttpResponse:
    contexte = {
        "promotions": stats_promotions(),
        "entreprises": stats_entreprises(),
        "competences": stats_competences(),
    }
    return render(request, "stages/statistiques.html", contexte)
