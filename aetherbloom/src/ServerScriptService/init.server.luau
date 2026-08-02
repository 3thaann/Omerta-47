--!strict
--[[
	Server bootstrapper.

	Rojo turns this directory into a Script named "Aetherbloom" under
	ServerScriptService, with the Services folder as its child. All this script
	does is hand that folder to the framework: requiring, Init ordering and
	Start ordering are the framework's job.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Framework = require(ReplicatedStorage.Shared.Framework)

print(`{Config.LogPrefix} server starting (JobId: {if game.JobId == "" then "<studio>" else game.JobId})`)

Framework.Bootstrap({ script.Services }, "server")
