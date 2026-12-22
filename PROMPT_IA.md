# Prompt de relais (à donner à l’IA suivante avec le dépôt)

Tu reprends DataShield, projet de hackathon : https://github.com/GeorgesNGK00/Hackaton-Datashield
Réponds en français.

1. Lis d’abord `COMPTE_RENDU.md`, puis le cahier des charges (`.docx` à la racine), puis le code. Vérifie que le compte rendu correspond au code et lance `python manage.py test core`.
2. Garde Django, sauf décision contraire de l’équipe.
3. Prends le premier manque non traité de cette liste : ~~(a) accès d’urgence EF-B5~~ (fait) ; (b) notifications EF-E4 et filtres d’historique ; (c) AES-256-GCM par enveloppe sur un champ médical fictif, clé maîtresse hors dépôt (bibliothèque `cryptography`) ; (d) verrouillage de connexion EF-A2 ; (e) journalisation des révocations EF-D4 ; (f) API signée HMAC avec horodatage et nonce (scénario 5) ; (g) écritures simultanées du journal (verrou et test).
4. Règles : refus par défaut ; aucune donnée lue avant autorisation ; ne jamais réécrire le journal ni casser son format sans le signaler ; ajoute un test par exigence, avec son identifiant ; aucun secret dans Git ; n’annonce pas comme fait ce qui n’est pas testé.
5. Avant de t’arrêter : mets à jour `COMPTE_RENDU.md` (fait, testé, manquant), `README.md`, `DEMO.md` et la liste de ce prompt, pour que l’IA suivante puisse continuer de la même façon, et recopie cette consigne.
6. Si tu ne peux pas pousser sur GitHub, fournis un zip et les commandes à exécuter.
