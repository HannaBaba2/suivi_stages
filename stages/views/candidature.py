
from django.http import HttpRequest, HttpResponse
from django.contrib.auth.decorators import login_required,permission_required
from stages.models.offre import Offre
from stages.models.etudiant import Etudiant
from stages.models.candidature import Candidature
from django.shortcuts import render, get_object_or_404, redirect
from stages.forms import CandidatureForm,ChangeCandidatureStatusForm



@login_required
@permission_required("stages.add_candidature", raise_exception=True)
def candidater_offre(request:HttpRequest, offre_id:int)->HttpResponse:

    offre = get_object_or_404(Offre, id=offre_id)
    etudiant = get_object_or_404(Etudiant, user=request.user)
    if request.method == "POST":
        form = CandidatureForm(request.POST)
        if form.is_valid():
            candidature = form.save(commit=False)
            candidature.offre = offre
            candidature.etudiant = etudiant
            candidature.save()
            return redirect("stages:detail_candidature", candidature.id)
    else:
        form = CandidatureForm()
    return render(request, "stages/candidater_offre.html", {"offre": offre, "etudiant": etudiant, "form": form})

def detail_candidature(request:HttpRequest, candidature_id:int)->HttpResponse:
    candidature = get_object_or_404(Candidature, id=candidature_id)
    return render(
        request, 
        "stages/detail_candidature.html", 
        {
            "candidature": candidature
        }
    )


@login_required
def changer_status(request:HttpRequest, candidature_id:int)->HttpResponse:

    user=request.user
    candidature = get_object_or_404(Candidature, id=candidature_id,offre__entreprise__tuteur_entreprises__user=user)

    if request.method == "POST":
        form = ChangeCandidatureStatusForm(request.POST)
        if form.is_valid():
            candidature.statut = form.cleaned_data["statut"]
            candidature.save()
            return redirect("stages:details_offre",candidature.offre_id)
    else:
        form = ChangeCandidatureStatusForm()

    return render(

        request,
        "stages/details_offre.html",
        candidature.offre_id
    )

