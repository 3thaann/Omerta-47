# ================================================================
# JEU 3 : DONJON RPG — Niveau EXPERT
# ================================================================
#
# CE QUE TU VAS APPRENDRE :
#   1.  La POO (Programmation Orientée Objet) — classes et objets
#   2.  L'héritage et le polymorphisme
#   3.  Les propriétés (@property) et l'encapsulation
#   4.  Les méthodes spéciales (__str__, __repr__, __init__)
#   5.  Les dictionnaires (dict) et leurs méthodes
#   6.  Les exceptions personnalisées
#   7.  La sauvegarde/chargement avec JSON
#   8.  Les décorateurs (@staticmethod, @classmethod)
#   9.  Les dataclasses et annotations de type
#  10.  Les modules : json, os, time, sys, dataclasses
#  11.  Les énumérations (Enum)
#  12.  La récursivité (appels imbriqués)
#
# COMMENT LANCER CE JEU :
#   Dans un terminal → python jeu_03_donjon_rpg.py
# ================================================================

import random
import json     # Pour sauvegarder/charger les parties (JSON = format texte structuré)
import os
import time     # Pour les effets de pause dramatique
import sys      # Pour sys.exit() = quitter proprement le programme
from enum import Enum   # Pour créer des types avec des valeurs nommées (énumérations)


# ================================================================
# NOTION 1 : LES ÉNUMÉRATIONS (Enum)
# ================================================================
# Une Enum est un type qui regroupe des constantes nommées.
# Avantage : code plus lisible, pas de "magic strings" ou nombres.
#
# Syntaxe :
#   class MonEnum(Enum):
#       NOM = valeur
#
# Utilisation :
#   MonEnum.NOM        → l'objet enum
#   MonEnum.NOM.value  → la valeur brute (ici une str)
# ================================================================

class Rarete(Enum):
    """Rareté des objets du jeu."""
    COMMUN    = "Commun"
    RARE      = "Rare"
    EPIQUE    = "Épique"
    LEGENDAIRE = "Légendaire"


class TypeEnnemi(Enum):
    """Catégories d'ennemis."""
    FAIBLE  = "faible"
    NORMAL  = "normal"
    ELITE   = "élite"
    BOSS    = "boss"


# ================================================================
# NOTION 2 : LES EXCEPTIONS PERSONNALISÉES
# ================================================================
# En Python, on peut créer ses propres types d'erreurs en héritant
# de la classe Exception (ou d'une de ses sous-classes).
#
# Pourquoi ? Pour distinguer les erreurs métier du programme
# des erreurs techniques Python, et les gérer différemment.
#
# Syntaxe : class MonErreur(Exception): pass
# 'pass' = le corps de la classe est vide (héritage pur)
# ================================================================

class PartieSauvegardeError(Exception):
    """Erreur lors de la lecture/écriture d'une sauvegarde."""
    pass


class ActionImpossibleError(Exception):
    """Action impossible dans le contexte actuel du jeu."""
    pass


# ================================================================
# NOTION 3 : LES DATACLASSES
# ================================================================
# Une dataclass est une classe conçue pour stocker des données.
# Le décorateur @dataclass génère automatiquement __init__,
# __repr__, __eq__ etc. à partir des annotations de type.
#
# Annotations de type (type hints) :
#   nom: type = valeur_par_defaut
#   Ce ne sont pas des contraintes (Python reste dynamique),
#   mais elles documentent le code et permettent l'outillage IDE.
# ================================================================

# On importe depuis dataclasses pour utiliser le décorateur
from dataclasses import dataclass, field


@dataclass
class Objet:
    """
    Représente un objet du jeu (arme, armure, potion...).

    Le décorateur @dataclass génère automatiquement :
      - __init__(self, nom, type_objet, ...) pour créer des instances
      - __repr__(self) pour afficher l'objet en mode debug
    """
    nom: str                     # Annotation de type : nom est une str
    type_objet: str              # "arme", "armure", "potion", "special"
    valeur: int                  # Bonus d'attaque, défense ou PV soignés
    rarete: Rarete = Rarete.COMMUN   # Valeur par défaut si non spécifiée
    description: str = ""

    def __str__(self):
        """
        MÉTHODE SPÉCIALE __str__ :
        Python l'appelle automatiquement quand on fait str(objet)
        ou print(objet). Retourne la représentation "humaine" de l'objet.
        """
        etoiles = {
            Rarete.COMMUN:    "⚪",
            Rarete.RARE:      "🔵",
            Rarete.EPIQUE:    "🟣",
            Rarete.LEGENDAIRE: "🟡",
        }
        # dict.get(cle, defaut) → retourne la valeur ou defaut si clé absente
        etoile = etoiles.get(self.rarete, "⚪")
        return f"{etoile} {self.nom} [{self.rarete.value}] (+{self.valeur})"


