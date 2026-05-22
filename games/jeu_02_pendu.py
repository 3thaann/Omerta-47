# ================================================================
# JEU 2 : LE PENDU — Niveau DIFFICILE
# ================================================================
#
# CE QUE TU VAS APPRENDRE :
#   1. Les listes (list) : création, accès, méthodes
#   2. Les sets (ensembles) : sans doublons, opérations ensemblistes
#   3. Les tuples : collections immuables
#   4. Les fonctions avec paramètres et valeurs de retour
#   5. Les méthodes de chaînes (.lower, .strip, .join, .isalpha...)
#   6. La compréhension de liste (list comprehension)
#   7. Les fonctions intégrées : len(), all(), sorted(), any()
#   8. Le module 'os' pour effacer l'écran
#   9. La portée des variables (scope local vs global)
#  10. Les docstrings de qualité
#
# COMMENT LANCER CE JEU :
#   Dans un terminal → python jeu_02_pendu.py
# ================================================================

import random   # Pour choisir un mot au hasard
import os       # Pour effacer l'écran entre les tours


# ================================================================
# NOTION 1 : LES LISTES DE TUPLES
# ================================================================
# Une LISTE [] est une collection ordonnée et MODIFIABLE d'éléments.
# Les éléments peuvent être de n'importe quel type, même des tuples.
#
# Un TUPLE () est une collection ordonnée et IMMUABLE (non modifiable).
# Utile pour grouper des valeurs liées : (mot, categorie)
#
# Accès par index (commence à 0) :
#   ma_liste[0]   → premier élément
#   ma_liste[-1]  → dernier élément (index négatif = depuis la fin)
#   ma_liste[1:3] → tranche (slice) : éléments d'index 1 et 2
# ================================================================

# Chaque entrée = tuple (mot_secret, catégorie_indice)
# Les mots sont sans accents pour simplifier la saisie
MOTS = [
    ("python",        "langage de programmation"),
    ("variable",      "concept informatique"),
    ("fonction",      "concept informatique"),
    ("boucle",        "concept informatique"),
    ("condition",     "concept informatique"),
    ("algorithme",    "concept informatique"),
    ("ordinateur",    "technologie"),
    ("compilateur",   "outil de développement"),
    ("heritage",      "programmation orientée objet"),
    ("instance",      "programmation orientée objet"),
    ("methode",       "programmation orientée objet"),
    ("parametres",    "concept de fonction"),
    ("recursivite",   "concept avancé"),
    ("exception",     "gestion d'erreurs"),
    ("bibliotheque",  "outil de développement"),
    ("interface",     "concept de design"),
    ("abstraction",   "concept informatique"),
    ("encapsulation", "programmation orientée objet"),
    ("polymorphisme", "programmation orientée objet"),
    ("decorateur",    "concept Python avancé"),
]


# ================================================================
# NOTION 2 : LES CHAÎNES MULTI-LIGNES (triple guillemets)
# ================================================================
# En Python, une chaîne délimitée par """ ou ''' peut s'étendre
# sur plusieurs lignes. C'est utile pour les textes longs ou les
# dessins ASCII art comme ici.
# ================================================================

# Liste de dessins ASCII pour les 7 états du pendu (0 erreur → 6 erreurs)
# C'est une LISTE de chaînes multi-lignes (list de str)
DESSINS_PENDU = [
    # Index 0 : aucune erreur
    """
       -----
       |   |
       |
       |
       |
    -------""",
    # Index 1 : la tête
    """
       -----
       |   |
       |   O
       |
       |
    -------""",
    # Index 2 : tête + corps
    """
       -----
       |   |
       |   O
       |   |
       |
    -------""",
    # Index 3 : + bras gauche
    """
       -----
       |   |
       |   O
       |  /|
       |
    -------""",
    # Index 4 : + bras droit (le \\ = un seul \ car \ est un caractère d'échappement)
    """
       -----
       |   |
       |   O
       |  /|\\
       |
    -------""",
    # Index 5 : + jambe gauche
    """
       -----
       |   |
       |   O
       |  /|\\
       |  /
    -------""",
    # Index 6 : mort (les deux jambes)
    """
       -----
       |   |
       |   O
       |  /|\\
       |  / \\
    -------""",
]

