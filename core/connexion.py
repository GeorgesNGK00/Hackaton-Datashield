"""EF-A2 : verrouillage temporaire après des échecs répétés."""
from datetime import timedelta
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.db.models import F
from django.utils import timezone
from .models import Notification, Utilisateur

SEUIL, DUREE = 5, timedelta(minutes=15)


class Formulaire(AuthenticationForm):
    def clean(self):
        comptes = Utilisateur.objects.filter(username=self.cleaned_data.get("username"))
        compte = comptes.first()
        if compte and compte.bloque_jusqua and compte.bloque_jusqua > timezone.now():
            # Même message qu'un mauvais mot de passe : ne révèle pas le compte.
            raise self.get_invalid_login_error()
        try:
            donnees = super().clean()
        except ValidationError:
            if compte:
                comptes.update(echecs=F("echecs") + 1)
                if comptes.filter(echecs__gte=SEUIL).update(
                        echecs=0, bloque_jusqua=timezone.now() + DUREE):
                    for u in Utilisateur.objects.filter(role="securite", is_active=True):
                        Notification.objects.create(
                            destinataire=u,
                            message=f"Compte {compte.username} verrouillé 15 minutes.")
            raise
        comptes.update(echecs=0, bloque_jusqua=None)
        return donnees
