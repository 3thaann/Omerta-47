# Aetherbloom — Game Design

> Document de référence persistant. Toutes les valeurs numériques citées ici
> sont des valeurs de départ et vivent dans `src/ReplicatedStorage/Shared/Config.luau`.
> Si une valeur diverge entre ce document et `Config.luau`, **`Config.luau` fait foi** —
> et ce document doit être corrigé.

## 1. Modèle

Chaque joueur reçoit une **galaxie flottante** (un plot). Il y plante des
**Blooms**, des créatures-plantes.

Un Bloom possède :

- un **élément**,
- une **rareté**,
- une **personnalité**,
- 0 à n **mutations**,
- un **stade de croissance** (0 → 1),
- une **position relative** sur le plot.

Une fois mûr, il produit de la valeur au fil du temps (convertie en **Cristaux**)
et peut muter à la récolte ou au tick.

## 2. Éléments

| Élément | Nom joueur | Icône |
| --- | --- | --- |
| `Solar` | Solaire | ☀️ |
| `Lunar` | Lunaire | 🌙 |
| `Stellar` | Stellaire | ✦ |
| `Nebula` | Nébuleuse | ☁️ |
| `Void` | Void | 🕳️ |
| `Crystal` | Cristal | 💎 |

## 3. Raretés

| Rareté | Nom joueur | Poids de drop | Mult. valeur |
| --- | --- | ---: | ---: |
| `Common` | Commun | 1000 | ×1 |
| `Rare` | Rare | 300 | ×2 |
| `Epic` | Épique | 80 | ×5 |
| `Legendary` | Légendaire | 18 | ×15 |
| `Mythic` | Mythique | 1.8 | ×60 |
| `Celestial` | Céleste | 0.2 | ×250 |

Obtenir un **Mythique** ou un **Céleste** déclenche l'Echo Network (§7).

## 4. Personnalités

Tirées à la plantation. Chacune a un effet réel sur le gameplay, pas cosmétique.

| Personnalité | Nom joueur | Effet |
| --- | --- | --- |
| `Curious` | Curieux | +5 % de chance de mutation sur ce Bloom |
| `Lazy` | Paresseux | Production réduite (×0.6), mais ×3 capacité de stockage (idéal AFK) |
| `Social` | Sociable | +10 % de production par voisin proche |
| `Aggressive` | Agressif | +30 % de valeur, mais vole de l'énergie aux voisins (réduit leur production) |
| `Wise` | Sage | Pousse 20 % plus vite |

## 5. Mutations

Axe **séparé** de la rareté. Les mutations multiplient la valeur et se cumulent
entre elles (produit des multiplicateurs).

| Mutation | Nom joueur | Chance / disponibilité | Effet |
| --- | --- | --- | --- |
| — | Aucune | défaut | — |
| `Golden` | Doré | commune | ×2 valeur |
| `Frosted` | Givré | peu commune | ×3 valeur |
| `Shimmering` | Chatoyant | peu commune | ×1.5 valeur |
| `Echoing` | Échoïque | 0.1 % (tirage absolu, indépendant) | Déclenche l'Echo Network à la récolte + ×2 valeur |
| `Prismatic` | Prismatique | Éclipse uniquement | ×20 valeur |
| `Voidtouched` | Vide-touchée | Éclipse uniquement | ×15 valeur + effet spécial |

## 6. Cycle temps réel et Éclipse

Cinq phases de **20 minutes** chacune, soit un cycle de **6000 s**. La phase est
dérivée de `os.time()`, jamais d'un timer accumulé : tous les serveurs affichent
la même phase sans messaging, et le cycle survit aux redémarrages.

| Phase | Nom joueur | Effet |
| --- | --- | --- |
| `Dawn` | 🌅 Aube | +50 % croissance |
| `Day` | ☀️ Jour | +50 % production |
| `Dusk` | 🌆 Crépuscule | +50 % mutations |
| `Night` | 🌙 Nuit | ×2 mutations, −50 % production |
| `Aurora` | 🌌 Aurore | ×1.8 mutations, +20 % global (croissance et production) |
| `Eclipse` | 🌑 Éclipse | **Overlay**, 8 % de chance par cycle, 5 min : ×10 mutations, débloque Prismatique + Vide-touchée |

L'Éclipse est un **overlay** : elle peut survenir pendant n'importe quelle phase
et se superpose à ses effets.

