# Compte rendu (22/12/2026)

## Historique
1. MVP Django : rôles, refus par défaut, journal chaîné, écrans agent et étudiant.
2. Signature HMAC du journal (clé `journal.cle`).
3. Cette session, après lecture du cahier : finalités contrôlées (EF-B1), consentement révocable (EF-B4, scénario 4), motif et IP au journal, triggers d’ajout seul (EF-D2), alerte après 3 refus en 10 min, console sécurité, vérification réservée à ce rôle. 7 tests réussis (client de test Django ; affichage non vérifié en navigateur).

4. EF-B5 : accès d’urgence médical (motif de 10 à 150 caractères, 30 minutes, notification de l’étudiant et de la sécurité, chaque lecture au journal, revue a posteriori). `.gitignore`, base et caches retirés de Git, clé Django sortie du code. 11 tests réussis ; affichage non vérifié en navigateur.

Format du journal inchangé. Pour EF-B5, le motif saisi est dans le champ `finalite` (donc signé) et une autorisation porte le motif `EMERGENCY_ACCESS`.

5. EF-C1, C2, C5 (sans rotation) : dossier médical fictif chiffré en AES-256-GCM par enveloppe, KEK hors base (`DATASHIELD_KEK` ou `kek.cle`). 14 tests réussis.

6. EF-E4 (accès d’urgence, consultation médicale, 3 refus en 10 minutes) et EF-E6 (filtres période, catégorie, service). Notifications dans l’application seulement. 17 tests réussis.

7. EF-A2 (Argon2id, verrouillage 15 minutes après 5 échecs) et journalisation des révocations de consentement. 20 tests réussis. EF-D4 reste partiel : pas encore d’actions d’administration (politique, rotation de clé) à journaliser. Le verrouillage permet à un tiers de bloquer un compte exprès.

## Écart d’architecture à assumer
Le cahier prévoit Spring Boot, React, PostgreSQL, Docker. Le code est en Django et SQLite, en un seul bloc : pas de passerelle ni d’UniSys séparé. À dire au jury, ou à faire évoluer par décision de l’équipe.

## État par rapport au cahier
| Élément | État |
|---|---|
| Scénarios 1 et 2 | Couverts (sans filtrage par champ ni appel à UniSys) |
| Scénario 3 | Filtres et notifications faits et testés |
| Scénario 4 | Couvert (délai de 5 s non mesuré) |
| Scénario 5 | Manque : cloisonnement, HMAC des requêtes, nonce |
| Authentification | Partiel : Argon2id et verrouillage faits ; ni JWT, ni inscription |
| Chiffrement AES-256-GCM (EF-C) | Partiel : dossier médical chiffré (C1, C2, C5 sans rotation) |
| Accès d’urgence (EF-B5) | Fait et testé (notifications dans l’application seulement) |
| Notifications (EF-E4) | Fait et testé (dans l’application) |
| Infos personnelles (EF-E1) | Manque |
| Administration (EF-F1, F2, F5), traitement des alertes | Manque |
| Journalisation des actions d’administration et des révocations (EF-D4) | Manque |

## Limites
La suppression des dernières lignes par un administrateur de la base n’est pas détectée. Les triggers peuvent être retirés par lui. `DEBUG=True` et clé de démo : usage local uniquement.
Manquent : rotation de la KEK, pseudonymisation (EF-C3), filtrage par champ (EF-C4). Les notes et les motifs restent en clair. La table des accès d’urgence (dont l’avis de revue) n’est pas signée. Deux écritures simultanées au journal ne sont ni protégées explicitement ni testées. L’ancienne clé de démo Django reste dans l’historique Git.
