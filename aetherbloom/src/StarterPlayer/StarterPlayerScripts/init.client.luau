--!strict
--[[
	Client bootstrapper.

	Rojo turns this directory into a LocalScript named "Aetherbloom" under
	StarterPlayerScripts, with the Controllers folder as its child.

	The WaitForChild calls below are a replication barrier: they guarantee the
	shared modules and the remotes exist before any controller requires them.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

ReplicatedStorage:WaitForChild("Shared")
ReplicatedStorage:WaitForChild("Remotes")

local Config = require(ReplicatedStorage.Shared.Config)
local Framework = require(ReplicatedStorage.Shared.Framework)

print(`{Config.LogPrefix} client starting`)

Framework.Bootstrap({ script.Controllers }, "client")
