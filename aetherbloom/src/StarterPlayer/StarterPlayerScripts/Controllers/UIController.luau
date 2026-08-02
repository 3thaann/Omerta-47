--!strict
--[[
	UIController — the HUD.

	Phase 0 scope: show that the server handed this client a galaxy. Later
	phases hang the crystal balance, the inventory, the phase readout and the
	echo banner off this same root frame.

	The client never computes game state; it only renders what the server sends.
	All player facing text is French.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

local localPlayer = Players.LocalPlayer

local screenGui: ScreenGui = nil :: any
local plotLabel: TextLabel = nil :: any
local detailLabel: TextLabel = nil :: any

local UIController = {
	Name = "UIController",
}

local function makeLabel(name: string, parent: Instance, text: string, size: UDim2, position: UDim2): TextLabel
	local label = Instance.new("TextLabel")
	label.Name = name
	label.Text = text
	label.Size = size
	label.Position = position
	label.BackgroundTransparency = 1
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextYAlignment = Enum.TextYAlignment.Center
	label.Parent = parent
	return label
end

local function applyPlotInfo(info: Types.PlotInfo?): ()
	if info == nil then
		plotLabel.Text = "Aucune galaxie"
		detailLabel.Text = "En attente du serveur…"
		return
	end

	plotLabel.Text = `Galaxie n°{info.index}`
	detailLabel.Text = string.format(
		"Surface %d × %d · %d emplacements",
		math.floor(info.surfaceSize.X),
		math.floor(info.surfaceSize.Y),
		info.maxBlooms
	)
end

function UIController:Init(): ()
	screenGui = Instance.new("ScreenGui")
	screenGui.Name = "AetherbloomHUD"
	screenGui.ResetOnSpawn = false
	screenGui.IgnoreGuiInset = true
	screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

	local root = Instance.new("Frame")
	root.Name = "Root"
	root.Size = UDim2.fromOffset(320, 96)
	root.Position = UDim2.fromOffset(16, 16)
	root.BackgroundColor3 = Color3.fromRGB(16, 14, 32)
	root.BackgroundTransparency = 0.25
	root.BorderSizePixel = 0
	root.Parent = screenGui

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = root

	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 14)
	padding.PaddingRight = UDim.new(0, 14)
	padding.Parent = root

	local title = makeLabel("Title", root, "AETHERBLOOM", UDim2.new(1, 0, 0, 26), UDim2.fromOffset(0, 8))
	title.Font = Enum.Font.GothamBold
	title.TextSize = 18
	title.TextColor3 = Color3.fromRGB(168, 232, 255)

	plotLabel = makeLabel("Plot", root, "Aucune galaxie", UDim2.new(1, 0, 0, 24), UDim2.fromOffset(0, 36))
	plotLabel.Font = Enum.Font.GothamMedium
	plotLabel.TextSize = 16
	plotLabel.TextColor3 = Color3.fromRGB(238, 236, 255)

	detailLabel = makeLabel("Detail", root, "Connexion…", UDim2.new(1, 0, 0, 20), UDim2.fromOffset(0, 62))
	detailLabel.Font = Enum.Font.Gotham
	detailLabel.TextSize = 13
	detailLabel.TextColor3 = Color3.fromRGB(158, 154, 186)
end

function UIController:Start(): ()
	screenGui.Parent = localPlayer:WaitForChild("PlayerGui")

	Net.OnClientEvent(Net.Event.PlotAssigned, function(info: Types.PlotInfo?)
		applyPlotInfo(info)
	end)

	-- The PlotAssigned event can be fired before this client is listening, so
	-- poll once until the server answers. The event then keeps us up to date.
	task.spawn(function()
		local deadline = os.clock() + Config.Net.RemoteWaitTimeout
		while os.clock() < deadline do
			local ok, result = pcall(function()
				return Net.InvokeServer(Net.Function.GetPlotInfo)
			end)
			if ok and result ~= nil then
				applyPlotInfo(result :: Types.PlotInfo)
				return
			end
			task.wait(Config.Net.RetryIntervalSeconds)
		end
		warn(`{Config.LogPrefix} no plot info received within {Config.Net.RemoteWaitTimeout}s`)
	end)
end

return UIController
