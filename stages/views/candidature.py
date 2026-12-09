from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import CandidatureForm, StatutCandidatureForm
from ..models import Candidature, Etudiant, Offre


@login_required
@permission_required("stages.add_candidature", raise_exception=True)
def candidater(request: HttpRequest, offre_id: int) -> HttpResponse:
    etudiant = get_object_or_404(Etudiant, user=request.user)
    offre = get_object_or_404(Offre, pk=offre_id)

    if request.method == "POST":
        form = CandidatureForm(request.POST)
        if form.is_valid():
            candidature = form.save(commit=False)
            candidature.offre = offre
            candidature.etudiant = etudiant
            candidature.save()

            return redirect("stages:detail_offre", offre.pk)

    else:
        form = CandidatureForm()

    return render(
        request,
        "stages/candidature.html",
        {"offre": offre, "etudiant": etudiant, "form": form},
    )


@login_required
@permission_required("stages.change_candidature", raise_exception=True)
def changer_statut_candidature(
    request: HttpRequest,
    candidature_id: int,
) -> HttpResponse:
    user = request.user
    candidature = get_object_or_404(
        Candidature,
        pk=candidature_id,
        offre__entreprise__tuteurs__user=user,
    )

    if request.method != "POST":
        return redirect("stages:detail_offre", candidature.offre_id)

    form = StatutCandidatureForm(request.POST, instance=candidature)

    if form.is_valid():
        form.save()

    return redirect("stages:detail_offre", candidature.offre_id)
