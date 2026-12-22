from django.core.management.base import BaseCommand
from core.models import JournalAcces, forcer


class Command(BaseCommand):
    help = "Démo : modifie la première ligne du journal sans recalculer son empreinte."

    def handle(self, *args, **options):
        ligne = JournalAcces.objects.order_by("id").first()
        if not ligne:
            self.stdout.write("Journal vide.")
            return
        forcer(ligne.pk, finalite="Texte falsifié")
        self.stdout.write(f"Ligne {ligne.pk} modifiée.")
