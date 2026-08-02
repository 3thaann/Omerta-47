--!strict
--[[
	PlotService — owns the floating galaxies (plots) and their assignment.

	One plot per player, handed out on join and recycled on leave. Plots are
	built from code rather than from Studio assets so that nothing in the place
	file has to exist for the game to run: everything lives on disk.

	Bloom positions are stored relative to Plot.origin, never in world space,
	precisely because plots are recycled between players.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Signal = require(ReplicatedStorage.Shared.Signal)
local Types = require(ReplicatedStorage.Shared.Types)

local plotAssignedSignal: Signal.Signal<Player, Types.Plot> = Signal.new()
local plotReleasedSignal: Signal.Signal<Player, Types.Plot> = Signal.new()

local PlotService = {
	Name = "PlotService",
	-- Fired after a plot is bound to a player, before the character loads.
	PlotAssigned = plotAssignedSignal,
	-- Fired after a plot is unbound and cleared.
	PlotReleased = plotReleasedSignal,
}

local plotsFolder: Folder = nil :: any
local allPlots: { Types.Plot } = {}
local plotByPlayer: { [Player]: Types.Plot } = {}
local freePlots: { Types.Plot } = {}

-- ============================================================================
-- Plot construction
-- ============================================================================

local function createWall(parent: Model, size: Vector3, position: Vector3): ()
	local wall = Instance.new("Part")
	wall.Name = "Wall"
	wall.Size = size
	wall.Position = position
	wall.Anchored = true
	wall.CanCollide = true
	wall.CanQuery = false
	wall.CanTouch = false
	wall.Transparency = 1
	wall.Parent = parent
end

local function createPlot(index: number): Types.Plot
	local plotConfig = Config.Plot
	local column = (index - 1) % plotConfig.Columns
	local row = math.floor((index - 1) / plotConfig.Columns)

	-- Origin is the centre of the plantable surface, at surface level.
	local originPosition = Vector3.new(column * plotConfig.Spacing, plotConfig.Height, row * plotConfig.Spacing)
	local halfSize = plotConfig.SurfaceSize * 0.5

	local model = Instance.new("Model")
	model.Name = string.format("Plot_%02d", index)

	local surface = Instance.new("Part")
	surface.Name = "Surface"
	surface.Size = Vector3.new(plotConfig.SurfaceSize.X, plotConfig.SurfaceThickness, plotConfig.SurfaceSize.Y)
	surface.Position = originPosition - Vector3.new(0, plotConfig.SurfaceThickness * 0.5, 0)
	surface.Anchored = true
	surface.CanCollide = true
	surface.Color = Config.Visuals.PlotSurfaceColor
	surface.Material = Enum.Material.SmoothPlastic
	surface.TopSurface = Enum.SurfaceType.Smooth
	surface.BottomSurface = Enum.SurfaceType.Smooth
	surface.Parent = model
	model.PrimaryPart = surface

	local rim = Instance.new("Part")
	rim.Name = "Rim"
	rim.Size = Vector3.new(plotConfig.SurfaceSize.X + 4, 0.6, plotConfig.SurfaceSize.Y + 4)
	rim.Position = originPosition - Vector3.new(0, plotConfig.SurfaceThickness + 0.3, 0)
	rim.Anchored = true
	rim.CanCollide = false
	rim.CanQuery = false
	rim.CanTouch = false
	rim.Color = Config.Visuals.PlotRimColor
	rim.Material = Enum.Material.Neon
	rim.Transparency = 0.35
	rim.Parent = model

	-- Invisible guard rails: a floating island 512 studs up is a death trap.
	local wallY = originPosition.Y + plotConfig.WallHeight * 0.5
	createWall(
		model,
		Vector3.new(plotConfig.SurfaceSize.X + 4, plotConfig.WallHeight, 1),
		Vector3.new(originPosition.X, wallY, originPosition.Z - halfSize.Y)
	)
	createWall(
		model,
		Vector3.new(plotConfig.SurfaceSize.X + 4, plotConfig.WallHeight, 1),
		Vector3.new(originPosition.X, wallY, originPosition.Z + halfSize.Y)
	)
	createWall(
		model,
		Vector3.new(1, plotConfig.WallHeight, plotConfig.SurfaceSize.Y + 4),
		Vector3.new(originPosition.X - halfSize.X, wallY, originPosition.Z)
	)
	createWall(
		model,
		Vector3.new(1, plotConfig.WallHeight, plotConfig.SurfaceSize.Y + 4),
		Vector3.new(originPosition.X + halfSize.X, wallY, originPosition.Z)
	)

	local spawnLocation = Instance.new("SpawnLocation")
	spawnLocation.Name = "Spawn"
	spawnLocation.Size = Vector3.new(8, 1, 8)
	spawnLocation.Position = originPosition + Vector3.new(0, 0.5, halfSize.Y - 8)
	spawnLocation.Anchored = true
	spawnLocation.CanCollide = false
	spawnLocation.CanQuery = false
	spawnLocation.Transparency = 1
	spawnLocation.Neutral = true
	spawnLocation.AllowTeamChangeOnTouch = false
	spawnLocation.Duration = 0
	spawnLocation.Parent = model

	local bloomFolder = Instance.new("Folder")
	bloomFolder.Name = "Blooms"
	bloomFolder.Parent = model

	local sign = Instance.new("Part")
	sign.Name = "Sign"
	sign.Size = Vector3.new(1, 1, 1)
	sign.Position = originPosition + Vector3.new(0, 10, 0)
	sign.Anchored = true
	sign.CanCollide = false
	sign.CanQuery = false
	sign.CanTouch = false
	sign.Transparency = 1
	sign.Parent = model

	local billboard = Instance.new("BillboardGui")
	billboard.Name = "Label"
	billboard.Size = UDim2.fromScale(24, 4)
	billboard.AlwaysOnTop = false
	billboard.MaxDistance = 400
	billboard.Parent = sign

	local label = Instance.new("TextLabel")
	label.Name = "Text"
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.TextColor3 = Config.Visuals.PlotLabelColor
	label.TextStrokeTransparency = 0.6
	label.Text = "Galaxie libre"
	label.Parent = billboard

	model.Parent = plotsFolder

	return {
		index = index,
		model = model,
		surface = surface,
		spawn = spawnLocation,
		bloomFolder = bloomFolder,
		label = label,
		origin = CFrame.new(originPosition),
		surfaceSize = plotConfig.SurfaceSize,
	}
end

local function acquirePlot(): Types.Plot?
	local recycled = table.remove(freePlots)
	if recycled ~= nil then
		return recycled
	end
	if #allPlots >= Config.Plot.MaxPlots then
		return nil
	end

	local plot = createPlot(#allPlots + 1)
	table.insert(allPlots, plot)
	return plot
end

-- ============================================================================
-- Public API
-- ============================================================================

function PlotService.GetPlot(player: Player): Types.Plot?
	return plotByPlayer[player]
end

function PlotService.GetPlotInfo(player: Player): Types.PlotInfo?
	local plot = plotByPlayer[player]
	if plot == nil then
		return nil
	end
	return {
		index = plot.index,
		origin = plot.origin,
		surfaceSize = plot.surfaceSize,
		maxBlooms = Config.Plot.MaxBloomsPerPlot,
	}
end

--[[ World position of a bloom stored at `localPosition` on `plot`. ]]
function PlotService.ToWorldPosition(plot: Types.Plot, localPosition: Vector3): Vector3
	return plot.origin:PointToWorldSpace(localPosition)
end

--[[ Plot-local position of a world point. Phase 1 placement validation uses it. ]]
function PlotService.ToLocalPosition(plot: Types.Plot, worldPosition: Vector3): Vector3
	return plot.origin:PointToObjectSpace(worldPosition)
end

-- ============================================================================
-- Assignment
-- ============================================================================

local function assignPlot(player: Player): ()
	if plotByPlayer[player] ~= nil then
		return
	end

	local plot = acquirePlot()
	if plot == nil then
		warn(`{Config.LogPrefix} no free plot for {player.Name} ({#allPlots} in use)`)
		player:Kick("Toutes les galaxies sont occupées. Réessaie dans un instant.")
		return
	end

	plot.owner = player
	plot.assignedAt = os.time()
	plotByPlayer[player] = plot
	plot.label.Text = `Galaxie de {player.DisplayName}`
	player.RespawnLocation = plot.spawn

	print(`{Config.LogPrefix} assigned plot {plot.index} to {player.Name}`)
	plotAssignedSignal:Fire(player, plot)
	Net.FireClient(Net.Event.PlotAssigned, player, PlotService.GetPlotInfo(player))

	-- CharacterAutoLoads is off, so the first character only spawns once the
	-- player actually has somewhere to stand.
	local ok, err = pcall(function()
		player:LoadCharacterAsync()
	end)
	if not ok then
		warn(`{Config.LogPrefix} LoadCharacterAsync failed for {player.Name}: {err}`)
	end
end

local function releasePlot(player: Player): ()
	local plot = plotByPlayer[player]
	if plot == nil then
		return
	end

	plotByPlayer[player] = nil
	plot.owner = nil
	plot.assignedAt = nil
	plot.bloomFolder:ClearAllChildren()
	plot.label.Text = "Galaxie libre"
	table.insert(freePlots, plot)

	print(`{Config.LogPrefix} released plot {plot.index} from {player.Name}`)
	plotReleasedSignal:Fire(player, plot)
end

-- ============================================================================
-- Lifecycle
-- ============================================================================

function PlotService:Init(): ()
	-- Must be set before anyone joins: players are only spawned once their plot
	-- exists, otherwise the first character falls through the empty sky.
	Players.CharacterAutoLoads = false

	local existing = Workspace:FindFirstChild(Config.Plot.FolderName)
	if existing ~= nil then
		existing:Destroy()
	end

	plotsFolder = Instance.new("Folder")
	plotsFolder.Name = Config.Plot.FolderName
	plotsFolder.Parent = Workspace
end

function PlotService:Start(): ()
	Net.BindFunction(Net.Function.GetPlotInfo, function(player: Player): Types.PlotInfo?
		return PlotService.GetPlotInfo(player)
	end)

	Players.PlayerAdded:Connect(assignPlot)
	Players.PlayerRemoving:Connect(releasePlot)

	-- Studio can have the local player join before services finish booting.
	for _, player in Players:GetPlayers() do
		task.spawn(assignPlot, player)
	end
end

return PlotService
