import hashlib, hmac, json
from datetime import timedelta
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import connection, models, transaction
from django.utils import timezone
from . import chiffrement


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ETUDIANT = "etudiant", "Étudiant"
        SCOLARITE = "scolarite", "Agent de scolarité"
        MEDICAL = "medical", "Agent médical"
        ADMINISTRATIF = "administratif", "Personnel administratif"
        SECURITE = "securite", "Responsable sécurité"
    role = models.CharField(max_length=20, choices=Role.choices)
    echecs = models.PositiveSmallIntegerField(default=0)
    bloque_jusqua = models.DateTimeField(null=True, blank=True)


class Note(models.Model):
    etudiant = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    cours = models.CharField(max_length=100)
    note = models.DecimalField(max_digits=4, decimal_places=2)


class Consentement(models.Model):
    etudiant = models.ForeignKey(Utilisateur, on_delete=models.PROTECT)
    finalite = models.CharField(max_length=40)
    actif = models.BooleanField(default=True)


class Alerte(models.Model):
    agent = models.ForeignKey(Utilisateur, on_delete=models.PROTECT)
    date = models.DateTimeField(auto_now_add=True)


class JournalAcces(models.Model):
    agent = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="+")
    etudiant = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="+")
    categorie = models.CharField(max_length=30)
    finalite = models.CharField(max_length=200)
    autorise = models.BooleanField()
    date = models.DateTimeField()
    motif = models.CharField(max_length=40, blank=True, default="")
    ip = models.CharField(max_length=45, blank=True, default="")
    precedente = models.CharField(max_length=64)
    empreinte = models.CharField(max_length=64)

    def calculer(self):
        donnees = [self.agent_id, self.etudiant_id, self.categorie, self.finalite,
                   self.autorise, self.date.isoformat(), self.precedente,
                   self.motif, self.ip]
        return hmac.new(settings.JOURNAL_CLE.encode(), json.dumps(donnees).encode(),
                        hashlib.sha256).hexdigest()

    @classmethod
    @transaction.atomic
    def ajouter(cls, **champs):
        dernier = cls.objects.order_by("-id").first()
        ligne = cls(date=timezone.now(),
                    precedente=dernier.empreinte if dernier else "0" * 64, **champs)
        ligne.empreinte = ligne.calculer()
        Notification.pour_journal(ligne)
        ligne.save()
        return ligne

    @classmethod
    def premiere_anomalie(cls):
        attendue = "0" * 64
        for ligne in cls.objects.order_by("id"):
            if ligne.precedente != attendue or ligne.empreinte != ligne.calculer():
                return ligne.id
            attendue = ligne.empreinte
        return None


TRIGGERS = [f"CREATE TRIGGER IF NOT EXISTS journal_no_{a} BEFORE {a} ON core_journalacces "
            "BEGIN SELECT RAISE(ABORT, 'journal en ajout seul'); END" for a in ("update", "delete")]


def forcer(pk, **champs):
    """Démo et tests seulement : simule un administrateur qui retire la protection."""
    with transaction.atomic(), connection.cursor() as c:
        for a in ("update", "delete"):
            c.execute(f"DROP TRIGGER IF EXISTS journal_no_{a}")
        JournalAcces.objects.filter(pk=pk).update(**champs)
        for sql in TRIGGERS:
            c.execute(sql)


class DossierMedical(models.Model):
    """Données fictives, chiffrées en base (EF-C1)."""
    etudiant = models.OneToOneField(Utilisateur, on_delete=models.PROTECT)
    dek_chiffree = models.BinaryField()
    donnees = models.BinaryField()

    def _contexte(self):
        # Lie le chiffré à son étudiant : un bloc déplacé devient illisible.
        return f"dossier:{self.etudiant_id}".encode()

    def sceller(self, **champs):
        self.dek_chiffree, self.donnees = chiffrement.sceller(champs, self._contexte())

    def lire(self):
        return chiffrement.ouvrir(self.dek_chiffree, self.donnees, self._contexte())


class AccesUrgence(models.Model):
    agent = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="+")
    etudiant = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="+")
    justification = models.CharField(max_length=150)
    debut = models.DateTimeField(default=timezone.now)
    expiration = models.DateTimeField()
    avis = models.CharField(max_length=10, blank=True, default="")


class Notification(models.Model):
    destinataire = models.ForeignKey(Utilisateur, on_delete=models.PROTECT)
    message = models.CharField(max_length=300)
    date = models.DateTimeField(auto_now_add=True)

    SENSIBLES = ("medical",)

    @classmethod
    def pour_journal(cls, ligne):
        """EF-E4 : accès à une catégorie sensible, refus répétés."""
        agent, qui = ligne.agent, ligne.etudiant
        if ligne.autorise:
            if ligne.categorie in cls.SENSIBLES:
                cls.objects.create(destinataire=qui, message=(
                    f"Donnée sensible ({ligne.categorie}) consultée par {agent.first_name}."))
            return
        depuis = ligne.date - timedelta(minutes=10)
        # +1 : la ligne en cours n'est pas encore enregistrée.
        refus = 1 + JournalAcces.objects.filter(
            agent=agent, etudiant=qui, autorise=False, date__gte=depuis).count()
        message = f"Tentatives d’accès refusées à répétition par {agent.first_name} ({agent.username})."
        if refus >= 3 and not cls.objects.filter(
                destinataire=qui, message=message, date__gte=depuis).exists():
            cls.objects.create(destinataire=qui, message=message)