# ================================================================
# NOTION 4 : LA CLASSE DE BASE — POO Fondamentale
# ================================================================
# Une CLASSE est un PLAN (blueprint) qui décrit la structure et
# le comportement d'objets.
#
# Un OBJET est une INSTANCE de la classe : une "réalisation concrète"
# créée à partir du plan.
#
# Syntaxe :
#   class NomClasse:                    ← définit la classe
#       def __init__(self, params):     ← constructeur (initialisation)
#           self.attribut = valeur      ← attribut de l'instance
#
#   objet = NomClasse(params)           ← crée une instance (appelle __init__)
#   objet.attribut                      ← accède à un attribut
#
# 'self' désigne L'INSTANCE elle-même.
# C'est toujours le premier paramètre des méthodes d'instance.
# ================================================================

class Entite:
    """
    Classe de base représentant toute entité combattante (joueur ou ennemi).

    Contient les attributs communs : nom, PV, attaque, défense, niveau.
    """

    def __init__(self, nom: str, pv_max: int, attaque: int, defense: int, niveau: int = 1):
        """
        Constructeur : appelé automatiquement lors de la création d'une instance.

        Les paramètres avec '= valeur' sont OPTIONNELS (valeur par défaut).
        """
        self.nom = nom
        self.pv_max = pv_max
        self._pv = pv_max    # _ préfixe = convention "attribut privé" (ne pas accéder directement)
        self.attaque = attaque
        self.defense = defense
        self.niveau = niveau

    # ================================================================
    # NOTION 5 : LES PROPRIÉTÉS (@property)
    # ================================================================
    # @property transforme une MÉTHODE en ATTRIBUT virtuel.
    # Avantage : on peut ajouter de la logique lors de lecture/écriture
    # sans changer l'interface publique.
    #
    # @property    → getter (lecture)
    # @nom.setter  → setter (écriture avec validation)
    # ================================================================

    @property
    def pv(self):
        """Getter : retourne les PV actuels (lecture seule depuis l'extérieur)."""
        return self._pv

    @pv.setter
    def pv(self, valeur: int):
        """Setter : assigne les PV en garantissant qu'ils restent entre 0 et pv_max."""
        # max() retourne le plus grand parmi ses arguments
        # min() retourne le plus petit
        # Combinés : clamp (borner) entre 0 et pv_max
        self._pv = max(0, min(valeur, self.pv_max))

    @property
    def est_vivant(self):
        """Retourne True si l'entité a encore des PV."""
        return self._pv > 0

    @property
    def barre_pv(self):
        """Affiche une barre de PV graphique avec des blocs."""
        longueur = 20
        # // = division entière (sans reste) : 7 // 2 = 3
        remplis = (self._pv * longueur) // self.pv_max
        vides = longueur - remplis
        return f"[{'█' * remplis}{'░' * vides}] {self._pv}/{self.pv_max}"

    def calculer_degats(self, cible) -> int:
        """
        Calcule les dégâts infligés à une cible.

        L'annotation '-> int' indique le type de la valeur retournée.
        """
        # Formule : (attaque * aléatoire entre 0.8 et 1.2) - défense/3
        # random.uniform(a, b) retourne un float aléatoire entre a et b
        facteur = random.uniform(0.8, 1.2)
        degats_bruts = int(self.attaque * facteur)
        reduction = cible.defense // 3   # // = division entière
        degats_finaux = max(1, degats_bruts - reduction)   # minimum 1 dégât
        return degats_finaux

    def __str__(self):
        return f"{self.nom} (Niv.{self.niveau})"

    def __repr__(self):
        """
        __repr__ : représentation "technique" pour le débogage.
        Appelée dans le REPL Python ou avec repr(objet).
        La convention est de retourner un str qui permettrait
        de recréer l'objet.
        """
        return f"Entite(nom={self.nom!r}, pv={self._pv}/{self.pv_max})"


# ================================================================
# NOTION 6 : L'HÉRITAGE
# ================================================================
# Une classe ENFANT peut hériter d'une classe PARENTE.
# Elle hérite de tous ses attributs et méthodes,
# et peut en ajouter ou en REDÉFINIR (override).
#
# Syntaxe : class Enfant(Parent):
#
# super() → référence la classe parente.
# super().__init__(...) appelle le constructeur du parent.
#
# POLYMORPHISME : des objets de types différents peuvent répondre
# à la même méthode (ex: __str__) chacun à leur façon.
# ================================================================

