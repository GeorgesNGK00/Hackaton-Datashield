from datetime import timedelta
from io import StringIO
from django.core.management import call_command
from django.db import DatabaseError, transaction
from django.test import TestCase
from django.utils import timezone
from unittest.mock import patch
from cryptography.exceptions import InvalidTag
from .models import DossierMedical, AccesUrgence, Alerte, Consentement, JournalAcces, Notification, Utilisateur, forcer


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

    def urgence(self, qui="medical", motif="Malaise grave en cours"):
        self.login(qui)
        return self.client.post("/urgence/", {"etudiant": self.etudiant.id,
                                              "justification": motif}, follow=True)

    def test_EF_B5_motif_duree_notification(self):
        self.assertContains(self.urgence(), "Pénicilline")
        a = AccesUrgence.objects.get()
        self.assertAlmostEqual((a.expiration - a.debut).total_seconds(), 1800, delta=5)
        self.assertEqual({n.destinataire.username for n in Notification.objects.all()},
                         {"etudiant", "securite"})
        self.assertIn("Malaise grave", JournalAcces.objects.last().finalite)
        self.assertIsNone(JournalAcces.premiere_anomalie())

    def test_EF_B5_expiration(self):
        self.urgence()
        AccesUrgence.objects.update(expiration=timezone.now() - timedelta(seconds=1))
        r = self.client.get(f"/urgence/{AccesUrgence.objects.get().pk}/")
        self.assertNotContains(r, "Pénicilline", status_code=403)
        self.assertEqual(JournalAcces.objects.last().motif, "EMERGENCY_EXPIRED")

    def test_EF_B5_refus(self):
        self.assertEqual(self.urgence("scolarite").status_code, 403)
        self.assertEqual(self.urgence(motif="   ").status_code, 400)
        self.assertFalse(AccesUrgence.objects.exists())
        self.assertFalse(Notification.objects.exists())
        self.urgence()
        url = f"/urgence/{AccesUrgence.objects.get().pk}/"
        self.login("scolarite")
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_EF_B5_revue(self):
        self.urgence()
        url = f"/urgence/{AccesUrgence.objects.get().pk}/revue/"
        self.assertEqual(self.client.post(url, {"avis": "valide"}).status_code, 403)
        self.login("securite")
        self.client.post(url, {"avis": "conteste"})
        self.client.post(url, {"avis": "valide"})
        self.assertEqual(AccesUrgence.objects.get().avis, "conteste")

    def test_EF_C1_chiffre_en_base(self):
        f = DossierMedical.objects.get()
        self.assertNotIn("Pénicilline".encode(), bytes(f.donnees))
        avant = bytes(f.donnees)
        f.sceller(**f.lire())
        self.assertNotEqual(avant, bytes(f.donnees))
        f.etudiant_id += 1
        with self.assertRaises(InvalidTag):
            f.lire()

    def test_EF_C2_pas_de_dechiffrement_sans_autorisation(self):
        with patch.object(DossierMedical, "lire") as lire:
            self.urgence("scolarite")
            lire.assert_not_called()

    def test_EF_C5_mauvaise_kek(self):
        with self.settings(KEK=bytes(32)), self.assertRaises(InvalidTag):
            DossierMedical.objects.get().lire()

    def test_EF_E4_acces_sensible(self):
        self.urgence()
        self.assertTrue(Notification.objects.filter(
            destinataire=self.etudiant, message__startswith="Donnée sensible").exists())

    def test_EF_E4_refus_repetes(self):
        refus = Notification.objects.filter(destinataire=self.etudiant,
                                            message__startswith="Tentatives")
        for attendu in (0, 0, 1, 1):
            self.urgence("scolarite")
            self.assertEqual(refus.count(), attendu)

    def test_EF_E6_filtres(self):
        self.urgence()
        self.login("etudiant")
        def lignes(q):
            return len(self.client.get("/?" + q).context["historique"])
        self.assertEqual(lignes(""), 1)
        self.assertEqual(lignes("categorie=medical&service=medical"), 1)
        self.assertEqual(lignes("categorie=notes"), 0)
        self.assertEqual(lignes("service=scolarite"), 0)
        self.assertEqual(lignes("au=2000-01-01"), 0)
        self.assertEqual(lignes("du=2026-02-31"), 1)

    def connecter(self, mdp):
        self.client.logout()
        self.client.post("/connexion/", {"username": "etudiant", "password": mdp})
        return "_auth_user_id" in self.client.session

    def test_EF_A2_verrouillage(self):
        for _ in range(5):
            self.assertFalse(self.connecter("faux"))
        self.assertFalse(self.connecter("demo12345"))
        self.assertTrue(Notification.objects.filter(message__contains="verrouillé").exists())
        Utilisateur.objects.update(bloque_jusqua=timezone.now() - timedelta(seconds=1))
        self.assertTrue(self.connecter("demo12345"))

    def test_EF_A2_argon2id(self):
        self.assertTrue(Utilisateur.objects.get(username="etudiant").password.startswith("argon2$argon2id"))

    def test_EF_D4_revocation_journalisee(self):
        self.login("etudiant")
        url = f"/revoquer/{Consentement.objects.get().pk}/"
        avant = JournalAcces.objects.count()
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(JournalAcces.objects.count(), avant + 1)
        self.assertEqual(JournalAcces.objects.last().categorie, "consentement")
        self.assertIsNone(JournalAcces.premiere_anomalie())
