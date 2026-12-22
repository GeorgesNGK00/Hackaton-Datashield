from django.core.management.base import BaseCommand
from core.models import Consentement, DossierMedical, Note, Utilisateur

MDP = "demo12345"


class Command(BaseCommand):
    def handle(self, *args, **options):
        comptes = {}
        for nom, prenom, role in [("etudiant", "Awa", "etudiant"),
                                  ("scolarite", "Paul", "scolarite"),
                                  ("medical", "Marie", "medical"),
                                  ("admin_intl", "Jean", "administratif"),
                                  ("securite", "Rose", "securite")]:
            u, _ = Utilisateur.objects.get_or_create(
                username=nom, defaults={"first_name": prenom, "role": role})
            u.set_password(MDP)
            u.save()
            comptes[nom] = u
        for cours, note in [("Bases de données", 15), ("Réseaux", 12.5), ("Sécurité", 16)]:
            Note.objects.get_or_create(etudiant=comptes["etudiant"], cours=cours,
                                       defaults={"note": note})
        if not DossierMedical.objects.filter(etudiant=comptes["etudiant"]).exists():
            fiche = DossierMedical(etudiant=comptes["etudiant"])
            fiche.sceller(groupe_sanguin="O+", allergies="Pénicilline (fictif)")
            fiche.save()
        Consentement.objects.update_or_create(etudiant=comptes["etudiant"],
            finalite="MOBILITY_FILE", defaults={"actif": True})
        self.stdout.write(f"Comptes : etudiant, scolarite, medical, admin_intl, securite (mot de passe : {MDP})")
