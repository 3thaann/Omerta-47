# Guide d'apprentissage Python — 3 Jeux progressifs

## Comment utiliser ces jeux

Chaque jeu est conçu pour t'enseigner des concepts Python de plus en plus avancés.
**Lis les commentaires dans le code** — ils expliquent chaque notion en détail.

---

## Jeu 1 — `jeu_01_devinette.py` (SIMPLE)

**Comment lancer :** `python jeu_01_devinette.py`

| Notion | Où la trouver dans le code |
|--------|---------------------------|
| Variables & types (int, str, bool) | Lignes après `def jouer()` |
| `import` et modules | Tout en haut du fichier |
| `print()` et `input()` | Dans la boucle while |
| Conditions `if / elif / else` | Section NOTION 9 |
| Boucle `while` | Section NOTION 6 |
| `try / except` | Section NOTION 8 |
| f-strings | Section NOTION 5 |
| Fonctions `def` | Section NOTION 3 |
| `if __name__ == "__main__"` | Toute fin du fichier |

**Concept clé à retenir :** La boucle `while` combinée à des conditions `if/elif/else` permet de contrôler le déroulement d'un programme.

---

## Jeu 2 — `jeu_02_pendu.py` (DIFFICILE)

**Comment lancer :** `python jeu_02_pendu.py`

| Notion | Où la trouver dans le code |
|--------|---------------------------|
| Listes `[]` | Définition de `MOTS` et `DESSINS_PENDU` |
| Tuples `()` | Chaque entrée de `MOTS` |
| Sets `{}` | Dans `jouer()` — `lettres_trouvees`, `lettres_ratees` |
| Méthodes de chaînes (`.lower()`, `.strip()`...) | Section NOTION 8 |
| Compréhension de liste | Fonction `afficher_mot()` — Section NOTION 4 |
| `all()`, `sorted()`, `len()` | Fonctions `mot_complet()` et `afficher_etat()` |
| Fonctions avec paramètres et `return` | Section NOTION 3 |
| Portée des variables (scope) | Dans `demander_lettre()` |
| Module `os` | Début de `afficher_etat()` |

**Concept clé à retenir :** Les **sets** sont parfaits pour stocker des éléments sans doublons et tester rapidement l'appartenance.

---

## Jeu 3 — `jeu_03_donjon_rpg.py` (EXPERT)

**Comment lancer :** `python jeu_03_donjon_rpg.py`

| Notion | Où la trouver dans le code |
|--------|---------------------------|
| Classes & objets (`class`, `__init__`, `self`) | Classe `Entite` — Section NOTION 4 |
| Héritage (`Joueur(Entite)`) | Classe `Joueur` — Section NOTION 6 |
| Propriétés `@property` | Dans `Entite` — Section NOTION 5 |
| Méthodes spéciales (`__str__`, `__repr__`) | Classe `Entite` |
| Dictionnaires `dict` | Section NOTION 7 |
| Énumérations `Enum` | Section NOTION 1 |
| Exceptions personnalisées | Section NOTION 2 |
| Dataclasses `@dataclass` | Classe `Objet` — Section NOTION 3 |
| JSON & fichiers | Section NOTION 10 |
| `@classmethod`, `@staticmethod` | Méthode `depuis_dict()` — Section NOTION 8 |
| Annotations de type | Partout dans les fonctions |

**Concept clé à retenir :** La **POO** permet d'organiser le code en objets autonomes avec leurs propres données (attributs) et comportements (méthodes). L'**héritage** évite la duplication.

---

## Progression recommandée

```
Semaine 1-2 : Jeu 1 (Devinette)
  → Comprends les variables, conditions, boucles, fonctions

Semaine 3-4 : Jeu 2 (Pendu)
  → Maîtrise les collections (list, set, tuple) et les méthodes

Semaine 5-8 : Jeu 3 (Donjon RPG)
  → Explore la POO, JSON, modules avancés
```

## Pour aller plus loin

Une fois les 3 jeux compris, essaie de modifier :
- **Jeu 1** : Ajoute un système de score (points selon nombre de tentatives)
- **Jeu 2** : Ajoute des catégories au choix avec un menu
- **Jeu 3** : Ajoute un nouveau type d'ennemi ou un nouveau slot d'équipement
