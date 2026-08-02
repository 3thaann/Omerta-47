--!strict
--[[
	Net — typed access to the Remotes folder that Rojo creates.

	Remote instances are declared on disk (src/ReplicatedStorage/Remotes/*.model.json)
	rather than created at runtime, so the client never has to race the server
	for their existence.

	Every server-bound remote goes through a per-player token bucket
	(Config.Net.RateLimits, falling back to DefaultRateLimit). Rate limiting is
	the floor, not the ceiling: services still validate ownership, distance,
	funds and cooldowns themselves.

	Remote names live in Net.Event / Net.Function so no magic strings leak into
	services or controllers.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(script.Parent.Config)

local IS_SERVER = RunService:IsServer()

local Net = {}

Net.Event = table.freeze({
	PlotAssigned = "PlotAssigned",
})

Net.Function = table.freeze({
	GetPlotInfo = "GetPlotInfo",
})

-- ============================================================================
-- Remote lookup
-- ============================================================================

local function getRemoteFolder(): Folder
	local folder: Instance? = ReplicatedStorage:FindFirstChild(Config.Net.RemoteFolderName)
	if folder == nil then
		folder = ReplicatedStorage:WaitForChild(Config.Net.RemoteFolderName, Config.Net.RemoteWaitTimeout)
	end
	if folder == nil or not folder:IsA("Folder") then
		error(`Net: ReplicatedStorage.{Config.Net.RemoteFolderName} is missing. Is Rojo connected and synced?`)
	end
	return folder :: Folder
end

local remoteFolder = getRemoteFolder()
local remoteCache: { [string]: Instance? } = {}

local function getRemote(name: string, className: string): Instance
	local cached = remoteCache[name]
	if cached ~= nil then
		return cached
	end

	local remote: Instance? = remoteFolder:FindFirstChild(name)
	if remote == nil then
		-- The server has everything immediately; only a client can legitimately
		-- be ahead of replication here.
		remote = remoteFolder:WaitForChild(name, Config.Net.RemoteWaitTimeout)
	end
	if remote == nil or not remote:IsA(className) then
		error(`Net: {className} '{name}' not found in ReplicatedStorage.{Config.Net.RemoteFolderName}`, 3)
	end

	remoteCache[name] = remote
	return remote
end

local function getEvent(name: string): RemoteEvent
	return getRemote(name, "RemoteEvent") :: RemoteEvent
end

local function getFunction(name: string): RemoteFunction
	return getRemote(name, "RemoteFunction") :: RemoteFunction
end

-- ============================================================================
-- Rate limiting (server only)
-- ============================================================================

type Bucket = {
	tokens: number,
	updatedAt: number,
}

local buckets: { [string]: { [number]: Bucket } } = {}

local function allowRequest(remoteName: string, player: Player): boolean
	local limit = Config.Net.RateLimits[remoteName] or Config.Net.DefaultRateLimit

	local perRemote = buckets[remoteName]
	if perRemote == nil then
		perRemote = {}
		buckets[remoteName] = perRemote
	end

	local now = os.clock()
	local bucket = perRemote[player.UserId]
	if bucket == nil then
		bucket = { tokens = limit.requests, updatedAt = now }
		perRemote[player.UserId] = bucket
	end

	-- Refill continuously rather than on a window boundary, so a burst right
	-- after a window flip cannot double the allowance.
	local refillPerSecond = limit.requests / limit.windowSeconds
	bucket.tokens = math.min(limit.requests, bucket.tokens + (now - bucket.updatedAt) * refillPerSecond)
	bucket.updatedAt = now

	if bucket.tokens < 1 then
		return false
	end

	bucket.tokens -= 1
	return true
end

if IS_SERVER then
	Players.PlayerRemoving:Connect(function(player: Player)
		for _, perRemote in buckets do
			perRemote[player.UserId] = nil
		end
	end)
end

-- ============================================================================
-- Server API
-- ============================================================================

function Net.OnServerEvent(name: string, handler: (player: Player, ...any) -> ()): RBXScriptConnection
	assert(IS_SERVER, "Net.OnServerEvent is server only")
	return getEvent(name).OnServerEvent:Connect(function(player: Player, ...: any)
		if not allowRequest(name, player) then
			warn(`{Config.LogPrefix} rate limit: {player.Name} exceeded '{name}'`)
			return
		end
		handler(player, ...)
	end)
end

function Net.BindFunction(name: string, handler: (player: Player, ...any) -> ...any): ()
	assert(IS_SERVER, "Net.BindFunction is server only")
	getFunction(name).OnServerInvoke = function(player: Player, ...: any): ...any
		if not allowRequest(name, player) then
			warn(`{Config.LogPrefix} rate limit: {player.Name} exceeded '{name}'`)
			return nil
		end
		return handler(player, ...)
	end
end

function Net.FireClient(name: string, player: Player, ...: any): ()
	assert(IS_SERVER, "Net.FireClient is server only")
	getEvent(name):FireClient(player, ...)
end

function Net.FireAllClients(name: string, ...: any): ()
	assert(IS_SERVER, "Net.FireAllClients is server only")
	getEvent(name):FireAllClients(...)
end

-- ============================================================================
-- Client API
-- ============================================================================

function Net.OnClientEvent(name: string, handler: (...any) -> ()): RBXScriptConnection
	assert(not IS_SERVER, "Net.OnClientEvent is client only")
	return getEvent(name).OnClientEvent:Connect(handler)
end

function Net.InvokeServer(name: string, ...: any): ...any
	assert(not IS_SERVER, "Net.InvokeServer is client only")
	return getFunction(name):InvokeServer(...)
end

return Net
