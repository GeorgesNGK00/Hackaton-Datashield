"""EF-B5 : accès exceptionnel (bris de glace)."""
from datetime import timedelta
from cryptography.exceptions import InvalidTag
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import AccesUrgence, DossierMedical, JournalAcces, Notification, Utilisateur
from .views import signaler

DUREE = timedelta(minutes=30)


def journaliser(request, etudiant, finalite, ok, motif, categorie="medical"):
    JournalAcces.ajouter(agent=request.user, etudiant=etudiant, categorie=categorie,
                         finalite=finalite, autorise=ok, motif=motif,
                         ip=request.META.get("REMOTE_ADDR", ""))
    if not ok:
        signaler(request.user)


@login_required
@require_POST
def demander(request):
    choix = request.POST.get("etudiant", "")
    if not choix.isdigit():
        return redirect("/")
    etudiant = get_object_or_404(Utilisateur, pk=choix, role="etudiant")
    if request.user.role != "medical":
        journaliser(request, etudiant, "URGENCE", False, "NO_MATCHING_POLICY")
        raise PermissionDenied
    justification = request.POST.get("justification", "").strip()
    if not 10 <= len(justification) <= 150:
        journaliser(request, etudiant, "URGENCE", False, "JUSTIFICATION_INVALID")
        return render(request, "urgence.html",
                      {"erreur": "Motif obligatoire (10 à 150 caractères)."}, status=400)
    with transaction.atomic():
        acces = AccesUrgence.objects.create(
            agent=request.user, etudiant=etudiant, justification=justification,
            expiration=timezone.now() + DUREE)
        message = (f"Accès d’urgence au dossier médical de {etudiant.first_name} par "
                   f"{request.user.first_name} : {justification}")
        for u in [etudiant, *Utilisateur.objects.filter(role="securite", is_active=True)]:
            Notification.objects.create(destinataire=u, message=message)
    return redirect(f"/urgence/{acces.pk}/")


@login_required
def dossier(request, pk):
    acces = get_object_or_404(AccesUrgence, pk=pk, agent=request.user)
    ok = request.user.role == "medical" and timezone.now() < acces.expiration
    # Le motif saisi est placé dans "finalite", donc couvert par la signature du journal.
    journaliser(request, acces.etudiant, f"URGENCE : {acces.justification}", ok,
                "EMERGENCY_ACCESS" if ok else "EMERGENCY_EXPIRED")
    if not ok:
        return render(request, "urgence.html", {"erreur": "Accès expiré."}, status=403)
    # EF-C2 : déchiffrement seulement ici, après autorisation, en mémoire.
    fiche = DossierMedical.objects.filter(etudiant=acces.etudiant).first()
    try:
        clair = fiche.lire() if fiche else None
    except InvalidTag:
        return render(request, "urgence.html",
                      {"erreur": "Dossier illisible : clé incorrecte ou données altérées."},
                      status=500)
    return render(request, "urgence.html", {"acces": acces, "dossier": clair})


@login_required
@require_POST
def revue(request, pk):
    if request.user.role != "securite":
        raise PermissionDenied
    avis = request.POST.get("avis")
    if avis in ("valide", "conteste"):
        with transaction.atomic():
            acces = get_object_or_404(AccesUrgence, pk=pk)
            if AccesUrgence.objects.filter(pk=pk, avis="").update(avis=avis):
                journaliser(request, acces.etudiant, f"REVUE urgence {pk} : {avis}",
                            True, "", categorie="revue")
    return redirect("/")
