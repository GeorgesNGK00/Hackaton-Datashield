from django.core.management import call_command
from django.test import TestCase
from .models import JournalAcces, Utilisateur


class Scenarios(TestCase):
    def setUp(self):
        call_command("demo", stdout=__import__("io").StringIO())
        self.etudiant = Utilisateur.objects.get(username="etudiant")

    def consulter(self, qui):
        self.client.login(username=qui, password="demo12345")
        return self.client.post("/", {"etudiant": self.etudiant.id, "finalite": "Relevé"})

    def test_autorise(self):
        self.assertContains(self.consulter("scolarite"), "Bases de données")
        self.assertTrue(JournalAcces.objects.get().autorise)

    def test_refuse(self):
        r = self.consulter("medical")
        self.assertContains(r, "Accès refusé")
        self.assertNotIn("notes", r.context)
        self.assertFalse(JournalAcces.objects.get().autorise)

    def test_historique(self):
        self.consulter("medical")
        self.client.login(username="etudiant", password="demo12345")
        self.assertContains(self.client.get("/"), 'class="refus"')

    def test_falsification(self):
        self.consulter("scolarite")
        self.consulter("medical")
        self.assertIsNone(JournalAcces.premiere_anomalie())
        call_command("falsifier", stdout=__import__("io").StringIO())
        self.assertEqual(JournalAcces.premiere_anomalie(), JournalAcces.objects.order_by("id")[0].id)
