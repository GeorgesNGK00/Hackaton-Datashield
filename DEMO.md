# Démonstration (environ 5 minutes)
Avant : supprimer `db.sqlite3`, puis `migrate`, `demo`, `runserver`. Mot de passe : `demo12345`.

1. `scolarite`, finalité relevé : notes affichées.
2. `medical` : refus. Répéter 3 fois au total pour déclencher une alerte.
3. `admin_intl`, dossier de mobilité : autorisé grâce au consentement.
4. `etudiant` : historique, puis Révoquer.
5. `admin_intl` à nouveau : refus.
6. `securite` : alerte, journal, Vérifier l’intégrité.
7. Terminal : `python manage.py falsifier` (retire la protection, comme un administrateur), puis vérifier : anomalie.
Urgence (avant l’étape 7) : `medical` saisit un motif et ouvre le dossier ; `etudiant` voit la notification ; `securite` valide ou conteste.
Chiffrement : `python manage.py shell -c "from core.models import DossierMedical as D; print(bytes(D.objects.get().donnees).hex())"` montre que la base ne contient que du chiffré.
Notifications : après 3 tentatives refusées sur le même étudiant, il est averti. Il peut filtrer son historique par période, catégorie et service.
Verrouillage : 5 mots de passe faux, puis le bon est refusé ; `securite` voit la notification. Une révocation apparaît dans l’historique de l’étudiant.
8. Limites : voir `COMPTE_RENDU.md`.
