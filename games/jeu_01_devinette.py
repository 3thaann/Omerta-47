# ================================================================
# JEU 1 : DEVINE LE NOMBRE — Niveau SIMPLE
# ================================================================
#
# CE QUE TU VAS APPRENDRE :
#   1. Les variables et les types de données (int, str, bool)
#   2. Les entrées / sorties (input, print)
#   3. Les conditions (if / elif / else)
#   4. Les boucles (while)
#   5. Les fonctions (def)
#   6. Les modules (import random)
#   7. La gestion d'erreurs basique (try / except)
#   8. Les f-strings (chaînes formatées)
#
# COMMENT LANCER CE JEU :
#   Dans un terminal → python jeu_01_devinette.py
# ================================================================


# ----------------------------------------------------------------
# NOTION 1 : LES IMPORTS
# ----------------------------------------------------------------
# 'import' charge un MODULE (bibliothèque) externe dans le programme.
# Python est livré avec beaucoup de modules intégrés (la "standard library").
# 'random' gère la génération de nombres aléatoires.
#
# Après import, on utilise le module avec la syntaxe : module.fonction()
# ----------------------------------------------------------------
import random


# ----------------------------------------------------------------
# NOTION 2 : LES CONSTANTES
# ----------------------------------------------------------------
# Une CONSTANTE est une variable dont la valeur ne changera jamais.
# En Python, on les écrit en MAJUSCULES (convention, pas une obligation).
# Ce sont quand même des variables normales, Python n'empêche pas
# de les modifier — c'est juste un signal visuel pour le programmeur.
# ----------------------------------------------------------------
NOMBRE_MIN = 1      # Borne basse du jeu (type int = entier)
NOMBRE_MAX = 100    # Borne haute du jeu (type int = entier)
MAX_TENTATIVES = 7  # Nombre max d'essais autorisés


