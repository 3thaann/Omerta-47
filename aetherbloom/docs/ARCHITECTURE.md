# Aetherbloom — Architecture

> Document de référence persistant. À lire avant de toucher au code.

## 1. Règles transverses (non négociables)

1. **Autorité serveur totale.** Le client demande et affiche, rien d'autre.
   Aucune économie, croissance, mutation ou placement décidés côté client.
2. **Toute requête client est validée** : existence, propriété, distance,
   cooldown, fonds. Le rate-limit (`Net`) est le plancher, pas le plafond.
3. `--!strict` partout. **Les types d'abord** (`Types.luau`), le reste s'y
   conforme.
4. **Aucune valeur magique hors `Config.luau`.**
5. `pcall` sur tout I/O (DataStore, MessagingService). Messaging en
   *fire-and-forget* : la correction de l'état persistant n'en dépend jamais.
6. **Aucune boucle serrée serveur.** Les ticks sont batchés à intervalle
   raisonnable (`Config.Growth.TickIntervalSeconds`, `Config.Production.*`).
7. **Code en anglais** (identifiants, commentaires, logs). **Texte joueur en
   français** (UI, noms de Blooms, personnalités).

## 2. Pattern de services (Knit-lite, zéro dépendance)

Chaque service (serveur) et contrôleur (client) est un `ModuleScript` qui
retourne une table :

```lua
{
    Name  : string,        -- unique
    Init  : (self) -> (),  -- optionnel. Câblage de références. NE DOIT PAS yield.
    Start : (self) -> (),  -- optionnel. Démarrage runtime. Peut yield.
}
```

`Shared/Framework.luau` fait le bootstrap en trois passes :

1. **Load** — `require` de tous les `ModuleScript` du dossier, triés par nom
   (ordre de boot reproductible), puis enregistrement.
2. **Init** — appel synchrone de tous les `Init`.
3. **Start** — appel de tous les `Start`, chacun dans son propre thread
   (`task.spawn`) : un `Start` qui yield ne bloque pas le boot des autres.

C'est cette séparation en deux passes qui **supprime le besoin d'ordonner les
dépendances à la main** : quand le premier `Init` s'exécute, tous les modules
existent déjà.

Chaque passe est protégée par `xpcall` + traceback : un service cassé est signalé
bruyamment dans la console sans faire tomber le boot complet.

### Accès inter-services

- **Par défaut : `require` direct du module voisin.** On garde le typage Luau
  complet. La direction des dépendances est documentée en §4.
- `Framework.Get("NomDuService")` existe **uniquement** pour les rares cas où un
  `require` direct créerait un cycle. Il retourne le type faible
  `Types.LifecycleModule`.

## 3. Contraintes techniques critiques

### 3.A — Echo Network (MessagingService)

- **Un seul topic** : `Config.Echo.Topic` (`"EchoNetwork"`).
- Payload minimal : `{ origin = game.JobId, playerId, playerName, echoKind, ts }`.
  Budget dur : **1 KB pour l'enveloppe complète** ; on vise
  `Config.Echo.MaxPayloadBytes` (800 B).
- `PublishAsync` **uniquement sur des événements rares** (drop Mythique/Céleste,
  mutation Échoïque). Jamais dans une boucle. `pcall` obligatoire.
- **Double-application.** Roblox livre le message au serveur émetteur aussi. On
  applique donc le feedback local (récompense + buff) **immédiatement** côté
  serveur déclencheur, et le handler `SubscribeAsync` **ignore le message si
  `data.origin == game.JobId`**. Les autres serveurs appliquent via le handler.
- **Buff global** = ensemble d'échos actifs, chacun avec son `expiresAt`. Tant
  qu'il y a ≥ 1 écho actif, on applique des **multiplicateurs fixes** (×3
  mutation, ×1.5 valeur). On **ne cumule pas** les multiplicateurs entre échos
  concurrents (sinon emballement) : un nouvel écho ne fait que renouveler ou
  prolonger la fenêtre. Nettoyage des échos expirés à intervalle
  (`Config.Echo.CleanupIntervalSeconds`).