class Joueur(Entite):
    """
    Hérite de Entite.
    Ajoute : expérience, niveau, inventaire, équipement, sauvegarde.
    """

    def __init__(self, nom: str):
        # Appel du constructeur PARENT avec super()
        super().__init__(
            nom=nom,
            pv_max=100,
            attaque=15,
            defense=5,
            niveau=1
        )
        self.experience = 0
        self.xp_prochain_niveau = 100

        # ================================================================
        # NOTION 7 : LES DICTIONNAIRES (dict)
        # ================================================================
        # Un dictionnaire stocke des paires CLE → VALEUR.
        # Syntaxe : {cle1: valeur1, cle2: valeur2}
        # Les clés sont uniques (si on réassigne, la valeur est écrasée).
        #
        # Méthodes utiles :
        #   .get(cle, defaut) → valeur ou defaut si clé absente
        #   .keys()           → vue des clés
        #   .values()         → vue des valeurs
        #   .items()          → vue des paires (cle, valeur)
        #   .update(autre_dict) → fusionne deux dicts
        #   cle in dict       → True si la clé existe
        # ================================================================
        self.inventaire: dict[str, Objet] = {}   # {nom_objet: Objet}
        self.equipement: dict[str, Objet | None] = {
            "arme":   None,    # Pas d'arme équipée au départ
            "armure": None,    # Pas d'armure équipée au départ
        }
        self.or_possede = 0
        self.salles_explorees = 0
        self.ennemis_tues = 0

    @property
    def attaque_totale(self) -> int:
        """Attaque = attaque de base + bonus de l'arme équipée."""
        bonus = 0
        # dict.get(cle, defaut) → retourne la valeur ou defaut si absent
        arme = self.equipement.get("arme")
        if arme is not None:   # None = absence de valeur en Python
            bonus = arme.valeur
        return self.attaque + bonus

    @property
    def defense_totale(self) -> int:
        """Défense = défense de base + bonus de l'armure équipée."""
        bonus = 0
        armure = self.equipement.get("armure")
        if armure is not None:
            bonus = armure.valeur
        return self.defense + bonus

    def calculer_degats(self, cible) -> int:
        """Override : utilise attaque_totale au lieu de attaque."""
        facteur = random.uniform(0.8, 1.2)
        degats_bruts = int(self.attaque_totale * facteur)
        reduction = cible.defense // 3
        return max(1, degats_bruts - reduction)

    def gagner_xp(self, quantite: int):
        """Ajoute de l'XP et gère la montée de niveau si nécessaire."""
        self.experience += quantite
        print(f"  ✨ +{quantite} XP")

        # Boucle pour gérer plusieurs montées de niveau d'un coup
        while self.experience >= self.xp_prochain_niveau:
            self._monter_niveau()

    def _monter_niveau(self):
        """
        Méthode 'privée' (convention : _ préfixe) pour monter de niveau.
        Augmente les stats et réinitialise le compteur d'XP.
        """
        self.experience -= self.xp_prochain_niveau
        self.niveau += 1
        self.xp_prochain_niveau = int(self.xp_prochain_niveau * 1.5)

        # Augmentation des stats
        self.pv_max += 20
        self.attaque += 3
        self.defense += 2
        self.pv = self.pv_max   # Le setter @pv.setter borne la valeur

        print(f"\n  ⬆  NIVEAU {self.niveau} ! Stats améliorées !")
        time.sleep(1.5)   # Pause d'1.5 secondes pour l'effet dramatique

    def ramasser(self, objet: Objet):
        """Ajoute un objet à l'inventaire."""
        self.inventaire[objet.nom] = objet
        print(f"  📦 {objet} ajouté à l'inventaire.")

    def equiper(self, nom_objet: str) -> bool:
        """
        Équipe un objet de l'inventaire.
        Retourne True si succès, False sinon.
        """
        if nom_objet not in self.inventaire:
            return False

        objet = self.inventaire[nom_objet]

        if objet.type_objet in ("arme", "armure"):
            self.equipement[objet.type_objet] = objet
            print(f"  ⚔ {objet.nom} équipé !")
            return True
        elif objet.type_objet == "potion":
            soin = objet.valeur
            self.pv += soin
            # On supprime la potion de l'inventaire avec del
            del self.inventaire[nom_objet]
            print(f"  💊 Potion utilisée : +{soin} PV")
            return True
        return False

    def afficher_statut(self):
        """Affiche les statistiques complètes du joueur."""
        print("\n" + "─" * 45)
        print(f"  👤 {self.nom}  —  Niveau {self.niveau}")
        print(f"  PV     : {self.barre_pv}")
        print(f"  ATQ    : {self.attaque_totale}  (base {self.attaque})")
        print(f"  DEF    : {self.defense_totale}  (base {self.defense})")
        print(f"  XP     : {self.experience} / {self.xp_prochain_niveau}")
        print(f"  Or     : {self.or_possede} 🪙")

        arme = self.equipement.get("arme")
        armure = self.equipement.get("armure")
        print(f"  Arme   : {arme.nom if arme else 'Aucune'}")
        print(f"  Armure : {armure.nom if armure else 'Aucune'}")

        if self.inventaire:
            print(f"\n  INVENTAIRE ({len(self.inventaire)} objet(s)) :")
            # .items() retourne des paires (clé, valeur)
            for nom, obj in self.inventaire.items():
                print(f"    - {obj}")
        print("─" * 45)

    # ================================================================
    # NOTION 8 : SÉRIALISATION JSON (sauvegarde)
    # ================================================================
    # JSON (JavaScript Object Notation) est un format texte pour
    # structurer des données : {}, [], strings, numbers, booleans, null.
    # Python ↔ JSON : dict↔object, list↔array, str↔string, int↔number
    #
    # Le module 'json' :
    #   json.dumps(objet) → convertit en str JSON
    #   json.loads(str)   → convertit une str JSON en objet Python
    #   json.dump(obj, fichier)  → écrit dans un fichier
    #   json.load(fichier)       → lit depuis un fichier
    # ================================================================

    def vers_dict(self) -> dict:
        """Convertit le joueur en dictionnaire sérialisable JSON."""
        return {
            "nom": self.nom,
            "niveau": self.niveau,
            "pv": self.pv,
            "pv_max": self.pv_max,
            "attaque": self.attaque,
            "defense": self.defense,
            "experience": self.experience,
            "xp_prochain_niveau": self.xp_prochain_niveau,
            "or_possede": self.or_possede,
            "salles_explorees": self.salles_explorees,
            "ennemis_tues": self.ennemis_tues,
            # Dictionnaire en compréhension (dict comprehension) :
            # {nouvelle_cle: nouvelle_valeur for cle, valeur in dict.items()}
            "inventaire": {
                nom: {
                    "nom": obj.nom,
                    "type_objet": obj.type_objet,
                    "valeur": obj.valeur,
                    "rarete": obj.rarete.value,
                    "description": obj.description
                }
                for nom, obj in self.inventaire.items()
            },
            "equipement": {
                slot: (obj.nom if obj else None)
                for slot, obj in self.equipement.items()
            },
        }

    @classmethod
    def depuis_dict(cls, data: dict) -> "Joueur":
        """
        @classmethod : méthode de CLASSE (pas d'instance).
        'cls' = la classe elle-même (au lieu de 'self' = l'instance).
        Utilisé comme "constructeur alternatif" (factory method).

        Ici, recrée un Joueur depuis un dictionnaire sauvegardé.
        """
        joueur = cls(data["nom"])   # cls() = Joueur() appelle __init__
        joueur.niveau = data["niveau"]
        joueur.pv_max = data["pv_max"]
        joueur.pv = data["pv"]
        joueur.attaque = data["attaque"]
        joueur.defense = data["defense"]
        joueur.experience = data["experience"]
        joueur.xp_prochain_niveau = data["xp_prochain_niveau"]
        joueur.or_possede = data["or_possede"]
        joueur.salles_explorees = data["salles_explorees"]
        joueur.ennemis_tues = data["ennemis_tues"]

        # Reconstruire l'inventaire depuis les dicts
        for nom, obj_data in data.get("inventaire", {}).items():
            # Rarete(valeur) → récupère l'Enum depuis sa valeur str
            rarete = Rarete(obj_data["rarete"])
            obj = Objet(
                nom=obj_data["nom"],
                type_objet=obj_data["type_objet"],
                valeur=obj_data["valeur"],
                rarete=rarete,
                description=obj_data.get("description", ""),
            )
            joueur.inventaire[nom] = obj

        # Reconstruire l'équipement
        for slot, nom_obj in data.get("equipement", {}).items():
            if nom_obj and nom_obj in joueur.inventaire:
                joueur.equipement[slot] = joueur.inventaire[nom_obj]

        return joueur


