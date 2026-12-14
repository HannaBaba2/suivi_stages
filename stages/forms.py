from django import forms
from django.contrib.admin import widgets

from stages.models.candidature import Candidature
from .models import Offre
class OffreForm(forms.ModelForm):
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

class CandidatureForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = (
            "date_depot",
        )
        widgets = {
            "date_depot":forms.SelectDateWidget()
        }

class ChangeCandidatureStatusForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = (
            "statut",
        )