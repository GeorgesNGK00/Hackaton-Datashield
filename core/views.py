from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import JournalAcces, Note, Utilisateur
from .policy import autorise


@login_required
def accueil(request):
    u = request.user
    if u.role == "etudiant":
        historique = JournalAcces.objects.filter(etudiant=u).select_related("agent").order_by("-id")
        return render(request, "etudiant.html", {"historique": historique})

    etudiants = Utilisateur.objects.filter(role="etudiant")
    contexte = {"etudiants": etudiants}
    if request.method == "POST":
        choix = request.POST.get("etudiant", "")
        finalite = request.POST.get("finalite", "").strip()[:200]
        if not choix.isdigit() or not finalite:
            contexte["erreur"] = "Choisissez un étudiant et saisissez la finalité."
        else:
            etudiant = get_object_or_404(etudiants, pk=choix)
            ok = autorise(u.role, "notes")
            JournalAcces.ajouter(agent=u, etudiant=etudiant, categorie="notes",
                                 finalite=finalite, autorise=ok)
            contexte.update(consulte=etudiant, ok=ok)
            if ok:  # les notes ne sont lues qu'après autorisation
                contexte["notes"] = Note.objects.filter(etudiant=etudiant)
    return render(request, "agent.html", contexte)


@login_required
@require_POST
def verifier(request):
    anomalie = JournalAcces.premiere_anomalie()
    return render(request, "integrite.html", {"anomalie": anomalie})
