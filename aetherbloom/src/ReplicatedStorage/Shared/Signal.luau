--!strict
--[[
	Signal — a small typed signal library, no external dependency.

	Handlers run in their own thread via task.spawn, so a handler that errors or
	yields cannot break or stall the code that fired the signal.

	Usage (annotate the variable so T... is inferred):
		local onPlanted: Signal.Signal<Player, Types.Bloom> = Signal.new()
		onPlanted:Connect(function(player, bloom) end)
		onPlanted:Fire(player, bloom)
]]

export type Connection = {
	Connected: boolean,
	Disconnect: (self: Connection) -> (),
}

export type Signal<T...> = {
	Connect: (self: Signal<T...>, callback: (T...) -> ()) -> Connection,
	Once: (self: Signal<T...>, callback: (T...) -> ()) -> Connection,
	Wait: (self: Signal<T...>) -> T...,
	Fire: (self: Signal<T...>, T...) -> (),
	DisconnectAll: (self: Signal<T...>) -> (),
	Destroy: (self: Signal<T...>) -> (),
}

type Node = {
	callback: (...any) -> (),
	once: boolean,
	connected: boolean,
}

type InternalSignal = {
	_nodes: { Node },
}

type InternalConnection = {
	Connected: boolean,
	_signal: InternalSignal,
	_node: Node,
}

local ConnectionClass = {}
ConnectionClass.__index = ConnectionClass

function ConnectionClass.Disconnect(self: InternalConnection): ()
	if not self.Connected then
		return
	end
	self.Connected = false
	self._node.connected = false

	local index = table.find(self._signal._nodes, self._node)
	if index ~= nil then
		table.remove(self._signal._nodes, index)
	end
end

local SignalClass = {}
SignalClass.__index = SignalClass

local function connectNode(signal: InternalSignal, callback: (...any) -> (), once: boolean): Connection
	local node: Node = {
		callback = callback,
		once = once,
		connected = true,
	}
	table.insert(signal._nodes, node)

	local connection: InternalConnection = setmetatable({
		Connected = true,
		_signal = signal,
		_node = node,
	}, ConnectionClass) :: any

	return (connection :: any) :: Connection
end

function SignalClass.Connect(self: InternalSignal, callback: (...any) -> ()): Connection
	return connectNode(self, callback, false)
end

function SignalClass.Once(self: InternalSignal, callback: (...any) -> ()): Connection
	return connectNode(self, callback, true)
end

function SignalClass.Fire(self: InternalSignal, ...: any): ()
	-- Iterate a copy: handlers are allowed to connect or disconnect while firing.
	local nodes = table.clone(self._nodes)
	for _, node in nodes do
		if not node.connected then
			continue
		end
		if node.once then
			node.connected = false
			local index = table.find(self._nodes, node)
			if index ~= nil then
				table.remove(self._nodes, index)
			end
		end
		task.spawn(node.callback, ...)
	end
end

function SignalClass.Wait(self: InternalSignal): ...any
	local thread = coroutine.running()
	SignalClass.Once(self, function(...)
		task.spawn(thread, ...)
	end)
	return coroutine.yield()
end

function SignalClass.DisconnectAll(self: InternalSignal): ()
	for _, node in self._nodes do
		node.connected = false
	end
	table.clear(self._nodes)
end

function SignalClass.Destroy(self: InternalSignal): ()
	SignalClass.DisconnectAll(self)
end

local Signal = {}

function Signal.new<T...>(): Signal<T...>
	local signal: InternalSignal = setmetatable({
		_nodes = {},
	}, SignalClass) :: any

	return (signal :: any) :: Signal<T...>
end

return Signal
