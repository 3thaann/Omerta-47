--!strict
--[[
	Types — the single source of truth for every shared domain type.

	Rule of the project: types are written first, every other module conforms to
	them. Nothing here holds values; balance numbers live in Config.luau.

	Naming: identifiers are English. Player facing strings (displayName, ...) are
	French and live in Config.luau.
]]

-- ============================================================================
-- Identifiers
-- ============================================================================

export type ElementId = "Solar" | "Lunar" | "Stellar" | "Nebula" | "Void" | "Crystal"

export type RarityId = "Common" | "Rare" | "Epic" | "Legendary" | "Mythic" | "Celestial"

export type PersonalityId = "Curious" | "Lazy" | "Social" | "Aggressive" | "Wise"

export type MutationId = "Golden" | "Frosted" | "Shimmering" | "Echoing" | "Prismatic" | "Voidtouched"

export type PhaseId = "Dawn" | "Day" | "Dusk" | "Night" | "Aurora"

export type ConstellationId = "Triplet" | "Quartet" | "Pentagram" | "Spiral"

export type EchoKind = "MythicDrop" | "CelestialDrop" | "EchoingHarvest"

export type BloomId = string
export type SnapshotId = string

-- ============================================================================
-- Catalog definitions (values supplied by Config, read through the catalogs)
-- ============================================================================

export type ElementDefinition = {
	id: ElementId,
	displayName: string,
	icon: string,
	color: Color3,
	serialIndex: number,
}

export type RarityDefinition = {
	id: RarityId,
	displayName: string,
	weight: number,
	valueMultiplier: number,
	growthDurationMultiplier: number,
	triggersEcho: boolean,
	color: Color3,
	serialIndex: number,
}

export type PersonalityDefinition = {
	id: PersonalityId,
	displayName: string,
	description: string,
	weight: number,
	-- Multipliers are applied in the stacking order documented in GAME_DESIGN 5.6.
	mutationChanceMultiplier: number,
	productionMultiplier: number,
	storageMultiplier: number,
	growthMultiplier: number,
	-- Social: production bonus granted per nearby neighbour.
	neighbourBonusPerNeighbour: number,
	-- Aggressive: fraction of production drained from each nearby neighbour.
	neighbourDrain: number,
	serialIndex: number,
}

export type MutationDefinition = {
	id: MutationId,
	displayName: string,
	-- Relative weight inside the mutation table. Ignored when rolled absolutely.
	weight: number,
	valueMultiplier: number,
	eclipseOnly: boolean,
	triggersEcho: boolean,
	color: Color3,
	serialIndex: number,
}

export type PhaseDefinition = {
	id: PhaseId,
	displayName: string,
	icon: string,
	growthMultiplier: number,
	productionMultiplier: number,
	mutationMultiplier: number,
	-- Lighting targets, consumed by PhaseVisualsController (Phase 2).
	clockTime: number,
	ambientColor: Color3,
	outdoorAmbientColor: Color3,
	skyColor: Color3,
	brightness: number,
	serialIndex: number,
}

export type ConstellationDefinition = {
	id: ConstellationId,
	displayName: string,
	minBlooms: number,
	productionMultiplier: number,
	growthMultiplier: number,
	mutationMultiplier: number,
	echoRewardMultiplier: number,
}

-- ============================================================================
-- Blooms
-- ============================================================================

export type Bloom = {
	id: BloomId,
	element: ElementId,
	rarity: RarityId,
	personality: PersonalityId,
	mutations: { MutationId },
	-- Growth progress, 0 (just planted) to 1 (mature, producing).
	growth: number,
	-- Position relative to the plot origin, in studs. Never a world position:
	-- plots are recycled between players, so only local space is persisted.
	position: Vector3,
	plantedAt: number,
	lastTickAt: number,
	-- Crystals produced but not yet harvested, capped by storage capacity.
	storedValue: number,
}

--[[
	Compact on-disk form. Single letter keys and integer indexes keep both the
	profile and the snapshot payloads far below the DataStore size limit.
]]
export type SerializedBloom = {
	i: BloomId,
	e: number, -- element serialIndex
	r: number, -- rarity serialIndex
	p: number, -- personality serialIndex
	m: { number }, -- mutation serialIndexes
	g: number, -- growth
	x: number,
	y: number,
	z: number,
	t: number, -- plantedAt
	v: number, -- storedValue
}