- **En Studio, le cross-serveur n'existe pas** (une seule instance).
  `AdminService` expose une commande qui simule la réception d'un écho
  localement. Le vrai cross-serveur ne se teste qu'en jeu **publié**, avec
  plusieurs serveurs live.

### 3.B — Détection de constellations

- **Placement libre** sur la surface du plot, snap sur une grille de
  `Config.Plot.GridSnap` (1 stud) pour la propreté seulement. Positions stockées
  **relatives à l'origine du plot** (`Plot.origin`), jamais en monde : les plots
  sont recyclés entre joueurs.
- Détection **incrémentale et debouncée** : déclenchée au placement/retrait, pas
  chaque frame (`Config.ConstellationDetection.DebounceSeconds`). Résultat **mis
  en cache par plot**.
- Heuristiques **tolérantes** :
  - **Triplet** — 3 Blooms du même élément tous dans un rayon `TripletRadius`.
  - **Quartet** — 4 Blooms de 4 éléments distincts en proximité.
  - **Pentagramme** — 5 Blooms : calcul du centroïde, vérification que les 5
    points sont ~équidistants du centroïde (`PentagramRadiusTolerance`) et
    ~espacés de 72° (`PentagramAngleToleranceDegrees`).
  - **Spirale** — 7+ Blooms : tri par angle autour du centroïde, puis
    vérification que le rayon croît de façon ~monotone (Archimède approx.), avec
    tolérance sur le pas.
- **Overlay debug obligatoire** (togglable via `AdminService`) : sans
  visualisation des formes détectées, les tolérances pentagone/spirale sont
  intunables.
- Borne de coût : `MaxBloomsConsidered` plafonne l'entrée de la recherche de
  motifs.

### 3.C — Cycle temps réel + Éclipse

- Phase **dérivée de `os.time()`**, jamais d'un timer accumulé :

  ```
  cycleLen   = 5 * 20 * 60          -- 6000 s
  cycleNum   = floor(os.time() / cycleLen)
  phaseIndex = floor((os.time() % cycleLen) / (20 * 60))
  ```

  Conséquence : tous les serveurs affichent la même phase **sans aucun
  messaging**, et le cycle survit aux redémarrages.
- **Éclipse** : overlay événementiel, 8 % par cycle, 5 min. Dérivée d'un RNG
  **seedé sur l'index du cycle** — `Random.new(Config.Eclipse.Seed + cycleNumber)`
  — donc tous les serveurs sont d'accord sur *si* et *quand* l'éclipse tombe
  dans un cycle donné, toujours sans messaging.

  **Tradeoff.** L'alternative (éclipse locale au serveur) est plus simple mais
  casse le sentiment d'événement mondial : deux joueurs dans deux serveurs
  différents verraient des éclipses différentes, et l'Echo Network reçu pendant
  une éclipse n'aurait pas le même sens pour tout le monde. Le coût de la
  version synchronisée est qu'elle dépend d'une horloge serveur correcte et
  d'un seed partagé — changer `Config.Eclipse.Seed` après le lancement
  rebattrait les cartes pour tous les serveurs simultanément.
  Bascule : `Config.Eclipse.Synchronised = false`.

  **Décision actée : version synchronisée**, plus une commande admin
  `force-eclipse` livrée en Phase 2 pour déclencher une éclipse à la demande —
  sans quoi tester la fonctionnalité reviendrait à attendre un tirage à 8 % par
  cycle de 100 minutes.
- Les changements de phase/éclipse sont **répliqués aux clients** pour les
  visuels (Lighting + skybox via `TweenService`) et le HUD. **Le serveur reste
  la source de vérité pour les multiplicateurs** — le client n'en calcule aucun.

### 3.D — Stacking des probabilités : une fonction unique par axe

- **Tout roll de mutation** passe par une seule fonction dans `MutationService`.
- **Tout calcul de valeur de production** passe par une seule fonction
  (`BloomService` / `EconomyService`).
- Ordre normatif : voir `GAME_DESIGN.md` §6.1. `math.clamp(x, 0, 1)` sur les
  chances, à la fin.
