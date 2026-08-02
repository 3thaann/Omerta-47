--!strict
--[[
	Config — every tunable value in Aetherbloom lives here and nowhere else.

	Ownership split (see docs/ARCHITECTURE.md):
	  * Config.luau owns the numbers AND the id -> display metadata.
	  * BloomCatalog / Personalities / Mutations (Phase 1+) are the typed read
	    API over this data: weighted rolls, ordered lists, serialisation tables.

	Engine limits referenced below were verified against the Roblox docs on
	2026-08-02. Re-check before shipping, they move:
	  * MessagingService: 1 KB per message, 20 + 8*players subscriptions per
	    server, 600 + 240*players messages sent per server per minute,
	    40 + 80*servers messages received per topic per minute.
	  * DataStore: 4,194,304 characters per key, 50 character key/scope/name,
	    60 + 40*players read and write requests per minute per server.
]]

local Types = require(script.Parent.Types)

export type RateLimit = {
	requests: number,
	windowSeconds: number,
}

local PHASE_DURATION_SECONDS: number = 20 * 60
local PHASE_ORDER: { Types.PhaseId } = { "Dawn", "Day", "Dusk", "Night", "Aurora" }

local Config = {
	-- Prefix for every server/client log line, so console filtering works.
	LogPrefix = "[Aetherbloom]",

	-- ========================================================================
	-- Elements
	-- ========================================================================
	Elements = {
		Solar = {
			id = "Solar" :: Types.ElementId,
			displayName = "Solaire",
			icon = "☀️",
			color = Color3.fromRGB(255, 186, 74),
			serialIndex = 1,
		},
		Lunar = {
			id = "Lunar" :: Types.ElementId,
			displayName = "Lunaire",
			icon = "🌙",
			color = Color3.fromRGB(176, 196, 255),
			serialIndex = 2,
		},
		Stellar = {
			id = "Stellar" :: Types.ElementId,
			displayName = "Stellaire",
			icon = "✦",
			color = Color3.fromRGB(255, 245, 200),
			serialIndex = 3,
		},
		Nebula = {
			id = "Nebula" :: Types.ElementId,
			displayName = "Nébuleuse",
			icon = "☁️",
			color = Color3.fromRGB(214, 140, 255),
			serialIndex = 4,
		},
		Void = {
			id = "Void" :: Types.ElementId,
			displayName = "Void",
			icon = "🕳️",
			color = Color3.fromRGB(78, 62, 120),
			serialIndex = 5,
		},
		Crystal = {
			id = "Crystal" :: Types.ElementId,
			displayName = "Cristal",
			icon = "💎",
			color = Color3.fromRGB(140, 245, 233),
			serialIndex = 6,
		},
	} :: { [string]: Types.ElementDefinition },

	ElementOrder = { "Solar", "Lunar", "Stellar", "Nebula", "Void", "Crystal" } :: { Types.ElementId },

	-- ========================================================================
	-- Rarities (GAME_DESIGN 5.3)
	-- ========================================================================
	Rarities = {
		Common = {
			id = "Common" :: Types.RarityId,
			displayName = "Commun",
			weight = 1000,
			valueMultiplier = 1,
			growthDurationMultiplier = 1,
			triggersEcho = false,
			color = Color3.fromRGB(198, 205, 214),
			serialIndex = 1,
		},
		Rare = {
			id = "Rare" :: Types.RarityId,
			displayName = "Rare",
			weight = 300,
			valueMultiplier = 2,
			growthDurationMultiplier = 1.2,
			triggersEcho = false,
			color = Color3.fromRGB(88, 168, 255),
			serialIndex = 2,
		},
		Epic = {
			id = "Epic" :: Types.RarityId,
			displayName = "Épique",
			weight = 80,
			valueMultiplier = 5,
			growthDurationMultiplier = 1.5,
			triggersEcho = false,
			color = Color3.fromRGB(178, 102, 255),
			serialIndex = 3,
		},
		Legendary = {
			id = "Legendary" :: Types.RarityId,
			displayName = "Légendaire",
			weight = 18,
			valueMultiplier = 15,
			growthDurationMultiplier = 2,
			triggersEcho = false,
			color = Color3.fromRGB(255, 176, 46),
			serialIndex = 4,
		},
		Mythic = {
			id = "Mythic" :: Types.RarityId,
			displayName = "Mythique",
			weight = 1.8,
			valueMultiplier = 60,
			growthDurationMultiplier = 2.5,
			triggersEcho = true,
			color = Color3.fromRGB(255, 88, 122),
			serialIndex = 5,
		},
		Celestial = {
			id = "Celestial" :: Types.RarityId,
			displayName = "Céleste",
			weight = 0.2,
			valueMultiplier = 250,
			growthDurationMultiplier = 3,
			triggersEcho = true,
			color = Color3.fromRGB(255, 255, 255),
			serialIndex = 6,
		},
	} :: { [string]: Types.RarityDefinition },

	RarityOrder = {
		"Common",
		"Rare",
		"Epic",
		"Legendary",
		"Mythic",
		"Celestial",
	} :: { Types.RarityId },

	-- ========================================================================
	-- Personalities (GAME_DESIGN 5.4)
	-- ========================================================================
	Personalities = {
		Curious = {
			id = "Curious" :: Types.PersonalityId,
			displayName = "Curieux",
			description = "Fouine partout : +5 % de chance de mutation.",
			weight = 20,
			mutationChanceMultiplier = 1.05,
			productionMultiplier = 1,
			storageMultiplier = 1,
			growthMultiplier = 1,
			neighbourBonusPerNeighbour = 0,
			neighbourDrain = 0,
			serialIndex = 1,
		},
		Lazy = {
			id = "Lazy" :: Types.PersonalityId,
			displayName = "Paresseux",
			description = "Produit lentement, mais stocke trois fois plus. Idéal hors ligne.",
			weight = 20,
			mutationChanceMultiplier = 1,
			productionMultiplier = 0.6,
			storageMultiplier = 3,
			growthMultiplier = 1,
			neighbourBonusPerNeighbour = 0,
			neighbourDrain = 0,
			serialIndex = 2,
		},
		Social = {
			id = "Social" :: Types.PersonalityId,
			displayName = "Sociable",
			description = "+10 % de production par voisin proche.",
			weight = 20,
			mutationChanceMultiplier = 1,
			productionMultiplier = 1,
			storageMultiplier = 1,
			growthMultiplier = 1,
			neighbourBonusPerNeighbour = 0.1,
			neighbourDrain = 0,
			serialIndex = 3,
		},
		Aggressive = {
			id = "Aggressive" :: Types.PersonalityId,
			displayName = "Agressif",
			description = "+30 % de valeur, mais vole l'énergie de ses voisins.",
			weight = 20,
			mutationChanceMultiplier = 1,
			productionMultiplier = 1.3,
			storageMultiplier = 1,
			growthMultiplier = 1,
			neighbourBonusPerNeighbour = 0,
			neighbourDrain = 0.1,
			serialIndex = 4,
		},
		Wise = {
			id = "Wise" :: Types.PersonalityId,
			displayName = "Sage",
			description = "Pousse 20 % plus vite.",
			weight = 20,
			mutationChanceMultiplier = 1,
			productionMultiplier = 1,
			storageMultiplier = 1,
			growthMultiplier = 1.2,
			neighbourBonusPerNeighbour = 0,
			neighbourDrain = 0,
			serialIndex = 5,
		},
	} :: { [string]: Types.PersonalityDefinition },

	PersonalityOrder = {
		"Curious",
		"Lazy",
		"Social",
		"Aggressive",
		"Wise",
	} :: { Types.PersonalityId },

	Personality = {
		-- Radius used by Social / Aggressive to find neighbours, in studs.
		NeighbourRadius = 12,
		-- Hard cap so a dense cluster cannot run away.
		MaxNeighboursCounted = 6,
	},

	-- ========================================================================
	-- Mutations (GAME_DESIGN 5.5)
	-- ========================================================================
	Mutations = {
		Golden = {
			id = "Golden" :: Types.MutationId,
			displayName = "Doré",
			weight = 60,
			valueMultiplier = 2,
			eclipseOnly = false,
			triggersEcho = false,
			color = Color3.fromRGB(255, 204, 77),
			serialIndex = 1,
		},
		Frosted = {
			id = "Frosted" :: Types.MutationId,
			displayName = "Givré",
			weight = 22,
			valueMultiplier = 3,
			eclipseOnly = false,
			triggersEcho = false,
			color = Color3.fromRGB(170, 226, 255),
			serialIndex = 2,
		},
		Shimmering = {
			id = "Shimmering" :: Types.MutationId,
			displayName = "Chatoyant",
			weight = 18,
			valueMultiplier = 1.5,
			eclipseOnly = false,
			triggersEcho = false,
			color = Color3.fromRGB(233, 200, 255),
			serialIndex = 3,
		},
		Echoing = {
			id = "Echoing" :: Types.MutationId,
			displayName = "Échoïque",
			-- Rolled at an absolute chance (Mutation.EchoingChance), not through
			-- the weighted table. Weight is 0 so it can never be picked twice.
			weight = 0,
			valueMultiplier = 2,
			eclipseOnly = false,
			triggersEcho = true,
			color = Color3.fromRGB(120, 255, 214),
			serialIndex = 4,
		},
		Prismatic = {
			id = "Prismatic" :: Types.MutationId,
			displayName = "Prismatique",
			weight = 6,
			valueMultiplier = 20,
			eclipseOnly = true,
			triggersEcho = false,
			color = Color3.fromRGB(255, 138, 216),
			serialIndex = 5,
		},
		Voidtouched = {
			id = "Voidtouched" :: Types.MutationId,
			displayName = "Vide-touchée",
			weight = 9,
			valueMultiplier = 15,
			eclipseOnly = true,
			triggersEcho = false,
			color = Color3.fromRGB(96, 62, 158),
			serialIndex = 6,
		},
	} :: { [string]: Types.MutationDefinition },

	MutationOrder = {
		"Golden",
		"Frosted",
		"Shimmering",
		"Echoing",
		"Prismatic",
		"Voidtouched",
	} :: { Types.MutationId },

	Mutation = {
		-- Base chance of rolling *any* mutation, before the stacking chain.
		BaseChance = 0.05,
		-- Echoing is specified as a flat 0.1 %, rolled independently of the
		-- weighted table and independently of the stacking chain.
		EchoingChance = 0.001,
		MaxMutationsPerBloom = 3,
	},

	-- ========================================================================
	-- Real-time cycle (GAME_DESIGN 5.6)
	-- ========================================================================
	Cycle = {
		PhaseDurationSeconds = PHASE_DURATION_SECONDS,
		PhaseOrder = PHASE_ORDER,
		CycleLengthSeconds = PHASE_DURATION_SECONDS * #PHASE_ORDER,
		-- How often PhaseService re-derives the phase from os.time().
		PollIntervalSeconds = 1,
	},

	Phases = {
		Dawn = {
			id = "Dawn" :: Types.PhaseId,
			displayName = "Aube",
			icon = "🌅",
			growthMultiplier = 1.5,
			productionMultiplier = 1,
			mutationMultiplier = 1,
			clockTime = 6.5,
			ambientColor = Color3.fromRGB(96, 82, 96),
			outdoorAmbientColor = Color3.fromRGB(154, 122, 122),
			skyColor = Color3.fromRGB(255, 178, 140),
			brightness = 2,
			serialIndex = 1,
		},
		Day = {
			id = "Day" :: Types.PhaseId,
			displayName = "Jour",
			icon = "☀️",
			growthMultiplier = 1,
			productionMultiplier = 1.5,
			mutationMultiplier = 1,
			clockTime = 13,
			ambientColor = Color3.fromRGB(120, 120, 130),
			outdoorAmbientColor = Color3.fromRGB(178, 178, 188),
			skyColor = Color3.fromRGB(150, 200, 255),
			brightness = 3,
			serialIndex = 2,
		},
		Dusk = {
			id = "Dusk" :: Types.PhaseId,
			displayName = "Crépuscule",
			icon = "🌆",
			growthMultiplier = 1,
			productionMultiplier = 1,
			mutationMultiplier = 1.5,
			clockTime = 17.75,
			ambientColor = Color3.fromRGB(92, 70, 88),
			outdoorAmbientColor = Color3.fromRGB(160, 104, 96),
			skyColor = Color3.fromRGB(255, 132, 96),
			brightness = 1.8,
			serialIndex = 3,
		},
		Night = {
			id = "Night" :: Types.PhaseId,
			displayName = "Nuit",
			icon = "🌙",
			growthMultiplier = 1,
			productionMultiplier = 0.5,
			mutationMultiplier = 2,
			clockTime = 0,
			ambientColor = Color3.fromRGB(38, 40, 62),
			outdoorAmbientColor = Color3.fromRGB(52, 56, 88),
			skyColor = Color3.fromRGB(24, 28, 56),
			brightness = 0.8,
			serialIndex = 4,
		},
		Aurora = {
			id = "Aurora" :: Types.PhaseId,
			displayName = "Aurore",
			icon = "🌌",
			-- "+20 % global" is read as growth and production; the mutation
			-- figure stays at the specified x1.8 rather than 1.8 * 1.2.
			growthMultiplier = 1.2,
			productionMultiplier = 1.2,
			mutationMultiplier = 1.8,
			clockTime = 4,
			ambientColor = Color3.fromRGB(52, 72, 84),
			outdoorAmbientColor = Color3.fromRGB(74, 122, 132),
			skyColor = Color3.fromRGB(80, 220, 200),
			brightness = 1.4,
			serialIndex = 5,
		},
	} :: { [string]: Types.PhaseDefinition },

	Eclipse = {
		ChancePerCycle = 0.08,
		DurationSeconds = 5 * 60,
		MutationMultiplier = 10,
		-- Every server derives the eclipse from Random.new(Seed + cycleNumber),
		-- so all servers agree without any messaging. Set Synchronised = false
		-- to fall back to a per-server local eclipse instead.
		Seed = 20260802,
		Synchronised = true,
		DisplayName = "Éclipse",
		Icon = "🌑",
		ClockTime = 9,
		AmbientColor = Color3.fromRGB(26, 18, 34),
		OutdoorAmbientColor = Color3.fromRGB(40, 26, 52),
		SkyColor = Color3.fromRGB(40, 12, 48),
		Brightness = 0.4,
	},

	-- ========================================================================
	-- Echo Network (GAME_DESIGN 5.7, ARCHITECTURE 3.A)
	-- ========================================================================
	Echo = {
		Topic = "EchoNetwork",
		DurationSeconds = 60,
		-- Fixed multipliers while at least one echo is active. Concurrent echoes
		-- renew the window, they never stack.
		MutationMultiplier = 3,
		ValueMultiplier = 1.5,
		TriggerReward = 50,
		-- Engine hard limit is 1 KB for the whole envelope; stay well under.
		MaxPayloadBytes = 800,
		-- Local guard so a burst of mythics cannot approach the publish quota.
		PublishCooldownSeconds = 2,
		CleanupIntervalSeconds = 5,
		MaxActiveEchoes = 16,
		-- Clock skew tolerance when validating a payload timestamp.
		MaxPayloadAgeSeconds = 120,
	},

	-- ========================================================================
	-- Constellations (GAME_DESIGN 5.8, ARCHITECTURE 3.B)
	-- ========================================================================
	Constellations = {
		Triplet = {
			id = "Triplet" :: Types.ConstellationId,
			displayName = "Triplet",
			minBlooms = 3,
			productionMultiplier = 1.5,
			growthMultiplier = 1,
			mutationMultiplier = 1,
			echoRewardMultiplier = 1,
		},
		Quartet = {
			id = "Quartet" :: Types.ConstellationId,
			displayName = "Quatuor",
			minBlooms = 4,
			productionMultiplier = 1.25,
			growthMultiplier = 1.25,
			mutationMultiplier = 1,
			echoRewardMultiplier = 1,
		},
		Pentagram = {
			id = "Pentagram" :: Types.ConstellationId,
			displayName = "Pentagramme",
			minBlooms = 5,
			productionMultiplier = 1,
			growthMultiplier = 1,
			mutationMultiplier = 1.1,
			echoRewardMultiplier = 1,
		},
		Spiral = {
			id = "Spiral" :: Types.ConstellationId,
			displayName = "Spirale",
			minBlooms = 7,
			productionMultiplier = 1,
			growthMultiplier = 1,
			mutationMultiplier = 1,
			echoRewardMultiplier = 2,
		},
	} :: { [string]: Types.ConstellationDefinition },

	ConstellationDetection = {
		-- All distances in studs, all tolerances relative unless stated.
		TripletRadius = 14,
		QuartetRadius = 16,
		PentagramMinRadius = 6,
		PentagramMaxRadius = 32,
		PentagramRadiusTolerance = 0.22,
		PentagramAngleToleranceDegrees = 14,
		SpiralMinRadiusStep = 0.5,
		SpiralStepTolerance = 0.4,
		SpiralMinTotalGrowth = 4,
		-- Detection is debounced: it runs at most once per this interval per
		-- plot, and only after a placement or a removal.
		DebounceSeconds = 0.5,
		-- Upper bound on the blooms fed to the O(n^3)-ish pattern search.
		MaxBloomsConsidered = 80,
	},

	-- ========================================================================
	-- Plots
	-- ========================================================================
	Plot = {
		FolderName = "Plots",
		-- Plantable surface, in studs (X by Z).
		SurfaceSize = Vector2.new(64, 64),
		SurfaceThickness = 2,
		-- Free placement, snapped to a fine grid purely for tidiness.
		GridSnap = 1,
		EdgeMargin = 3,
		MinBloomSpacing = 3,
		MaxBloomsPerPlot = 60,
		-- Layout of the floating galaxies in the sky.
		Spacing = 220,
		Columns = 8,
		Height = 512,
		MaxPlots = 32,
		WallHeight = 14,
		-- Server side validation: how far the player may be from a placement.
		PlacementMaxDistance = 80,
	},

	-- ========================================================================
	-- Growth and production
	-- ========================================================================
	Growth = {
		-- Seconds for a Common bloom to go from 0 to 1, before any multiplier.
		BaseDurationSeconds = 300,
		TickIntervalSeconds = 5,
	},

	Production = {
		-- Crystals per second at maturity for a Common bloom with no bonuses.
		BaseValuePerSecond = 0.5,
		TickIntervalSeconds = 5,
		BaseStorageCapacity = 100,
		-- Blooms are ticked in batches so a full server never runs a tight loop.
		MaxBloomsPerBatch = 200,
	},

	-- ========================================================================
	-- Economy
	-- ========================================================================
	Economy = {
		StartingCrystals = 100,
		StartingSeeds = 5,
		CurrencyName = "Cristaux",
		CurrencyIcon = "💠",
	},

	-- ========================================================================
	-- Persistence
	-- ========================================================================
	Data = {
		ProfileStoreName = "PlayerProfiles_v1",
		SnapshotStoreName = "GalaxySnapshots_v1",
		ProfileKeyPrefix = "Player_",
		SchemaVersion = 1,
		AutosaveIntervalSeconds = 120,
		MaxRetries = 4,
		RetryBaseDelaySeconds = 1,
		-- A session lock older than this is considered abandoned (server crash).
		SessionLockStaleSeconds = 1800,
		LoadTimeoutSeconds = 30,
		MaxFreeSnapshots = 3,
		-- Engine limit is 4,194,304 characters per key. Stay far below.
		SnapshotSoftLimitBytes = 200 * 1024,
	},

	-- ========================================================================
	-- Networking
	-- ========================================================================
	Net = {
		RemoteFolderName = "Remotes",
		RemoteWaitTimeout = 20,
		RetryIntervalSeconds = 0.5,
		DefaultRateLimit = { requests = 20, windowSeconds = 5 } :: RateLimit,
		RateLimits = {
			GetPlotInfo = { requests = 6, windowSeconds = 5 },
		} :: { [string]: RateLimit? },
	},

	-- ========================================================================
	-- Visuals
	-- ========================================================================
	Visuals = {
		PlotSurfaceColor = Color3.fromRGB(38, 34, 66),
		PlotRimColor = Color3.fromRGB(120, 96, 220),
		PlotLabelColor = Color3.fromRGB(226, 220, 255),
	},

	-- ========================================================================
	-- Admin / debug
	-- ========================================================================
	Debug = {
		-- Studio always grants admin. In a live game only these ids do.
		AdminUserIds = {} :: { number },
		AdminChatPrefix = "/ab",
		VerboseLogging = true,
	},
}

--[[
	table.freeze is shallow, so freeze the whole tree: a service accidentally
	writing to Config would otherwise silently rebalance the game at runtime.
]]
local function deepFreeze(node: { [any]: any })
	for _, child in pairs(node) do
		if type(child) == "table" then
			deepFreeze(child)
		end
	end
	table.freeze(node)
end

deepFreeze(Config :: any)

return Config