-- ============================================================================
-- Player profile
-- ============================================================================

export type PlayerStats = {
	bloomsPlanted: number,
	bloomsHarvested: number,
	crystalsEarned: number,
	echoesTriggered: number,
	mutationsRolled: number,
}

export type SnapshotMeta = {
	id: SnapshotId,
	label: string,
	capturedAt: number,
	bloomCount: number,
}

export type SnapshotPayload = {
	version: number,
	capturedAt: number,
	label: string,
	blooms: { SerializedBloom },
}

--[[ Runtime profile. Positions are Vector3, ids are strings. ]]
export type PlayerData = {
	schemaVersion: number,
	crystals: number,
	blooms: { Bloom },
	seeds: { [string]: number }, -- ElementId -> count
	snapshots: { SnapshotMeta },
	stats: PlayerStats,
	firstJoinAt: number,
	lastSeenAt: number,
	playTime: number,
}

--[[ On-disk profile. DataService converts to and from PlayerData. ]]
export type SerializedPlayerData = {
	schemaVersion: number,
	crystals: number,
	blooms: { SerializedBloom },
	seeds: { [string]: number },
	snapshots: { SnapshotMeta },
	stats: PlayerStats,
	firstJoinAt: number,
	lastSeenAt: number,
	playTime: number,
}

-- ============================================================================
-- Plots
-- ============================================================================

export type Plot = {
	index: number,
	model: Model,
	surface: BasePart,
	spawn: SpawnLocation,
	bloomFolder: Folder,
	label: TextLabel,
	-- World CFrame of the centre of the plantable surface. Bloom positions are
	-- expressed relative to this.
	origin: CFrame,
	surfaceSize: Vector2,
	owner: Player?,
	assignedAt: number?,
}

--[[ Trimmed view of a Plot, safe to replicate to the owning client. ]]
export type PlotInfo = {
	index: number,
	origin: CFrame,
	surfaceSize: Vector2,
	maxBlooms: number,
}

-- ============================================================================
-- Time cycle
-- ============================================================================

export type PhaseState = {
	phaseId: PhaseId,
	phaseIndex: number,
	cycleNumber: number,
	phaseStartsAt: number,
	phaseEndsAt: number,
	eclipseActive: boolean,
	eclipseStartsAt: number?,
	eclipseEndsAt: number?,
}

-- ============================================================================
-- Echo Network
-- ============================================================================

--[[
	Wire payload published on the MessagingService topic. Keep it minimal: the
	hard engine limit is 1 KB for the whole message envelope.
]]
export type EchoPayload = {
	origin: string, -- game.JobId of the publishing server
	playerId: number,
	playerName: string,
	echoKind: EchoKind,
	ts: number,
}

export type ActiveEcho = {
	playerId: number,
	playerName: string,
	echoKind: EchoKind,
	receivedAt: number,
	expiresAt: number,
	-- True when this server is the one that triggered the echo. Used to skip
	-- double-application when MessagingService echoes our own message back.
	isLocal: boolean,
}

-- ============================================================================
-- Constellations
-- ============================================================================

export type Constellation = {
	id: ConstellationId,
	bloomIds: { BloomId },
	centroid: Vector3,
	radius: number,
}

export type ConstellationBonuses = {
	production: number,
	growth: number,
	mutation: number,
	echoReward: number,
}

-- ============================================================================
-- Stacking breakdowns
-- ============================================================================

--[[
	Returned by the single centralised mutation-chance and production-value
	functions so the admin overlay can show exactly where a number came from.
]]
export type MutationChanceBreakdown = {
	base: number,
	phase: number,
	echo: number,
	personality: number,
	constellation: number,
	eclipse: number,
	final: number, -- clamped to [0, 1]
}

export type ProductionBreakdown = {
	base: number,
	phase: number,
	echo: number,
	mutations: number,
	personality: number,
	constellation: number,
	drain: number,
	final: number,
}

-- ============================================================================
-- Framework
-- ============================================================================

--[[
	Shape every service and controller conforms to. Init wires references and
	must not yield or start runtime work; Start begins runtime work and may
	yield (it runs in its own thread).
]]
export type LifecycleModule = {
	Name: string,
	Init: ((self: any) -> ())?,
	Start: ((self: any) -> ())?,
}

return table.freeze({})