# len() retourne le nombre d'éléments d'une liste (ou la longueur d'une chaîne)
# On a 7 dessins (index 0 à 6), donc 6 erreurs max
MAX_ERREURS = len(DESSINS_PENDU) - 1   # = 6


# ================================================================
# NOTION 3 : FONCTIONS AVEC RETOUR DE VALEUR
# ================================================================
# Une fonction peut RETOURNER une valeur avec 'return'.
# L'appelant peut stocker cette valeur dans une variable.
#
#   def carre(n):
#       return n * n           ← retourne la valeur
#
#   resultat = carre(5)        ← resultat = 25
#
# Sans 'return', la fonction retourne None (valeur "vide" de Python).
# ================================================================

def choisir_mot():
    """
    Choisit aléatoirement un mot et sa catégorie dans la liste MOTS.

    Retourne :
        tuple (str, str) : (mot_secret, categorie)
    """
    # random.choice(sequence) → retourne UN élément aléatoire
    return random.choice(MOTS)
    # Ici on retourne le TUPLE entier : (mot, categorie)


def afficher_mot(mot, lettres_trouvees):
    """
    Construit la représentation du mot avec les lettres trouvées
    et des '_' pour les lettres encore inconnues.

    Paramètres :
        mot (str)              : le mot secret complet
        lettres_trouvees (set) : lettres correctement devinées

    Retourne :
        str : ex. "p _ t h _ n" pour "python" si p, t, h sont trouvés
    """

    # ================================================================
    # NOTION 4 : LA COMPRÉHENSION DE LISTE (list comprehension)
    # ================================================================
    # C'est une syntaxe CONDENSÉE pour créer une liste à partir
    # d'un itérable (liste, chaîne, range...).
    #
    # FORME SIMPLE :
    #   [expression for element in iterable]
    #   → [el*2 for el in [1,2,3]]  donne [2, 4, 6]
    #
    # FORME AVEC CONDITION :
    #   [valeur_si_vrai if condition else valeur_si_faux for el in iterable]
    #
    # VERSION ÉQUIVALENTE EN BOUCLE CLASSIQUE :
    #   affichage = []
    #   for lettre in mot:
    #       if lettre in lettres_trouvees:
    #           affichage.append(lettre)   # .append() ajoute en fin de liste
    #       else:
    #           affichage.append("_")
    # ================================================================
    affichage = [lettre if lettre in lettres_trouvees else "_" for lettre in mot]

    # str.join(iterable) : joint tous les éléments d'un itérable en une seule
    # chaîne, en insérant le str entre chaque élément.
    # " ".join(["p", "_", "t"]) → "p _ t"
    return " ".join(affichage)


