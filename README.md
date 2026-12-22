# Registre des accès (démo, Python 3.12+)
Installation : `pip install -r requirements.txt` puis `python manage.py migrate`
Données de test : `python manage.py demo`
Lancement : `python manage.py runserver` puis ouvrir http://127.0.0.1:8000
Comptes : `etudiant`, `scolarite`, `medical` (mot de passe `demo12345`)
Tests : `python manage.py test core` ; journal signé par HMAC (clé `journal.cle`, à ne pas publier) ; prévus : chiffrement, notifications, consentements, Docker
