# Aetherbloom

Jeu Roblox de culture de « galaxie flottante » : des créatures-plantes (**Blooms**)
poussent sur votre plot, avec cycle temps réel, personnalités, mutations,
constellations émergentes, snapshots, et un **Echo Network cross-serveur**.

Luau `--!strict`, autorité serveur totale, synchronisé sur disque via Rojo.

- Design de référence : [`docs/GAME_DESIGN.md`](docs/GAME_DESIGN.md)
- Architecture et contraintes techniques : [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)

## État

| Phase | Contenu | Statut |
| --- | --- | --- |
| 0 | Fondations : toolchain, framework, types, config, `PlotService` | ✅ |
| 1 | Blooms, placement, économie, persistance | à venir |
| 2 | Cycle temps réel + Éclipse | à venir |
| 3 | Mutations | à venir |
| 4 | Echo Network cross-serveur | à venir |
| 5 | Constellations | à venir |
| 6 | Cristaux de mémoire (snapshots) | à venir |
| 7 | Polish et sécurité | à venir |

## Prérequis

1. **Rokit** — gestionnaire de toolchain.
   Installation : <https://github.com/rojo-rbx/rokit#installation>
2. **Plugin Rojo pour Studio** — installable depuis Studio (`Plugins` →
   `Manage Plugins` → chercher « Rojo »), ou depuis
   <https://create.roblox.com/store/asset/13916111004/Rojo>.
   La version du plugin doit correspondre à la version majeure de la CLI (7.x).
3. **Roblox Studio**.

Optionnel mais fortement recommandé : **luau-lsp** dans votre éditeur, alimenté
par le sourcemap (voir plus bas). Sans lui, `require(ReplicatedStorage.Shared.Config)`
n'est pas typé et le mode strict ne vous sert quasiment à rien pendant l'écriture.

## Démarrage

```bash
cd aetherbloom

# Installe rojo, stylua et selene aux versions épinglées dans rokit.toml
rokit install

# Sert le projet — laisser tourner
rojo serve
```

Puis dans Studio :

1. Ouvrez (ou créez) une place vide.
2. Onglet **Plugins** → **Rojo** → **Connect** (adresse par défaut
   `localhost:34872`).
3. Les dossiers `ReplicatedStorage.Shared`, `ReplicatedStorage.Remotes`,
   `ServerScriptService.Aetherbloom` et
   `StarterPlayer.StarterPlayerScripts.Aetherbloom` apparaissent.
4. **Play** (F5).

### Sourcemap pour l'autocomplétion et le typage

Dans un second terminal, à garder ouvert pendant le développement :

```bash
rojo sourcemap default.project.json --output sourcemap.json --watch
```

`sourcemap.json` est ignoré par git.

## ⚠️ Réglages Studio obligatoires

**Game Settings → Security → Enable Studio Access to API Services = ON.**

Sans cela, `DataStoreService` et `MessagingService` échouent en test Studio :
la persistance (Phase 1) et l'Echo Network (Phase 4) ne fonctionneront pas.
Ce réglage nécessite que la place soit **publiée** au moins une fois
(`File` → `Publish to Roblox`).

### Tester le cross-serveur (Echo Network, Phase 4)

Le vrai cross-serveur **n'existe pas en Studio** : une session de test = une
seule instance. Deux façons de travailler :

- **En développement** — `AdminService` (Phase 4) expose une commande qui simule
  localement la réception d'un écho.
- **Pour de vrai** — publier le jeu et ouvrir **plusieurs serveurs live**
  simultanément.

## Qualité

```bash
# Formatage
stylua src

# Vérification de formatage (CI)
stylua --check src

# Lint
selene src
```

Au premier lancement, `selene` génère `roblox.yml` (la bibliothèque standard
Roblox). Le fichier est ignoré par git ; regénérez-le avec
`selene generate-roblox-std` si besoin.

Le typage strict est vérifié par votre éditeur via luau-lsp (voir sourcemap
ci-dessus) et par Studio lui-même (`Script Analysis`).

## Conventions

- **Code en anglais** : identifiants, commentaires, logs.
- **Texte joueur en français** : UI, noms de Blooms, personnalités, messages.
- `--!strict` en tête de chaque fichier Luau.
- **Aucune valeur magique hors `src/ReplicatedStorage/Shared/Config.luau`.**
- Tout est autoritaire serveur. Le client demande et affiche, rien de plus.

## Ajouter un service ou un contrôleur

Déposez un `ModuleScript` dans `src/ServerScriptService/Services/` ou
`src/StarterPlayer/StarterPlayerScripts/Controllers/` qui retourne :

```lua
--!strict
local MyService = {
	Name = "MyService",
}

function MyService:Init(): ()
	-- Câblage de références uniquement. Ne pas yield.
end

function MyService:Start(): ()
	-- Démarrage runtime. Peut yield.
end

return MyService
```

Le framework le découvre tout seul — aucun fichier de registration à éditer.
Voir [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) §2.

## Ajouter un remote

1. Créez `src/ReplicatedStorage/Remotes/MonRemote.model.json` :
   `{ "ClassName": "RemoteEvent" }` (ou `"RemoteFunction"`).
2. Ajoutez le nom dans `Net.Event` ou `Net.Function` (`Shared/Net.luau`).
3. Si besoin, ajoutez une entrée dans `Config.Net.RateLimits`.

Les remotes sont déclarés sur disque et créés par Rojo : le client n'a jamais à
attendre que le serveur les crée.