- **Les multiplicateurs ne sont jamais disséminés** dans les call sites. Les deux
  fonctions retournent aussi un `MutationChanceBreakdown` /
  `ProductionBreakdown` (voir `Types.luau`) pour que l'overlay admin puisse
  montrer d'où vient chaque nombre.

### 3.E — Persistance

**Décision actée : ProfileStore, encapsulé derrière un `DataService` maison.**

- **ProfileStore** (successeur de ProfileService, même auteur) est vendoré comme
  `ModuleScript` dans `src/ReplicatedStorage/Shared/Packages/`. Il embarque déjà
  ses types Luau : aucune couche de types à réécrire, `Types.PlayerData` sert
  d'annotation du profil.
- **`DataService` est la seule interface** avec la persistance pour le reste du
  code. ProfileStore reste **caché derrière** : aucun autre service ne le
  requiert. `DataService` suit le pattern `Init` / `Start` comme tous les autres.
  Conséquence pratique : si ProfileStore doit être remplacé un jour, un seul
  fichier change.
- Profil **verrouillé par session** (session-lock, fourni par ProfileStore),
  autosave périodique, sauvegarde sur `BindToClose`, `pcall` + retry sur chaque
  appel DataStore.
- **La migration de version du schéma est du ressort de `DataService`**, pas de
  ProfileStore : `Config.Data.SchemaVersion` est comparé au chargement et les
  profils plus anciens passent par une chaîne de migrations.
- **Snapshots : store SÉPARÉ, sans ProfileStore.** Un simple wrapper `DataStore`
  avec `pcall` + retry (`Config.Data.SnapshotStoreName`), clé
  `userId_snapshotId`. Justification : ce sont des **blobs append-only par
  userId**, pas de l'état de session — le session-lock, l'autosave et la
  réconciliation de ProfileStore n'ont aucun sens pour eux et coûteraient des
  requêtes pour rien. Le profil principal ne garde que des **métadonnées
  légères** (`Types.SnapshotMeta` : id, timestamp, label, nombre de Blooms).
- Sérialisation **minimale** : voir `Types.SerializedBloom` — clés d'une lettre,
  éléments/raretés/mutations en index entiers (`serialIndex` dans `Config`),
  positions en floats courts. On reste très en dessous de la limite par clé.
- Plafond de snapshots : `Config.Data.MaxFreeSnapshots` (3).

## 4. Direction des dépendances

Un `require` ne doit jamais remonter cette liste (pas de cycle) :

```
Types
  └── Config
        ├── Signal
        ├── Net
        └── Framework
              └── (catalogs: BloomCatalog, Personalities, Mutations)
                    └── DataService
                          └── EconomyService
                                └── PlotService
                                      └── PhaseService
                                            └── MutationService
                                                  └── BloomService
                                                        ├── ConstellationService
                                                        ├── EchoService
                                                        ├── CrystalService
                                                        └── AdminService
```

`AdminService` est volontairement en bout de chaîne : il peut tout requérir,
rien ne le requiert.

## 5. Répartition Config ↔ catalogues

Décision (elle diverge légèrement d'une lecture littérale du découpage
initial, pour garder **une seule source de vérité**) :

- **`Config.luau` détient toutes les valeurs** : nombres de balance **et**
  métadonnées d'affichage (`displayName` FR, icône, couleur, `serialIndex`).
- **`BloomCatalog.luau`, `Personalities.luau`, `Mutations.luau`** (Phase 1+)
  sont l'**API de lecture typée** au-dessus de `Config` : tirages pondérés,
  listes ordonnées, tables de sérialisation, accesseurs qui échouent bruyamment
  sur un id inconnu.

Sans cela, les poids vivraient dans `Config` et les noms dans les catalogues :
deux listes parallèles à maintenir en phase, pour rien.

## 6. Arborescence

