import datetime

import pytest
from django.core.exceptions import ValidationError

from stages.models import Offre


def test_une_offre_qui_finit_avant_de_commencer_est_refusee(entreprise):
    offre = Offre(
        entreprise=entreprise,
        titre="Stage à rebours",
        description="Il se termine avant de commencer.",
        date_debut=datetime.date(2027, 6, 25),
        date_fin=datetime.date(2027, 4, 5),
    )

    with pytest.raises(ValidationError):
        offre.full_clean()


def test_une_offre_sans_titre_est_refusee_par_full_clean(entreprise):
    offre = Offre(
        entreprise=entreprise,
        titre="",
        description="Personne ne sait ce qu'on y fait.",
        date_debut=datetime.date(2027, 4, 5),
        date_fin=datetime.date(2027, 6, 25),
    )

    with pytest.raises(ValidationError):
        offre.full_clean()
