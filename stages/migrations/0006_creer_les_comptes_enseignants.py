from django.db import migrations
from django.conf import settings


def creer_les_comptes_enseignant(apps, schema_editor):
    EnseignantReferent = apps.get_model("stages", "EnseignantReferent")
    User = apps.get_model(settings.AUTH_USER_MODEL)

    for enseignant in EnseignantReferent.objects.filter(user=None):
        enseignant.user = User.objects.create_user(
            username=enseignant.matricule,
            email=enseignant.email,
            password="enseignant2026"
        )
        enseignant.save()


class Migration(migrations.Migration):

    dependencies = [
        ('stages', '0005_enseignantreferent_user_tuteurentreprise_user'),
    ]

    operations = [
        migrations.RunPython(creer_les_comptes_enseignant, migrations.RunPython.noop),
    ]
