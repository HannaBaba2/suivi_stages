from django.contrib.auth.models import Group
from django.core.management import call_command


def _sans_groupes():
    """Les fixtures créent les groupes : on repart d'une base qui n'en a aucun."""
    Group.objects.all().delete()


def _codenames(nom_groupe):
    groupe = Group.objects.get(name=nom_groupe)
    return set(groupe.permissions.values_list("codename", flat=True))


def test_creer_groupes_cree_les_groupes_et_leurs_permissions(db):
    call_command("creer_groupes")

    assert _codenames("etudiants") == {"add_candidature"}
    assert _codenames("tuteurs") == {"change_candidature", "add_offre"}


def test_creer_groupes_range_les_comptes_existants(etudiants, tuteur):
    _sans_groupes()

    call_command("creer_groupes")

    assert set(Group.objects.get(name="etudiants").user_set.all()) == {
        etudiant.user for etudiant in etudiants
    }
    assert set(Group.objects.get(name="tuteurs").user_set.all()) == {tuteur.user}


def test_creer_groupes_deux_fois_ne_duplique_rien(etudiants, tuteur):
    _sans_groupes()

    call_command("creer_groupes")
    call_command("creer_groupes")

    assert Group.objects.count() == 2
    assert Group.objects.get(name="tuteurs").user_set.count() == 1
    assert _codenames("tuteurs") == {"change_candidature", "add_offre"}
