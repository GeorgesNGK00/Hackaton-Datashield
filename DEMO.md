# Démonstration (environ 5 minutes)
Avant : supprimer `db.sqlite3`, puis `migrate`, `demo`, `runserver`. Mot de passe : `demo12345`.

1. `scolarite`, finalité relevé : notes affichées.
2. `medical` : refus. Répéter 3 fois au total pour déclencher une alerte.
3. `admin_intl`, dossier de mobilité : autorisé grâce au consentement.
4. `etudiant` : historique, puis Révoquer.
5. `admin_intl` à nouveau : refus.
6. `securite` : alerte, journal, Vérifier l’intégrité.
7. Terminal : `python manage.py falsifier` (retire la protection, comme un administrateur), puis vérifier : anomalie.
8. Limites : voir `COMPTE_RENDU.md`.
