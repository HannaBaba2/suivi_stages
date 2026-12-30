from datetime import date
from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from weasyprint import HTML

from stages.stats import stats_competences, stats_entreprises, stats_promotions

@login_required
@permission_required("stages.consulter_statistiques", raise_exception=True)
def statistiques_pdf(request: HttpRequest) -> HttpResponse:
    contexte = {
        "date_du_jour": date.today(),
        "promotions": stats_promotions(),
        "entreprises": stats_entreprises(),
        "competences": stats_competences(),
    }
    html_string = render_to_string("stages/statistiques_pdf.html", contexte)
    pdf_bytes = HTML(string=html_string).write_pdf()

    reponse = HttpResponse(pdf_bytes, content_type="application/pdf")
    reponse["Content-Disposition"] = 'attachment; filename="statistiques.pdf"'
    return reponse
