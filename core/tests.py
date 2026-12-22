from io import StringIO
from django.core.management import call_command
from django.db import DatabaseError, transaction
from django.test import TestCase
from .models import Alerte, Consentement, JournalAcces, Utilisateur, forcer


class Scenarios(TestCase):
    def setUp(self):
        call_command("demo", stdout=StringIO())
        self.etudiant = Utilisateur.objects.get(username="etudiant")

    def login(self, nom):
        self.client.login(username=nom, password="demo12345")

    def consulter(self, qui, finalite="TRANSCRIPT_ISSUANCE"):
        self.login(qui)
        return self.client.post("/", {"etudiant": self.etudiant.id, "finalite": finalite})

    def test_EF_B2_autorise_et_refuse(self):
        self.assertContains(self.consulter("scolarite"), "Bases de données")
        r = self.consulter("medical")
        self.assertNotIn("notes", r.context)
        self.assertEqual(JournalAcces.objects.last().motif, "NO_MATCHING_POLICY")

    def test_EF_B4_revocation(self):
        self.assertContains(self.consulter("admin_intl", "MOBILITY_FILE"), "Bases de données")
        c = Consentement.objects.get()
        self.login("etudiant")
        self.client.post(f"/revoquer/{c.id}/")
        self.assertNotIn("notes", self.consulter("admin_intl", "MOBILITY_FILE").context)
        self.assertEqual(JournalAcces.objects.last().motif, "CONSENT_REVOKED")

    def test_revocation_par_un_tiers_interdite(self):
        self.login("medical")
        c = Consentement.objects.get()
        self.assertEqual(self.client.post(f"/revoquer/{c.id}/").status_code, 404)

    def test_alerte_apres_trois_refus(self):
        for _ in range(4):
            self.consulter("medical")
        self.assertEqual(Alerte.objects.count(), 1)

    def test_EF_D2_ajout_seul(self):
        self.consulter("scolarite")
        with self.assertRaises(DatabaseError), transaction.atomic():
            JournalAcces.objects.all().delete()

    def test_EF_D3_falsification(self):
        self.consulter("scolarite")
        self.assertIsNone(JournalAcces.premiere_anomalie())
        l = JournalAcces.objects.get()
        forcer(l.pk, motif="x")
        self.assertEqual(JournalAcces.premiere_anomalie(), l.pk)

    def test_verification_reservee_a_la_securite(self):
        self.login("scolarite")
        self.assertEqual(self.client.post("/verifier/").status_code, 403)
        self.login("securite")
        self.assertContains(self.client.post("/verifier/"), "intègre")