def afficher_etat(mot, lettres_trouvees, lettres_ratees, erreurs, categorie):
    """
    Efface le terminal et réaffiche l'état complet de la partie :
    dessin du pendu, catégorie, mot masqué, lettres ratées, score d'erreurs.
    """

    # os.system() exécute une commande shell.
    # "clear" sur Linux/Mac et "cls" sur Windows effacent le terminal.
    # os.name == "nt" → on est sur Windows (NT = famille Windows)
    os.system("clear" if os.name != "nt" else "cls")

    print("=" * 45)
    print("              LE PENDU — Python")
    print("=" * 45)

    # Accès à la liste par index : DESSINS_PENDU[erreurs]
    # Si erreurs=0 → DESSINS_PENDU[0] (pendu vide)
    # Si erreurs=6 → DESSINS_PENDU[6] (pendu complet = mort)
    print(DESSINS_PENDU[erreurs])

    print(f"\n  Catégorie : {categorie}")
    print(f"\n  Mot ({len(mot)} lettres) :  {afficher_mot(mot, lettres_trouvees)}")
    #   len(mot) sur une STR retourne le nombre de CARACTÈRES

    # ================================================================
    # NOTION 5 : LES SETS (ensembles)
    # ================================================================
    # Un SET {} est une collection NON ORDONNÉE et SANS DOUBLONS.
    # Créé avec : mon_set = {val1, val2} ou set() pour un set vide
    #   (Attention : {} seul crée un dict vide, pas un set !)
    #
    # Opérations ensemblistes :
    #   a | b   → union (tous les éléments de a ET b)
    #   a & b   → intersection (éléments en commun)
    #   a - b   → différence (dans a mais pas dans b)
    #   a ^ b   → différence symétrique
    #
    # Avantage vs liste : vérifier l'appartenance avec 'in' est
    # INSTANTANÉ (O(1)) quelle que soit la taille, vs O(n) pour une liste.
    # ================================================================

    # sorted() trie un itérable et retourne une LISTE triée
    if lettres_ratees:   # Un set vide est "falsy" (évalué comme False)
        print(f"\n  Lettres ratées  : {' '.join(sorted(lettres_ratees))}")
    if lettres_trouvees:
        print(f"  Lettres bonnes  : {' '.join(sorted(lettres_trouvees))}")

    print(f"\n  Erreurs : {erreurs} / {MAX_ERREURS}")
    print()


def mot_complet(mot, lettres_trouvees):
    """
    Vérifie si toutes les lettres du mot ont été trouvées.

    Retourne :
        bool : True si toutes les lettres sont dans lettres_trouvees
    """

    # ================================================================
    # NOTION 6 : all() ET LES EXPRESSIONS GÉNÉRATRICES
    # ================================================================
    # all(iterable) → True si TOUS les éléments sont truthy
    # any(iterable) → True si AU MOINS UN élément est truthy
    #
    # Une "expression génératrice" ressemble à une list comprehension
    # mais sans les [] : elle génère les valeurs une par une (lazy).
    # Plus efficace en mémoire pour de grands ensembles.
    #
    # Ici : pour chaque lettre du mot, est-elle dans lettres_trouvees ?
    # Si toutes répondent True → all() retourne True = le mot est trouvé.
    # ================================================================
    return all(lettre in lettres_trouvees for lettre in mot)


def demander_lettre(lettres_jouees):
    """
    Demande une lettre valide à l'utilisateur en bouclant jusqu'à en obtenir une.

    Paramètre :
        lettres_jouees (set) : lettres déjà jouées (bonnes + mauvaises)

    Retourne :
        str : une lettre unique, en minuscule, pas encore jouée
    """

    # ================================================================
    # NOTION 7 : BOUCLE WHILE COMME VALIDATEUR D'ENTRÉE
    # ================================================================
    # Schéma classique : on boucle jusqu'à avoir une entrée valide.
    # ================================================================
    while True:
        saisie = input("  Entre une lettre → ")

        # ================================================================
        # NOTION 8 : LES MÉTHODES DE CHAÎNES
        # ================================================================
        # Les chaînes (str) ont des MÉTHODES intégrées (fonctions attachées).
        # Syntaxe : ma_chaine.methode()
        # Elles retournent TOUJOURS une NOUVELLE chaîne (les str sont immuables).
        #
        # Méthodes utiles :
        #   .lower()    → met en minuscules : "ABC" → "abc"
        #   .upper()    → met en majuscules : "abc" → "ABC"
        #   .strip()    → supprime les espaces aux extrémités
        #   .split(sep) → découpe en liste : "a,b".split(",") → ["a","b"]
        #   .replace(a,b) → remplace a par b dans la chaîne
        #   .isalpha()  → True si tous les caractères sont des lettres
        #   .isdigit()  → True si tous les caractères sont des chiffres
        #   .startswith(s) → True si commence par s
        # ================================================================
        saisie = saisie.lower().strip()
        # .lower() puis .strip() : on chaîne les méthodes (chaining)
        # Chaque méthode retourne une str, sur laquelle on appelle la suivante.

        if len(saisie) != 1:
            print("  ⚠ Entre UNE seule lettre !\n")
            continue

        if not saisie.isalpha():
            print("  ⚠ Entre une LETTRE (pas un chiffre ou symbole) !\n")
            continue

        # Opérateur 'in' sur un set : vérifie l'appartenance
        if saisie in lettres_jouees:
            print(f"  ⚠ Tu as déjà joué '{saisie}' !\n")
            continue

        # Si on arrive ici, la saisie est valide → on sort de la boucle
        return saisie


