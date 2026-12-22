# (rôle, catégorie, finalité) -> consentement requis. Absent = refusé.
FINALITES = {"TRANSCRIPT_ISSUANCE": "Établissement du relevé de notes",
             "MOBILITY_FILE": "Dossier de mobilité"}
REGLES = {("scolarite", "notes", "TRANSCRIPT_ISSUANCE"): False,
          ("administratif", "notes", "MOBILITY_FILE"): True}


def decider(role, categorie, finalite, consentement):
    """Retourne (autorisé, motif de refus)."""
    requis = REGLES.get((role, categorie, finalite))
    if requis is None:
        return False, "NO_MATCHING_POLICY"
    if requis and not consentement:
        return False, "CONSENT_REVOKED"
    return True, ""