class Ennemi(Entite):
    """
    Hérite de Entite.
    Représente un ennemi rencontré dans le donjon.
    """

    def __init__(self, nom: str, pv_max: int, attaque: int, defense: int,
                 niveau: int, xp_recompense: int, or_recompense: int,
                 type_ennemi: TypeEnnemi = TypeEnnemi.NORMAL,
                 butin_possible: list[Objet] | None = None):
        super().__init__(nom, pv_max, attaque, defense, niveau)
        self.xp_recompense = xp_recompense
        self.or_recompense = or_recompense
        self.type_ennemi = type_ennemi
        # Si butin_possible est None, on utilise une liste vide
        # (Ne jamais mettre une liste comme valeur par défaut dans la signature
        # → danger de partage d'état entre instances !)
        self.butin_possible = butin_possible or []

    def __str__(self):
        prefixes = {
            TypeEnnemi.FAIBLE:  "💀",
            TypeEnnemi.NORMAL:  "👾",
            TypeEnnemi.ELITE:   "⚠️",
            TypeEnnemi.BOSS:    "💥",
        }
        p = prefixes.get(self.type_ennemi, "👾")
        return f"{p} {self.nom} (Niv.{self.niveau})"

    def drop_butin(self) -> Objet | None:
        """Retourne aléatoirement un objet du butin ou None."""
        if not self.butin_possible:
            return None
        # random.random() → float aléatoire entre 0.0 et 1.0
        if random.random() < 0.4:   # 40% de chance de drop
            return random.choice(self.butin_possible)
        return None


