import re
from datetime import datetime

MIN_TITRE = 1
MAX_TITRE = 200

MIN_AUTEUR = 2
MAX_AUTEUR = 100

ISBN_RE = re.compile(r"^(97[8-9])?[0-9]{9}[0-9X]$")
TITRE_RE = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ0-9'’\"\-:;,!?.\s]{1,200}$")
AUTEUR_RE = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ'’\-\s]{2,100}$")

# Archives globales pour les livres supprimés
archives_livres = []


def normaliser_texte(s: str) -> str:
    """Normalise une chaîne de caractères"""
    return " ".join((s or "").strip().split())


def lire_non_vide(prompt: str) -> str:
    """Lit une saisie non vide"""
    while True:
        s = normaliser_texte(input(prompt))
        if s:
            return s
        print("Erreur: saisie vide. Veuillez réessayer.")


def valider_isbn(raw: str) -> tuple[str | None, str | None]:
    """Valide un ISBN (format 10 ou 13 chiffres)"""
    raw = normaliser_texte(raw).replace("-", "").replace(" ", "")

    if not raw:
        return None, "ISBN vide."

    if not ISBN_RE.match(raw):
        return None, "ISBN invalide. Format attendu: 10 ou 13 chiffres (le dernier peut être X pour ISBN-10)."

    return raw, None


def valider_titre(raw: str) -> tuple[str | None, str | None]:
    """Valide un titre de livre"""
    raw = normaliser_texte(raw)

    if not raw:
        return None, "Titre vide."
    if len(raw) < MIN_TITRE or len(raw) > MAX_TITRE:
        return None, f"Titre invalide: longueur attendue entre {MIN_TITRE} et {MAX_TITRE}."
    if not TITRE_RE.match(raw):
        return None, "Titre invalide: caractères non autorisés."

    return raw, None


def valider_auteur(raw: str) -> tuple[str | None, str | None]:
    """Valide un nom d'auteur"""
    raw = normaliser_texte(raw)

    if not raw:
        return None, "Auteur vide."
    if len(raw) < MIN_AUTEUR or len(raw) > MAX_AUTEUR:
        return None, f"Auteur invalide: longueur attendue entre {MIN_AUTEUR} et {MAX_AUTEUR}."
    if not AUTEUR_RE.match(raw):
        return None, "Auteur invalide: caractères non autorisés."

    return raw, None


def lire_isbn() -> str:
    """Lit et valide un ISBN"""
    while True:
        raw = lire_non_vide("ISBN : ")
        v, err = valider_isbn(raw)
        if v is not None:
            return v
        print(f"Erreur: {err}")


def lire_titre() -> str:
    """Lit et valide un titre"""
    while True:
        raw = lire_non_vide("Titre : ")
        v, err = valider_titre(raw)
        if v is not None:
            return v
        print(f"Erreur: {err}")


def lire_auteur() -> str:
    """Lit et valide un auteur"""
    while True:
        raw = lire_non_vide("Auteur : ")
        v, err = valider_auteur(raw)
        if v is not None:
            return v
        print(f"Erreur: {err}")


def livre_existe(livres: dict, isbn: str) -> bool:
    """Vérifie si un livre existe déjà par son ISBN"""
    return isbn in livres


def ajouter_livre(livres: dict, isbn: str, titre: str, auteur: str) -> None:
    """Ajoute un nouveau livre"""
    if isbn in livres:
        raise ValueError("Un livre avec cet ISBN existe déjà.")

    livres[isbn] = {
        "isbn": isbn,
        "titre": titre,
        "auteur": auteur,
        "disponible": True,
        "date_ajout": datetime.now().strftime("%d/%m/%Y %H:%M")
    }


def emprunter_livre(livres: dict, isbn: str) -> None:
    """Emprunte un livre (le rend indisponible)"""
    if isbn not in livres:
        raise KeyError("Livre introuvable avec cet ISBN.")

    if not livres[isbn]["disponible"]:
        raise ValueError("Ce livre est déjà emprunté.")

    livres[isbn]["disponible"] = False
    livres[isbn]["date_emprunt"] = datetime.now().strftime("%d/%m/%Y %H:%M")


