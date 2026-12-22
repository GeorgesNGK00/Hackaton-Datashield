from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import (AccesUrgence, Alerte, Consentement, JournalAcces, Note,
                     Notification, Utilisateur)
from .policy import FINALITES, decider


def lire_date(texte):
    try:
        return parse_date(texte)
    except ValueError:  # ex. 2026-02-31
        return None


@login_required
def accueil(request):
    u = request.user
    notifications = Notification.objects.filter(destinataire=u).order_by("-id")
    if u.role == "etudiant":
        historique = JournalAcces.objects.filter(etudiant=u).select_related("agent").order_by("-id")
        # EF-E6 : les filtres ne font que restreindre les lignes de cet étudiant.
        filtres = {k: request.GET.get(k, "") for k in ("du", "au", "categorie", "service")}
        for cle, champ in (("du", "date__date__gte"), ("au", "date__date__lte")):
            jour = lire_date(filtres[cle])
            if jour:
                historique = historique.filter(**{champ: jour})
        if filtres["categorie"]:
            historique = historique.filter(categorie=filtres["categorie"])
        if filtres["service"]:
            historique = historique.filter(agent__role=filtres["service"])
        return render(request, "etudiant.html", {
            "filtres": filtres, "services": Utilisateur._meta.get_field("role").choices,
            "notifications": notifications, "historique": historique, "consentements": Consentement.objects.filter(etudiant=u)})
    if u.role == "securite":
        return render(request, "securite.html", {
            "notifications": notifications,
            "urgences": AccesUrgence.objects.select_related("agent", "etudiant").order_by("-id"),
            "journal": JournalAcces.objects.select_related("agent", "etudiant").order_by("-id")[:100],
            "alertes": Alerte.objects.select_related("agent").order_by("-id")})

    etudiants = Utilisateur.objects.filter(role="etudiant")
    contexte = {"etudiants": etudiants, "finalites": FINALITES}
    if request.method == "POST":
        choix = request.POST.get("etudiant", "")
        finalite = request.POST.get("finalite", "")
        if not choix.isdigit() or finalite not in FINALITES:
            contexte["erreur"] = "Choisissez un étudiant et une finalité."
        else:
            etudiant = get_object_or_404(etudiants, pk=choix)
            consentement = Consentement.objects.filter(
                etudiant=etudiant, finalite=finalite, actif=True).exists()
            ok, motif = decider(u.role, "notes", finalite, consentement)
            JournalAcces.ajouter(agent=u, etudiant=etudiant, categorie="notes", finalite=finalite,
                                 autorise=ok, motif=motif, ip=request.META.get("REMOTE_ADDR", ""))
            if not ok:
                signaler(u)
            contexte.update(consulte=etudiant, ok=ok)
            if ok:  # les notes ne sont lues qu'après autorisation
                contexte["notes"] = Note.objects.filter(etudiant=etudiant)
    return render(request, "agent.html", contexte)


@login_required
@require_POST
def verifier(request):
    if request.user.role != "securite":
        raise PermissionDenied
    anomalie = JournalAcces.premiere_anomalie()
    return render(request, "integrite.html", {"anomalie": anomalie})


def signaler(agent):
    """Alerte à partir de 3 refus en 10 minutes, une seule par fenêtre."""
    depuis = timezone.now() - timedelta(minutes=10)
    refus = JournalAcces.objects.filter(agent=agent, autorise=False, date__gte=depuis).count()
    if refus >= 3 and not Alerte.objects.filter(agent=agent, date__gte=depuis).exists():
        Alerte.objects.create(agent=agent)


@login_required
@require_POST
def revoquer(request, pk):
    c = get_object_or_404(Consentement, pk=pk, etudiant=request.user)
    with transaction.atomic():
        # Une seule ligne de journal, même si le formulaire est envoyé deux fois.
        if Consentement.objects.filter(pk=c.pk, actif=True).update(actif=False):
            JournalAcces.ajouter(agent=request.user, etudiant=request.user,
                                 categorie="consentement",
                                 finalite=f"REVOCATION : {c.finalite}", autorise=True,
                                 motif="", ip=request.META.get("REMOTE_ADDR", ""))
    return redirect("/")