# ================================================================
# NOTION 9 : LES FONCTIONS DE GÉNÉRATION (FACTORY)
# ================================================================
# Des fonctions qui créent et retournent des objets configurés.
# Évite de dupliquer la logique de création partout dans le code.
# ================================================================

def creer_objets_disponibles() -> dict[str, Objet]:
    """Retourne le catalogue complet des objets du jeu."""
    return {
        "Épée Rouillée":     Objet("Épée Rouillée",     "arme",   5,  Rarete.COMMUN),
        "Épée de Fer":       Objet("Épée de Fer",        "arme",   12, Rarete.COMMUN),
        "Épée d'Argent":     Objet("Épée d'Argent",     "arme",   20, Rarete.RARE),
        "Lame de Flamme":    Objet("Lame de Flamme",     "arme",   32, Rarete.EPIQUE),
        "Excalibur":         Objet("Excalibur",           "arme",   50, Rarete.LEGENDAIRE),
        "Tunique en Cuir":   Objet("Tunique en Cuir",    "armure",  4, Rarete.COMMUN),
        "Armure de Mailles": Objet("Armure de Mailles",  "armure", 10, Rarete.COMMUN),
        "Plastron d'Acier":  Objet("Plastron d'Acier",   "armure", 18, Rarete.RARE),
        "Armure de Dragon":  Objet("Armure de Dragon",   "armure", 30, Rarete.EPIQUE),
        "Potion Faible":     Objet("Potion Faible",      "potion", 30, Rarete.COMMUN),
        "Potion Normale":    Objet("Potion Normale",     "potion", 60, Rarete.COMMUN),
        "Élixir de Vie":     Objet("Élixir de Vie",      "potion", 120, Rarete.RARE),
    }


def creer_ennemi_aleatoire(niveau_joueur: int) -> Ennemi:
    """
    Crée un ennemi aléatoire adapté au niveau du joueur.

    Paramètre :
        niveau_joueur (int) : niveau actuel du joueur

    Retourne :
        Ennemi : un ennemi configuré
    """
    objets = creer_objets_disponibles()

    # Données des ennemis : liste de tuples
    # (nom, pv_base, atq_base, def_base, xp, or, type)
    ennemis_data = [
        ("Rat Géant",      25,  8,  1,  20,  5,  TypeEnnemi.FAIBLE),
        ("Gobelin",        40, 12,  3,  35, 10,  TypeEnnemi.NORMAL),
        ("Squelette",      50, 15,  5,  45, 15,  TypeEnnemi.NORMAL),
        ("Ogre",           80, 20,  8,  70, 25,  TypeEnnemi.ELITE),
        ("Troll des Caves",100, 25, 10,  90, 35,  TypeEnnemi.ELITE),
        ("Vampire",        90, 28, 12, 100, 40,  TypeEnnemi.ELITE),
        ("Dragon Noir",   200, 40, 20, 300, 100, TypeEnnemi.BOSS),
    ]

    # Sélection aléatoire pondérée par le niveau du joueur
    # Plus le joueur est haut niveau, plus les ennemis sont forts
    index_max = min(len(ennemis_data) - 1, niveau_joueur + 2)
    # randint inclut les deux bornes
    index = random.randint(0, index_max)
    data = ennemis_data[index]

    nom, pv_b, atq_b, def_b, xp, or_base, type_e = data
    # Dépackage d'un tuple à 7 éléments

    # Mise à l'échelle selon le niveau du joueur
    facteur = 1.0 + (niveau_joueur - 1) * 0.15
    pv_final  = int(pv_b  * facteur)
    atq_final = int(atq_b * facteur)
    xp_final  = int(xp    * facteur)
    or_final  = int(or_base * facteur) + random.randint(0, 10)

    # Butin possible selon le type d'ennemi
    butin = []
    if type_e == TypeEnnemi.FAIBLE:
        butin = [objets["Potion Faible"]]
    elif type_e == TypeEnnemi.NORMAL:
        butin = [objets["Potion Faible"], objets["Épée de Fer"], objets["Tunique en Cuir"]]
    elif type_e == TypeEnnemi.ELITE:
        butin = [objets["Potion Normale"], objets["Épée d'Argent"], objets["Armure de Mailles"]]
    elif type_e == TypeEnnemi.BOSS:
        butin = [objets["Élixir de Vie"], objets["Lame de Flamme"], objets["Armure de Dragon"]]

    return Ennemi(
        nom=nom,
        pv_max=pv_final,
        attaque=atq_final,
        defense=def_b,
        niveau=niveau_joueur,
        xp_recompense=xp_final,
        or_recompense=or_final,
        type_ennemi=type_e,
        butin_possible=butin,
    )


