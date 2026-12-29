from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand

from stages.models import EnseignantReferent, Etudiant, TuteurEntreprise

# Un groupe par acteur : ses permissions, et le modèle dont les comptes y entrent.
GROUPES = {
    "etudiants": (["add_candidature"], Etudiant),
    "tuteurs": (["change_candidature", "add_offre"], TuteurEntreprise),
    "enseignants": (["consulter_statistiques"], EnseignantReferent),
}


class Command(BaseCommand):
    help = "Crée les groupes et leurs permissions, et y range les comptes existants."

    def handle(self, *args, **options):
        for nom, (codenames, modele) in GROUPES.items():
            # get_or_create et set : relancer la commande ne duplique rien.
            groupe, cree = Group.objects.get_or_create(name=nom)
            groupe.permissions.set(
                Permission.objects.filter(
                    content_type__app_label="stages", codename__in=codenames
                )
            )
            comptes = User.objects.filter(pk__in=modele.objects.values("user"))
            groupe.user_set.add(*comptes)

            etat = "créé" if cree else "mis à jour"
            self.stdout.write(f"Groupe {nom} {etat} : {comptes.count()} compte(s).")
