--!strict
--[[
	Framework — the "Knit-lite" service pattern, zero external dependencies.

	Every service (server) and controller (client) is a ModuleScript returning a
	table with:
	    Name  : string          -- unique, used for logging and Framework.Get
	    Init  : (self) -> ()    -- optional. Wire references only. MUST NOT yield.
	    Start : (self) -> ()    -- optional. Runtime work. May yield.

	Bootstrap requires every module first, then runs every Init, then every
	Start. That two-pass ordering is what removes the need to hand-order
	dependencies: by the time any Init runs, every module already exists.

	Cross-module access: prefer a direct `require` of the peer module, which
	keeps full Luau types. Framework.Get exists only for the rare case where a
	direct require would create a cycle, and it returns the loosely typed
	LifecycleModule.
]]

local Config = require(script.Parent.Config)
local Types = require(script.Parent.Types)

local Framework = {}

local registry: { [string]: Types.LifecycleModule } = {}
local ordered: { Types.LifecycleModule } = {}
local bootstrapped = false

local function log(message: string): ()
	print(`{Config.LogPrefix} {message}`)
end

local function traceback(err: string): string
	return debug.traceback(err, 2)
end

--[[
	Error handler for the Init and Start passes. It warns from inside the
	handler rather than returning the message, so the traceback is captured at
	the point of the error rather than after the stack has unwound.
]]
local function reportFailure(moduleName: string, stage: string): (any) -> ()
	return function(err: any)
		warn(`{Config.LogPrefix} {moduleName}:{stage}() failed:\n{debug.traceback(tostring(err), 2)}`)
	end
end

--[[ Registers a module. Called by Bootstrap; exposed for tests. ]]
function Framework.Register(module: Types.LifecycleModule): ()
	local name = module.Name
	if type(name) ~= "string" or #name == 0 then
		error("Framework.Register: module is missing a non-empty Name", 2)
	end
	if registry[name] ~= nil then
		error(`Framework.Register: duplicate module name '{name}'`, 2)
	end

	registry[name] = module
	table.insert(ordered, module)
end

--[[
	Returns a registered module, or errors. Safe to call from Init and Start:
	registration completes before any Init runs.
]]
function Framework.Get(name: string): Types.LifecycleModule
	local module = registry[name]
	if module == nil then
		error(`Framework.Get: no module named '{name}' is registered`, 2)
	end
	return module
end

function Framework.IsBootstrapped(): boolean
	return bootstrapped
end

--[[
	Requires every ModuleScript directly inside each container, then runs the
	Init pass and the Start pass. `label` is only used for log lines.
]]
function Framework.Bootstrap(containers: { Instance }, label: string): ()
	if bootstrapped then
		error("Framework.Bootstrap: already bootstrapped", 2)
	end
	bootstrapped = true

	local startedAt = os.clock()

	-- Pass 0: load. Sorted by name so boot order is reproducible run to run.
	for _, container in containers do
		local children = container:GetChildren()
		table.sort(children, function(a: Instance, b: Instance): boolean
			return a.Name < b.Name
		end)

		for _, child in children do
			if not child:IsA("ModuleScript") then
				continue
			end

			local ok, result = xpcall(require, traceback, child)
			if not ok then
				warn(`{Config.LogPrefix} failed to require {child:GetFullName()}:\n{result}`)
				continue
			end
			if type(result) ~= "table" then
				warn(`{Config.LogPrefix} {child:GetFullName()} did not return a table, skipping`)
				continue
			end

			local module = result :: Types.LifecycleModule
			if type(module.Name) ~= "string" then
				module = table.clone(module)
				module.Name = child.Name
			end
			Framework.Register(module)
		end
	end

	-- Pass 1: Init. Synchronous and must not yield, so every module is fully
	-- wired before any of them starts doing work.
	for _, module in ordered do
		local init = module.Init
		if init == nil then
			continue
		end
		xpcall(init, reportFailure(module.Name, "Init"), module)
	end

	-- Pass 2: Start. Each in its own thread, so a Start that yields (waiting on
	-- a DataStore, a player, ...) cannot hold up the rest of the boot.
	for _, module in ordered do
		local start = module.Start
		if start == nil then
			continue
		end
		task.spawn(function()
			xpcall(start, reportFailure(module.Name, "Start"), module)
		end)
	end

	log(`{label} booted: {#ordered} modules in {string.format("%.1f", (os.clock() - startedAt) * 1000)} ms`)
end

return Framework
