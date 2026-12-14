from django.db import migrations
from django.conf import settings

def creer_les_comptes_tuteur(apps, schema_editor):
    TuteurEntreprise = apps.get_model("stages", "TuteurEntreprise")
    User = apps.get_model(settings.AUTH_USER_MODEL)

    for tuteur in TuteurEntreprise.objects.filter(user=None):
        tuteur.user = User.objects.create_user(
            username=tuteur.email,
            email=tuteur.email,
            password="tuteur2026"
        )
        tuteur.save()

class Migration(migrations.Migration):

    dependencies = [

        ('stages', '0006_creer_les_comptes_enseignants')
    ]

    operations = [
        migrations.RunPython(creer_les_comptes_tuteur, migrations.RunPython.noop),
    ]
