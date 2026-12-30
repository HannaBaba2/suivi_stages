from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from weasyprint import HTML

from stages.models import Convention


@login_required
def telecharger_convention(request: HttpRequest, stage_id: int) -> HttpResponse:
    # 1. On charge la convention et toutes ses relations en 1 seule requête SQL (select_related)
    # 2. On filtre directement : l'utilisateur doit être l'étudiant, le tuteur du stage, ou l'enseignant référent.
    #    Si le stage n'a pas de convention OU si l'utilisateur n'est pas l'un des trois -> 404 automatique !
    convention = get_object_or_404(
        Convention.objects.select_related(
            "stage",
            "stage__candidature__etudiant",
            "stage__candidature__offre__entreprise",
            "stage__tuteur_entreprise",
            "stage__enseignant_referent",
        ),
        Q(stage__candidature__etudiant__user=request.user)
        | Q(stage__tuteur_entreprise__user=request.user)
        | Q(stage__enseignant_referent__user=request.user),
        stage_id=stage_id,
    )

    # 3. On génère le HTML depuis le gabarit
    html_string = render_to_string("stages/convention.html", {"convention": convention})

    # 4. On convertit le HTML en PDF avec WeasyPrint
    pdf_bytes = HTML(string=html_string).write_pdf()

    # 5. On renvoie la réponse HTTP avec le bon type et le nom de fichier imposé
    reponse = HttpResponse(pdf_bytes, content_type="application/pdf")
    reponse["Content-Disposition"] = f'attachment; filename="{convention.numero}.pdf"'
    return reponse