def rendre_livre(livres: dict, isbn: str) -> None:
    """Rend un livre (le rend disponible)"""
    if isbn not in livres:
        raise KeyError("Livre introuvable avec cet ISBN.")

    if livres[isbn]["disponible"]:
        raise ValueError("Ce livre est déjà disponible.")

    livres[isbn]["disponible"] = True
    livres[isbn]["date_retour"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    # Optionnel: supprimer la date d'emprunt
    if "date_emprunt" in livres[isbn]:
        del livres[isbn]["date_emprunt"]


def supprimer_livre_archiver(livres: dict, isbn: str, archives: list) -> dict:
    """Supprime un livre et l'archive"""
    if isbn not in livres:
        raise KeyError("Livre introuvable avec cet ISBN.")

    # Créer une copie du livre pour l'archive
    livre_archive = livres[isbn].copy()
    livre_archive["date_suppression"] = datetime.now().strftime("%d/%m/%Y %H:%M")

    # Supprimer le livre
    del livres[isbn]

    # Ajouter aux archives
    archives.append(livre_archive)
    return livre_archive


def restaurer_livre(archives: list, livres: dict, isbn: str) -> dict:
    """Restaure un livre depuis les archives"""
    # Chercher le livre dans les archives
    index = None
    livre_archive = None

    for i, livre in enumerate(archives):
        if livre["isbn"] == isbn:
            index = i
            livre_archive = livre
            break

    if index is None:
        raise KeyError("Livre introuvable dans les archives avec cet ISBN.")

    # Vérifier si l'ISBN n'est pas déjà utilisé
    if isbn in livres:
        raise ValueError("Un livre avec cet ISBN existe déjà dans la bibliothèque.")

    # Créer une copie sans la date de suppression
    livre_restaure = livre_archive.copy()
    del livre_restaure["date_suppression"]

    # Ajouter le livre
    livres[isbn] = livre_restaure

    # Supprimer des archives
    archives.pop(index)

    return livre_restaure


def supprimer_definitivement(archives: list, isbn: str) -> dict:
    """Supprime définitivement un livre des archives"""
    index = None
    for i, livre in enumerate(archives):
        if livre["isbn"] == isbn:
            index = i
            break

    if index is None:
        raise KeyError("Livre introuvable dans les archives avec cet ISBN.")

    livre_supprime = archives.pop(index)
    return livre_supprime


def afficher_livres(livres: dict, seulement_disponibles: bool = False) -> None:
    """Affiche tous les livres ou seulement les disponibles"""
    if not livres:
        print("Aucun livre dans la bibliothèque.")
        return

    # Filtrer si nécessaire
    livres_affiches = livres
    if seulement_disponibles:
        livres_affiches = {k: v for k, v in livres.items() if v["disponible"]}
        if not livres_affiches:
            print("Aucun livre disponible.")
            return
        print("\n=== Livres disponibles ===")
    else:
        print("\n=== Tous les livres ===")

    # Trier par titre
    data = sorted(livres_affiches.values(), key=lambda l: l["titre"].lower())

    for livre in data:
        statut = "✓ Disponible" if livre["disponible"] else "✗ Emprunté"
        print(f"ISBN: {livre['isbn']}")
        print(f"Titre: {livre['titre']}")
        print(f"Auteur: {livre['auteur']}")
        print(f"Statut: {statut}")
        if not livre["disponible"] and "date_emprunt" in livre:
            print(f"Emprunté le: {livre['date_emprunt']}")
        print("-" * 40)


def afficher_archives(archives: list) -> None:
    """Affiche tous les livres archivés"""
    if not archives:
        print("Aucun livre archivé.")
        return

    print("\n=== Livres archivés ===")
    for i, livre in enumerate(archives, 1):
        print(f"{i}. ISBN: {livre['isbn']}")
        print(f"   Titre: {livre['titre']}")
        print(f"   Auteur: {livre['auteur']}")
        print(f"   Statut avant suppression: {'Disponible' if livre['disponible'] else 'Emprunté'}")
        print(f"   Supprimé le: {livre['date_suppression']}")
        print("-" * 40)


def afficher_menu():
    """Affiche le menu principal"""
    print("\n=== Gestion de Bibliothèque ===")
    print("1. Ajouter un livre")
    print("2. Emprunter un livre")
    print("3. Rendre un livre")
    print("4. Afficher tous les livres")
    print("5. Afficher uniquement les livres disponibles")
    print("6. Supprimer un livre")
    print("7. Archives")
    print("0. Quitter")


def afficher_sous_menu_archives():
    """Affiche le sous-menu des archives"""
    print("\n--- Gestion des archives ---")
    print("1. Restaurer un livre")
    print("2. Supprimer définitivement un livre")
    print("3. Retour au menu principal")


def main():
    """Fonction principale"""
    livres = {}  # Dictionnaire avec l'ISBN comme clé
    archives_globales = []  # Liste pour les livres archivés

    while True:
        afficher_menu()
        choix = normaliser_texte(input("Choix : "))

        if choix == "1":
            print("\n--- Ajout d'un livre ---")
            isbn = lire_isbn()

            # Vérifier si le livre existe déjà
            if livre_existe(livres, isbn):
                print("Erreur: Un livre avec cet ISBN existe déjà.")
                continue

            titre = lire_titre()
            auteur = lire_auteur()

            try:
                ajouter_livre(livres, isbn, titre, auteur)
                print(f"Livre '{titre}' ajouté avec succès.")
            except ValueError as e:
                print(f"Erreur: {e}")

        elif choix == "2":
            print("\n--- Emprunter un livre ---")
            isbn = lire_isbn()

            try:
                emprunter_livre(livres, isbn)
                print(f"Livre emprunté avec succès.")
            except (KeyError, ValueError) as e:
                print(f"Erreur: {e}")

        elif choix == "3":
            print("\n--- Rendre un livre ---")
            isbn = lire_isbn()

            try:
                rendre_livre(livres, isbn)
                print(f"Livre rendu avec succès.")
            except (KeyError, ValueError) as e:
                print(f"Erreur: {e}")

        elif choix == "4":
            afficher_livres(livres, seulement_disponibles=False)

        elif choix == "5":
            afficher_livres(livres, seulement_disponibles=True)

        elif choix == "6":
            print("\n--- Suppression d'un livre (avec archivage) ---")
            isbn = lire_isbn()

            if isbn not in livres:
                print("Erreur: Livre introuvable avec cet ISBN.")
                continue

            livre = livres[isbn]
            print(f"Livre trouvé: '{livre['titre']}' par {livre['auteur']}")
            print(f"Statut: {'Disponible' if livre['disponible'] else 'Emprunté'}")

            confirm = normaliser_texte(input("Confirmer la suppression avec archivage (o/n) : ")).lower()
            if confirm not in ("o", "oui"):
                print("Suppression annulée.")
                continue

            try:
                livre_archive = supprimer_livre_archiver(livres, isbn, archives_globales)
                print(f"Livre '{livre_archive['titre']}' supprimé et archivé.")
            except KeyError as e:
                print(f"Erreur: {e}")

        elif choix == "7":
            if not archives_globales:
                print("\nAucun livre archivé.")
                continue

            while True:
                print("\n--- Gestion des archives ---")
                print("\nListe des livres archivés:")
                print("--------------------------")
                afficher_archives(archives_globales)
                print("\nOptions:")
                print("1. Restaurer un livre")
                print("2. Supprimer définitivement un livre")
                print("3. Retour au menu principal")

                sous_choix = normaliser_texte(input("\nChoix : "))

                if sous_choix == "1":
                    print("\n--- Restauration d'un livre ---")
                    isbn = lire_isbn()

                    try:
                        livre_restaure = restaurer_livre(archives_globales, livres, isbn)
                        print(f"Livre '{livre_restaure['titre']}' restauré avec succès.")
                    except (KeyError, ValueError) as e:
                        print(f"Erreur: {e}")

                elif sous_choix == "2":
                    print("\n--- Suppression définitive d'un livre des archives ---")
                    isbn = lire_isbn()

                    # Chercher le livre dans les archives
                    livre_trouve = None
                    for livre in archives_globales:
                        if livre["isbn"] == isbn:
                            livre_trouve = livre
                            break

                    if livre_trouve is None:
                        print("Erreur: Livre introuvable dans les archives.")
                        continue

                    print(f"Livre trouvé: '{livre_trouve['titre']}' par {livre_trouve['auteur']}")
                    print(f"Supprimé le: {livre_trouve['date_suppression']}")

                    confirm = normaliser_texte(input("Confirmer la suppression définitive (o/n) : ")).lower()
                    if confirm not in ("o", "oui"):
                        print("Suppression annulée.")
                        continue

                    try:
                        livre_supprime = supprimer_definitivement(archives_globales, isbn)
                        print(f"Livre '{livre_supprime['titre']}' supprimé définitivement des archives.")
                    except KeyError as e:
                        print(f"Erreur: {e}")

                elif sous_choix == "3":
                    print("Retour au menu principal.")
                    break

                else:
                    print("Erreur: choix invalide.")

        elif choix == "0":
            print("Au revoir!")
            break

        else:
            print("Erreur: choix invalide.")


if __name__ == "__main__":
    main()