# ================================================================
# NOTION 10 : GESTION DES FICHIERS ET JSON
# ================================================================

FICHIER_SAUVEGARDE = "sauvegarde_rpg.json"


def sauvegarder(joueur: Joueur):
    """Sauvegarde l'état du joueur dans un fichier JSON."""
    try:
        # 'with open(fichier, mode) as f:' ouvre un fichier.
        # Le 'with' garantit que le fichier est fermé même en cas d'erreur.
        # Mode "w" = write (écriture, écrase le fichier existant)
        # encoding="utf-8" = gère les accents
        with open(FICHIER_SAUVEGARDE, "w", encoding="utf-8") as f:
            # json.dump(objet_python, fichier, indent=4)
            # indent=4 → formatage indenté (plus lisible)
            json.dump(joueur.vers_dict(), f, ensure_ascii=False, indent=4)
        print(f"  💾 Partie sauvegardée dans '{FICHIER_SAUVEGARDE}'")
    except (IOError, OSError) as e:
        # IOError/OSError = erreurs d'entrée/sortie (fichier, réseau...)
        raise PartieSauvegardeError(f"Impossible de sauvegarder : {e}") from e


def charger_sauvegarde() -> Joueur | None:
    """
    Tente de charger une sauvegarde.
    Retourne un Joueur si succès, None si pas de sauvegarde.
    """
    if not os.path.exists(FICHIER_SAUVEGARDE):
        return None   # None = "pas de valeur" (null dans d'autres langages)

    try:
        # Mode "r" = read (lecture)
        with open(FICHIER_SAUVEGARDE, "r", encoding="utf-8") as f:
            data = json.load(f)   # Convertit le JSON en dict Python

        return Joueur.depuis_dict(data)   # Appel du @classmethod

    except (json.JSONDecodeError, KeyError, ValueError) as e:
        print(f"  ⚠ Sauvegarde corrompue : {e}")
        return None


# ================================================================
# NOTION 11 : LE SYSTÈME DE COMBAT
# ================================================================

