# Registre des accès (démo, Python 3.12+)
Installation : `pip install -r requirements.txt` puis `python manage.py migrate`
Données de test : `python manage.py demo`
Lancement : `python manage.py runserver` puis ouvrir http://127.0.0.1:8000
Comptes : `etudiant`, `scolarite`, `medical`, `admin_intl`, `securite` (mot de passe `demo12345`)
Tests : `python manage.py test core` ; état détaillé : `COMPTE_RENDU.md` ; reprise par une IA : `PROMPT_IA.md`
Après mise à jour : supprimer l’ancienne `db.sqlite3`, puis `migrate` et `demo`.
Accès d’urgence : compte `medical`, formulaire en bas de page. Les clés `journal.cle` et `django.cle` sont créées au lancement et restent hors de Git.
Chiffrement : faire `pip install -r requirements.txt`. La clé maîtresse vient de `DATASHIELD_KEK` (64 caractères hexadécimaux) ; sinon `kek.cle` est créé localement. Perdre cette clé rend les dossiers illisibles.
L’étudiant reçoit les notifications dans l’application et peut filtrer son historique.
Après 5 mots de passe faux, le compte est bloqué 15 minutes (`python manage.py shell -c "from core.models import Utilisateur as U; U.objects.update(echecs=0, bloque_jusqua=None)"` pour débloquer).