### 6.1 Ordre de stacking (normatif)

Cet ordre est la spécification. Il est implémenté par **une seule fonction par
axe** — voir `ARCHITECTURE.md` §3.D.

```
chanceMutation = base
               × multPhase
               × multEcho          (×3 si au moins un écho actif)
               × multPerso         (Curieux ×1.05)
               × multConstellation (Pentagramme ×1.10)
               × multEclipse       (×10 si éclipse)
               → clamp(0, 1)

valeurProduction = baseRareté
                 × multPhaseProd
                 × multEcho              (×1.5)
                 × multMutations         (produit de toutes les mutations)
                 × multPerso
                 × multConstellationProd
                 puis application du vol Agressif   (par tick de production)

vitesseCroissance = base
                  × multPhaseGrowth  (Aube)
                  × multSage         (1.2)
                  × multQuartet
```

## 7. Echo Network

**Déclencheurs** (rares, jamais dans une boucle) :

- drop d'un Bloom **Mythique** ou **Céleste**,
- récolte d'un Bloom portant la mutation **Échoïque** (0.1 %).

**Effet, 60 secondes, sur *tous* les serveurs :**

- ×3 chance de mutation,
- ×1.5 valeur de production,
- +50 Cristaux au joueur déclencheur.

Les échos concurrents ne cumulent pas leurs multiplicateurs : tant qu'au moins un
écho est actif, les multiplicateurs fixes ci-dessus s'appliquent, et un nouvel
écho ne fait que prolonger la fenêtre. Détails techniques : `ARCHITECTURE.md` §3.A.

## 8. Constellations émergentes

**Aucune documentation en jeu — c'est volontaire.** Le joueur doit les découvrir.

| Motif | Condition | Bonus |
| --- | --- | --- |
| `Triplet` | 3 Blooms du même élément à proximité | +50 % production |
| `Quartet` | 4 éléments différents à proximité | +25 % production + croissance plus rapide |
| `Pentagram` | 5 Blooms en pentagone régulier | +10 % mutations |
| `Spiral` | 7+ Blooms en spirale | ×2 récompenses Echo |

Le placement est **libre** sur la surface du plot (snap sur une grille fine de
1 stud pour la propreté), ce qui est la condition nécessaire pour que
« pentagone » et « spirale » aient un sens. Détails d'implémentation :
`ARCHITECTURE.md` §3.B.

## 9. Cristaux de mémoire (snapshots)

Le joueur capture à tout moment un **snapshot** de l'état complet de sa galaxie :
Blooms, positions, mutations, stade de croissance.

Une UI permet de lister ses snapshots et d'en revoir un (« ma galaxie à
l'étape 12 »).

Plafond : **3 snapshots gratuits** (extensible plus tard via gamepass). Stockage
dans un DataStore séparé, clé `userId_snapshotId` ; seules des métadonnées
légères (id, timestamp, label, nombre de Blooms) restent dans le profil
principal. Détails : `ARCHITECTURE.md` §3.E.

## 10. Décisions de design actées

Ces choix sont pré-remplis et modifiables — ils sont notés ici pour être
discutables explicitement plutôt que subis.

1. **Placement libre** (snap grille fine) plutôt que slots fixes. Requis par les
   constellations.
2. **Échos concurrents** : multiplicateurs fixes, fenêtre renouvelée, pas de
   cumul (évite l'emballement).
3. **Éclipse dérivée d'un RNG seedé sur l'index du cycle** → synchronisée entre
   tous les serveurs sans messaging. Alternative disponible : éclipse locale au
   serveur (`Config.Eclipse.Synchronised = false`).
4. **Snapshots** : 3 gratuits, DataStore séparé.
5. Éléments / raretés / mutations / poids ci-dessus = **valeurs de départ**,
   toutes dans `Config.luau`.

### Interprétations retenues (à valider)

- **Aurore, « +20 % global »** est appliqué à la croissance et à la production
  (×1.2 chacune) ; le multiplicateur de mutation reste à ×1.8 exactement, il
  n'est pas re-multiplié par 1.2.
- **Échoïque à 0.1 %** est un tirage **absolu et indépendant**, hors table
  pondérée et hors chaîne de stacking. Sinon les multiplicateurs de phase et
  d'éclipse (jusqu'à ×30) transformeraient une mutation « 0.1 % » en événement
  courant, et l'Echo Network se déclencherait en boucle.
