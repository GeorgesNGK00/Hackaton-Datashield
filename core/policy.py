# Tout ce qui n'est pas listé ici est refusé.
REGLES = {("scolarite", "notes")}


def autorise(role, categorie):
    return (role, categorie) in REGLES