def jouer():
    """Lance et gère une partie complète du Pendu."""

    # Dépackage (unpacking) du tuple retourné par choisir_mot()
    # Si la fonction retourne ("python", "langage"), alors :
    #   mot = "python"   et   categorie = "langage"
    mot, categorie = choisir_mot()

    # Initialisation des sets (VIDES au départ)
    lettres_trouvees = set()   # Lettres correctement devinées
    lettres_ratees = set()     # Lettres incorrectes
    erreurs = 0                # Compteur d'erreurs

    # Boucle principale : continue tant qu'on n'a pas perdu et pas gagné
    while erreurs < MAX_ERREURS and not mot_complet(mot, lettres_trouvees):

        # Rafraîchit l'affichage complet
        afficher_etat(mot, lettres_trouvees, lettres_ratees, erreurs, categorie)

        # Ensemble de toutes les lettres déjà jouées (union des deux sets)
        lettres_jouees = lettres_trouvees | lettres_ratees

        # Demande une lettre valide
        lettre = demander_lettre(lettres_jouees)

        # 'in' sur une STR teste si la sous-chaîne est présente
        # "p" in "python" → True
        if lettre in mot:
            lettres_trouvees.add(lettre)   # .add() ajoute au set (ignore si déjà présent)
            print(f"\n  ✓ Bonne lettre !\n")
        else:
            lettres_ratees.add(lettre)
            erreurs += 1
            print(f"\n  ✗ Raté ! '{lettre}' n'est pas dans le mot.\n")

    # ---- Affichage du résultat final ----
    afficher_etat(mot, lettres_trouvees, lettres_ratees, erreurs, categorie)

    if mot_complet(mot, lettres_trouvees):
        # .upper() met le mot en majuscules pour l'effet visuel
        print(f"  🎉 BRAVO ! Tu as trouvé : {mot.upper()}\n")
    else:
        print(f"  💀 PERDU ! Le mot était : {mot.upper()}\n")

    print("=" * 45)


def afficher_regles():
    """Affiche les règles du jeu."""
    print("\n  RÈGLES :")
    print("  - Je pense à un mot lié à l'informatique / Python.")
    print("  - Tu proposes des lettres une par une.")
    print(f"  - Si tu fais {MAX_ERREURS} erreurs, tu es pendu !")
    print("  - Trouve le mot avant d'être pendu.\n")


def main():
    """Point d'entrée : accueil, règles et boucle de rejeu."""

    os.system("clear" if os.name != "nt" else "cls")
    print("=" * 45)
    print("          BIENVENUE : LE PENDU")
    print("          Thème : Informatique & Python")
    print("=" * 45)

    afficher_regles()
    input("  Appuie sur Entrée pour commencer...")

    # ================================================================
    # NOTION 9 : VARIABLE BOOLÉENNE COMME DRAPEAU (FLAG)
    # ================================================================
    # Utiliser une variable bool pour contrôler une boucle est un
    # pattern courant. Plus lisible que 'while True' + break dans
    # certains cas.
    # ================================================================
    continuer = True

    while continuer:
        jouer()

        reponse = input("\n  Rejouer ? (o/n) → ").lower().strip()

        # On affecte directement le résultat d'une comparaison (True/False)
        continuer = (reponse == "o")

        # Si reponse == "o" → continuer = True → la boucle continue
        # Si reponse != "o" → continuer = False → la boucle s'arrête

    print("\n  Merci d'avoir joué au Pendu ! À bientôt !\n")


if __name__ == "__main__":
    main()
