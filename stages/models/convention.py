from django.db import models
from datetime import date
from stages.models.stage import Stage

class Convention(models.Model):


    stage = models.OneToOneField(
        Stage,
        on_delete=models.PROTECT,
        related_name="convention"
    )
    numero = models.CharField(
        max_length=20, 
        unique=True,
        editable=False,

        )
    date_de_signature = models.DateField(

        null=True,
        blank=True,
    )


    def save(self, *args, **kwargs):
        if not self.numero:
            
            annee = date.today().year
            prefixe = f"CONV-{annee}-"
            derniere = (
                Convention.objects
                .filter(numero__startswith=prefixe)
                .order_by("-numero")
                .first()
            )
            if derniere:
                dernier_ordre = int(derniere.numero.split("-")[-1])
                nouvel_ordre = dernier_ordre + 1
            else:
                nouvel_ordre = 1
            self.numero = f"{prefixe}{nouvel_ordre:03d}"
        super().save(*args, **kwargs)


    def __str__(self):
        return f"Convention {self.numero} pour le stage {self.stage}"



