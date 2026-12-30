from django import forms

from .models import Candidature, Offre


class OffreForm(forms.ModelForm):
    
    templates_names={"form": "stages/formulaires/offre.html"}
    class Meta:
        model = Offre
        fields = (
            "titre",
            "description",
            "date_debut",
            "date_fin",
            "nb_places",
            "competences",
        )
        widgets = {"competences": forms.CheckboxSelectMultiple()}


class CandidatureForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = ()


class StatutCandidatureForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = ("statut",)