# ----------------------------------------------------------------
# NOTION 3 : LES FONCTIONS
# ----------------------------------------------------------------
# Une FONCTION est un bloc de code qu'on peut "appeler" (exécuter)
# autant de fois qu'on veut, depuis n'importe où dans le programme.
#
# Syntaxe :
#   def nom_fonction(parametre1, parametre2):   ← le ':' est obligatoire
#       instruction 1                            ← l'INDENTATION (4 espaces)
#       instruction 2                              délimite le bloc
#
# Avantages :
#   - Évite de répéter du code (DRY = Don't Repeat Yourself)
#   - Organise le programme en blocs logiques
#   - Facilite le débogage
# ----------------------------------------------------------------
def jouer():
    """Lance une partie complète du jeu Devine le Nombre."""
    # Les triple-guillemets sous le 'def' = DOCSTRING
    # C'est la documentation de la fonction. Bonne pratique !

    # ---- Affichage de l'introduction ----
    # print() affiche du texte dans le terminal.
    # L'opérateur * sur une chaîne la répète : "=" * 40 → "====...===="
    print("=" * 40)
    print("  BIENVENUE : DEVINE LE NOMBRE")
    print("=" * 40)

    # ----------------------------------------------------------------
    # NOTION 4 : LES VARIABLES ET LES TYPES
    # ----------------------------------------------------------------
    # Une VARIABLE est une "boîte" avec un nom, qui stocke une valeur.
    # Python est "à typage dynamique" : le TYPE est déduit automatiquement.
    #
    #   Principaux types Python :
    #     int   → entier         ex: 42, -7, 0
    #     float → décimal        ex: 3.14, -0.5
    #     str   → chaîne         ex: "bonjour", 'Python'
    #     bool  → booléen        ex: True, False  (TOUJOURS avec majuscule)
    #
    # On ASSIGNE une valeur avec le signe '='
    # (Attention : '==' teste l'égalité, '=' assigne !)
    # ----------------------------------------------------------------

    # random.randint(a, b) → retourne un entier aléatoire entre a et b INCLUS
    nombre_secret = random.randint(NOMBRE_MIN, NOMBRE_MAX)   # type: int

    tentatives = 0      # Compteur de tentatives. On part de 0.   type: int
    gagne = False       # Le joueur n'a pas encore gagné.          type: bool

    # ----------------------------------------------------------------
    # NOTION 5 : LES F-STRINGS (chaînes formatées)
    # ----------------------------------------------------------------
    # Un f-string commence par f"..." ou f'...'
    # À l'intérieur, on peut mettre des EXPRESSIONS Python entre { }
    # Python les évalue et les convertit en texte automatiquement.
    #
    # Exemples :
    #   nom = "Alice"
    #   f"Bonjour {nom} !"         → "Bonjour Alice !"
    #   f"1 + 1 = {1 + 1}"         → "1 + 1 = 2"
    #   f"Max : {NOMBRE_MAX}"      → "Max : 100"
    # ----------------------------------------------------------------
    print(f"\nJ'ai choisi un nombre entre {NOMBRE_MIN} et {NOMBRE_MAX}.")
    print(f"Tu as {MAX_TENTATIVES} tentatives. Bonne chance !\n")

    # ----------------------------------------------------------------
    # NOTION 6 : LA BOUCLE WHILE
    # ----------------------------------------------------------------
    # 'while condition:' répète le bloc TANT QUE la condition est True.
    #
    # Ici la condition combine DEUX tests avec 'and' (ET logique) :
    #   - not gagne         → vrai tant que le joueur n'a pas gagné
    #                         ('not' inverse un booléen)
    #   - tentatives < MAX  → vrai tant qu'il reste des tentatives
    #
    # La boucle s'arrête dès que l'une des deux conditions devient False.
    # ----------------------------------------------------------------
    while not gagne and tentatives < MAX_TENTATIVES:

        tentatives += 1
        # '+=' est un opérateur de mise à jour :
        # tentatives += 1  ≡  tentatives = tentatives + 1

        # ----------------------------------------------------------------
        # NOTION 7 : L'ENTRÉE UTILISATEUR
        # ----------------------------------------------------------------
        # input("message") affiche "message", attend que l'utilisateur
        # tape quelque chose et appuie sur Entrée, puis retourne
        # ce qu'il a tapé sous forme de CHAÎNE (str) — toujours !
        # ----------------------------------------------------------------
        saisie = input(f"Tentative {tentatives}/{MAX_TENTATIVES} → ")

        # ----------------------------------------------------------------
        # NOTION 8 : TRY / EXCEPT (gestion d'erreurs)
        # ----------------------------------------------------------------
        # Si l'utilisateur tape "abc", int("abc") déclencherait une
        # ValueError et planterait le programme. 'try/except' l'attrape.
        #
        # Syntaxe :
        #   try:
        #       code qui peut échouer
        #   except TypeErreur:
        #       ce qu'on fait si l'erreur arrive
        # ----------------------------------------------------------------
        try:
            # int() convertit une chaîne en entier.
            # int("42") → 42      int("abc") → ERREUR (ValueError)
            devine = int(saisie)
        except ValueError:
            # ValueError = erreur de valeur incorrecte
            print("  ⚠ Saisis un nombre entier !\n")
            tentatives -= 1   # On annule la tentative (ne compte pas)
            continue          # 'continue' saute le reste du bloc while
                              # et retourne DIRECTEMENT au début de la boucle

        # ----------------------------------------------------------------
        # NOTION 9 : LES CONDITIONS (if / elif / else)
        # ----------------------------------------------------------------
        # Python évalue de HAUT EN BAS et s'arrête au premier True.
        #
        #   if condition1:     ← testé en premier
        #       ...
        #   elif condition2:   ← testé seulement si condition1 est False
        #       ...
        #   else:              ← exécuté si AUCUN des tests précédents n'est True
        #       ...
        #
        # Opérateurs de comparaison :
        #   ==  égal à          !=  différent de
        #   <   inférieur       >   supérieur
        #   <=  inf ou égal     >=  sup ou égal
        # ----------------------------------------------------------------
        if devine == nombre_secret:
            # On change le booléen : la boucle while va s'arrêter
            gagne = True
            print(f"\n🎉 BRAVO ! C'était bien {nombre_secret} !")
            print(f"   Trouvé en {tentatives} tentative(s) !")

        elif devine < nombre_secret:
            restantes = MAX_TENTATIVES - tentatives
            print(f"  📈 Trop petit ! ({restantes} tentative(s) restante(s))\n")

        else:   # devine > nombre_secret (la seule possibilité restante)
            restantes = MAX_TENTATIVES - tentatives
            print(f"  📉 Trop grand ! ({restantes} tentative(s) restante(s))\n")

    # ---- Code exécuté APRÈS la boucle ----
    # On arrive ici quand while devient False :
    # soit gagne=True, soit tentatives=MAX_TENTATIVES
    if not gagne:
        print(f"\n💀 Perdu ! Le nombre était {nombre_secret}.")

    print("\n" + "=" * 40)


def main():
    """Point d'entrée du programme : lance le jeu et gère le rejeu."""

    jouer()  # Appel de la fonction jouer() définie plus haut

    # Boucle de rejeu infinie
    # 'while True' tourne pour toujours... sauf si on utilise 'break'
    while True:
        rejouer = input("\nRejouer ? (o/n) → ")

        # .lower() retourne la chaîne en minuscules : "O" → "o"
        # Permet d'accepter aussi bien "O" que "o"
        rejouer = rejouer.lower()

        if rejouer == "o":
            jouer()                         # On relance une partie
        elif rejouer == "n":
            print("\nMerci d'avoir joué. À bientôt !\n")
            break                           # 'break' sort immédiatement de la boucle
        else:
            print("Tape 'o' pour oui ou 'n' pour non.")


# ----------------------------------------------------------------
# NOTION 10 : LE BLOC if __name__ == "__main__"
# ----------------------------------------------------------------
# En Python, chaque fichier a une variable spéciale : __name__
#   - Si on LANCE le fichier directement → __name__ vaut "__main__"
#   - Si on l'IMPORTE dans un autre fichier → __name__ vaut le nom du fichier
#
# Ce bloc garantit que main() ne s'exécute QUE si on lance ce fichier
# directement (et pas si on l'importe comme module dans un autre script).
# C'est la CONVENTION standard en Python pour le point d'entrée.
# ----------------------------------------------------------------
if __name__ == "__main__":
    main()