def combat(joueur: Joueur, ennemi: Ennemi) -> bool:
    """
    Gère un combat tour par tour entre le joueur et un ennemi.

    Retourne :
        bool : True si le joueur a gagné, False s'il est mort
    """
    os.system("clear" if os.name != "nt" else "cls")
    print("═" * 45)
    print(f"  COMBAT : {joueur.nom}  VS  {ennemi}")
    print("═" * 45)

    tour = 1   # Compteur de tour

    while joueur.est_vivant and ennemi.est_vivant:

        print(f"\n  ── Tour {tour} ──")
        print(f"  {joueur.nom} : {joueur.barre_pv}")
        print(f"  {ennemi.nom} : {ennemi.barre_pv}")
        print()

        # ── Action du joueur ──
        print("  Que fais-tu ?")
        print("  [1] Attaquer")
        print("  [2] Utiliser une potion (si disponible)")
        print("  [3] Fuir")

        choix = input("\n  Ton choix → ").strip()

        if choix == "1":
            degats = joueur.calculer_degats(ennemi)
            ennemi.pv -= degats
            print(f"  ⚔ Tu infliges {degats} dégâts à {ennemi.nom} !")

        elif choix == "2":
            # Chercher une potion dans l'inventaire
            potions = {
                nom: obj
                for nom, obj in joueur.inventaire.items()
                if obj.type_objet == "potion"
            }
            if potions:
                # Prendre la première potion disponible
                nom_potion = next(iter(potions))   # iter() + next() = premier élément
                joueur.equiper(nom_potion)
            else:
                print("  ⚠ Pas de potion dans l'inventaire ! Tour perdu.")

        elif choix == "3":
            # 50% de chance de fuir réussie
            if random.random() < 0.5:
                print("  🏃 Tu prends la fuite !")
                return True   # On considère "fuite" comme une victoire partielle
            else:
                print("  ✗ Impossible de fuir !")

        else:
            print("  ⚠ Choix invalide, tu perds ton tour !")

        # ── Riposte de l'ennemi (s'il est encore vivant) ──
        if ennemi.est_vivant:
            degats_ennemi = ennemi.calculer_degats(joueur)
            joueur.pv -= degats_ennemi
            print(f"  💢 {ennemi.nom} t'inflige {degats_ennemi} dégâts !")

        tour += 1
        time.sleep(0.8)   # Petite pause pour lisibilité

    # ── Résultat du combat ──
    print("\n" + "═" * 45)

    if not ennemi.est_vivant:
        print(f"  🏆 VICTOIRE ! Tu as vaincu {ennemi.nom} !")
        joueur.gagner_xp(ennemi.xp_recompense)
        joueur.or_possede += ennemi.or_recompense
        joueur.ennemis_tues += 1
        print(f"  🪙 +{ennemi.or_recompense} or")

        butin = ennemi.drop_butin()
        if butin:
            print(f"\n  💎 BUTIN : {butin}")
            joueur.ramasser(butin)

        time.sleep(1.5)
        return True

    else:
        print(f"  💀 Tu as été vaincu par {ennemi.nom}...")
        time.sleep(2)
        return False


# ================================================================
# BOUCLE PRINCIPALE DU JEU
# ================================================================

def afficher_menu_principal():
    """Affiche le menu de la salle et retourne le choix du joueur."""
    print("\n  Que veux-tu faire ?")
    print("  [1] Explorer (avancer dans le donjon)")
    print("  [2] Voir tes statistiques")
    print("  [3] Gérer l'inventaire / s'équiper")
    print("  [4] Sauvegarder")
    print("  [5] Quitter")
    return input("\n  Ton choix → ").strip()


def gerer_inventaire(joueur: Joueur):
    """Affiche l'inventaire et permet d'équiper des objets."""
    os.system("clear" if os.name != "nt" else "cls")
    joueur.afficher_statut()

    if not joueur.inventaire:
        print("  Inventaire vide.")
        input("\n  [Entrée pour revenir]")
        return

    print("\n  Quel objet veux-tu utiliser/équiper ?")
    # Enumérer les éléments avec leur index
    # enumerate(iterable, start=1) → paires (index, valeur)
    noms = list(joueur.inventaire.keys())
    for i, nom in enumerate(noms, start=1):
        print(f"  [{i}] {joueur.inventaire[nom]}")
    print("  [0] Retour")

    choix = input("\n  Ton choix → ").strip()

    try:
        index = int(choix)
        if 1 <= index <= len(noms):
            joueur.equiper(noms[index - 1])
    except ValueError:
        pass   # Saisie invalide → on ignore

    input("\n  [Entrée pour continuer]")


