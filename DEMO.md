# Démonstration de 5 minutes
Avant : `migrate`, `demo`, `runserver`, sur une base neuve.

1. (0:00) Le problème : un étudiant ne sait pas qui consulte ses données.
2. (0:30) Connexion `scolarite`, finalité « Établir un relevé », Consulter : les notes s’affichent. Se déconnecter.
3. (1:30) Connexion `medical`, finalité « Visite médicale » : refus, aucune note lue. Se déconnecter.
4. (2:30) Connexion `etudiant` : les deux accès, le refus en rouge.
5. (3:15) « Vérifier l’intégrité » : journal intègre.
6. (3:45) Dans un second terminal : `python manage.py falsifier`, puis vérifier à nouveau : anomalie détectée.
7. (4:30) Limites et suite : supprimer les dernières lignes ou recalculer toute la chaîne n’est pas détecté ; HMAC et ancrage externe prévus.