```
aetherbloom/
├── rokit.toml                  # toolchain (rojo 7.7.0, stylua 2.5.2, selene 0.31.0)
├── default.project.json        # mapping Rojo
├── .luaurc                     # languageMode: strict
├── stylua.toml
├── selene.toml
├── docs/
│   ├── GAME_DESIGN.md
│   └── ARCHITECTURE.md
└── src/
    ├── ReplicatedStorage/
    │   ├── Shared/
    │   │   ├── Types.luau           # tous les types du domaine
    │   │   ├── Config.luau          # toutes les constantes de balance
    │   │   ├── Framework.luau       # pattern de services (Init / Start)
    │   │   ├── Signal.luau
    │   │   ├── Net.luau             # remotes typés + rate limit
    │   │   └── Packages/            # (Phase 1) ProfileStore vendoré
    │   └── Remotes/                 # *.model.json → RemoteEvent / RemoteFunction
    ├── ServerScriptService/
    │   ├── init.server.luau         # bootstrapper serveur
    │   └── Services/
    │       └── PlotService.luau
    └── StarterPlayer/StarterPlayerScripts/
        ├── init.client.luau         # bootstrapper client
        └── Controllers/
            └── UIController.luau
```

Les services et contrôleurs restants (`DataService`, `BloomService`,
`EconomyService`, `PhaseService`, `MutationService`, `EchoService`,
`ConstellationService`, `CrystalService`, `AdminService`,
`PlacementController`, `PhaseVisualsController`,
`EchoNotificationController`, `CrystalController`) arrivent aux phases
correspondantes. Le framework les découvre automatiquement : il suffit de déposer
le `ModuleScript` dans `Services/` ou `Controllers/`, aucun fichier de
registration à éditer.

## 7. Note Rojo : pourquoi le mapping n'est pas littéral

Un `init.server.luau` **transforme son dossier parent en `Script`**. Si
`src/ServerScriptService/` était mappé directement sur le service
`ServerScriptService` via `$path`, Rojo tenterait de changer la classe d'un
service — ce qui échoue. Même problème côté `StarterPlayerScripts`.

De plus, un service avec `$path` mais **sans `$className`** est reconstruit en
`Folder` par `rojo build` (rojo-rbx/rojo#331).

D'où le mapping retenu :

```json
"ServerScriptService": {
  "$className": "ServerScriptService",
  "Aetherbloom": { "$path": "src/ServerScriptService" }
}
```

L'arborescence **sur disque reste exactement celle prévue** ; en jeu, le
bootstrapper apparaît comme `ServerScriptService.Aetherbloom` (un `Script`) avec
`Services` comme enfant, et `StarterPlayerScripts.Aetherbloom` (un
`LocalScript`) avec `Controllers` comme enfant.

Corollaire : le bootstrapper accède à ses modules par `script.Services` /
`script.Controllers`, pas par `script.Parent`.

## 8. Limites moteur vérifiées (2026-08-02)

À **revérifier avant chaque livraison** : ces quotas évoluent.

### MessagingService

| Métrique | Limite |
| --- | --- |
| Taille d'un message | 1 KB (enveloppe comprise) |
| Souscriptions par serveur | 20 + 8 × joueurs |
| Messages envoyés / serveur / min | 600 + 240 × joueurs |
| Messages reçus / topic / min | 40 + 80 × serveurs |

Aetherbloom utilise **un seul topic** et publie uniquement sur des événements
rares : on reste de plusieurs ordres de grandeur sous ces plafonds.

### DataStore

| Métrique | Limite |
| --- | --- |
| Valeur par clé | 4 194 304 caractères |
| Nom de clé / scope / datastore | 50 caractères |
| Lectures / serveur / min | 60 + 40 × joueurs |
| Écritures / serveur / min | 60 + 40 × joueurs |
| Débit par clé (60 s) | 25 MB en lecture, 4 MB en écriture |

`Config.Data.SnapshotSoftLimitBytes` (200 KB) est le plafond que l'on s'impose
pour un snapshot, très loin de la limite dure.

## 9. Sécurité

- Tous les remotes serveur passent par `Net`, qui applique un **token bucket par
  joueur et par remote** (`Config.Net.RateLimits`, défaut
  `Config.Net.DefaultRateLimit`). Le refill est continu, pas par fenêtre : une
  rafale juste après un changement de fenêtre ne peut pas doubler l'allocation.
- Les buckets sont purgés à la déconnexion du joueur.
- `Config` est **deep-frozen** au chargement : un service ne peut pas
  rééquilibrer le jeu par accident à l'exécution.