def boucle_donjon(joueur: Joueur):
    """
    Boucle principale du donjon.
    Gère l'exploration, les combats, les événements aléatoires.
    """
    print(f"\n  Tu entres dans les profondeurs du donjon, {joueur.nom}...")
    print("  Des torches vacillantes éclairent des couloirs de pierre.")
    time.sleep(2)

    objets_catalogue = creer_objets_disponibles()

    while True:
        os.system("clear" if os.name != "nt" else "cls")
        print("═" * 45)
        print(f"  DONJON  —  Salle {joueur.salles_explorees + 1}")
        print(f"  {joueur.nom}  |  Niv.{joueur.niveau}  |  {joueur.pv}/{joueur.pv_max} PV  |  {joueur.or_possede}🪙")
        print("═" * 45)

        choix = afficher_menu_principal()

        if choix == "1":
            # ── Explorer : événement aléatoire ──
            joueur.salles_explorees += 1
            evenement = random.random()   # float entre 0 et 1

            # ================================================================
            # NOTION 12 : CONDITIONS IMBRIQUÉES ET PROBABILITÉS
            # Ici on "slice" les probabilités :
            #   0.00 → 0.60 : combat (60%)
            #   0.60 → 0.75 : trésor (15%)
            #   0.75 → 0.90 : objet caché (15%)
            #   0.90 → 1.00 : salle vide (10%)
            # ================================================================
            if evenement < 0.60:
                # Combat !
                ennemi = creer_ennemi_aleatoire(joueur.niveau)
                print(f"\n  ⚠ Un {ennemi.nom} surgit de l'ombre !")
                time.sleep(1.5)
                victoire = combat(joueur, ennemi)

                if not victoire:
                    print("\n  GAME OVER")
                    print(f"  Salles explorées : {joueur.salles_explorees}")
                    print(f"  Ennemis tués     : {joueur.ennemis_tues}")
                    print(f"  Or amassé        : {joueur.or_possede} 🪙")

                    # Supprimer la sauvegarde après la mort
                    if os.path.exists(FICHIER_SAUVEGARDE):
                        os.remove(FICHIER_SAUVEGARDE)
                    return   # Quitte la fonction = fin du jeu

            elif evenement < 0.75:
                # Coffre au trésor !
                or_trouve = random.randint(20, 80)
                joueur.or_possede += or_trouve
                print(f"\n  💰 Tu trouves un coffre ! +{or_trouve} or !")
                input("  [Entrée pour continuer]")

            elif evenement < 0.90:
                # Objet caché
                noms_objets = list(objets_catalogue.keys())
                objet = objets_catalogue[random.choice(noms_objets)]
                print(f"\n  ✨ Tu trouves un objet caché dans une niche !")
                joueur.ramasser(objet)
                input("  [Entrée pour continuer]")

            else:
                # Salle vide : repos
                soin = int(joueur.pv_max * 0.1)   # 10% des PV max
                joueur.pv += soin
                print(f"\n  😌 Salle vide. Tu te reposes et récupères {soin} PV.")
                input("  [Entrée pour continuer]")

        elif choix == "2":
            os.system("clear" if os.name != "nt" else "cls")
            joueur.afficher_statut()
            input("\n  [Entrée pour revenir]")

        elif choix == "3":
            gerer_inventaire(joueur)

        elif choix == "4":
            try:
                sauvegarder(joueur)
            except PartieSauvegardeError as e:
                print(f"  ✗ Erreur de sauvegarde : {e}")
            input("  [Entrée pour continuer]")

        elif choix == "5":
            print("\n  À bientôt, aventurier !\n")
            sys.exit(0)   # sys.exit(0) quitte le programme (0 = succès)


def main():
    """Écran d'accueil et gestion de la création / chargement de partie."""

    os.system("clear" if os.name != "nt" else "cls")
    print("╔" + "═" * 43 + "╗")
    print("║          DONJON RPG — Python             ║")
    print("║       Un jeu de rôle en mode texte       ║")
    print("╚" + "═" * 43 + "╝")
    print()

    # Vérifier s'il existe une sauvegarde
    sauvegarde = charger_sauvegarde()

    if sauvegarde:
        print(f"  Sauvegarde trouvée : {sauvegarde.nom} (Niv.{sauvegarde.niveau})")
        print()
        print("  [1] Charger la partie sauvegardée")
        print("  [2] Nouvelle partie")
        print("  [3] Quitter")

        choix = input("\n  Ton choix → ").strip()

        if choix == "1":
            joueur = sauvegarde
            print(f"\n  Bienvenue de retour, {joueur.nom} !")
        elif choix == "2":
            nom = input("\n  Quel est ton nom, aventurier ? → ").strip()
            if not nom:
                nom = "Aventurier"
            joueur = Joueur(nom)

            # Équipement de départ
            objets = creer_objets_disponibles()
            joueur.ramasser(objets["Épée Rouillée"])
            joueur.ramasser(objets["Tunique en Cuir"])
            joueur.ramasser(objets["Potion Faible"])
            joueur.equiper("Épée Rouillée")
            joueur.equiper("Tunique en Cuir")
        elif choix == "3":
            sys.exit(0)
        else:
            print("Choix invalide, nouvelle partie.")
            joueur = Joueur("Aventurier")
    else:
        print("  Aucune sauvegarde trouvée.")
        print()
        print("  [1] Nouvelle partie")
        print("  [2] Quitter")

        choix = input("\n  Ton choix → ").strip()

        if choix == "2":
            sys.exit(0)

        nom = input("\n  Quel est ton nom, aventurier ? → ").strip()
        if not nom:
            nom = "Aventurier"
        joueur = Joueur(nom)

        objets = creer_objets_disponibles()
        joueur.ramasser(objets["Épée Rouillée"])
        joueur.ramasser(objets["Tunique en Cuir"])
        joueur.ramasser(objets["Potion Faible"])
        joueur.equiper("Épée Rouillée")
        joueur.equiper("Tunique en Cuir")

    time.sleep(1)
    boucle_donjon(joueur)


if __name__ == "__main__":
    main()
