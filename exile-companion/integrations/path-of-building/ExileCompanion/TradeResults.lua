-- Exile Companion: liest die Trefferlisten, die Path of Building (PoE2) unter "Trade for these items" anzeigt.
--
-- Nur lesen: Das Modul startet keine Suche und spricht nicht mit der Handelsseite. Es gibt weiter, was Path of
-- Building nach einer von dir ausgeloesten Suche im Speicher haelt (Preis, Item-Text, Verkaeufer, Whisper-Text),
-- damit Exile Companion daraus die beste Kombination ueber mehrere Slots rechnen kann.
--
-- Es haengt sich an die lokale Bruecke des Projekts poe2-pob-mcp (127.0.0.1, mit deren Kennwort) und fuegt genau
-- ein Kommando hinzu: "exile_trade_results". Alle anderen Anfragen gehen unveraendert an die Bruecke.

local M = {}

local MAX_RESULTS = 100
local COMMAND = "exile_trade_results"

local function text(v, max)
	if type(v) ~= "string" then return nil end
	if #v > max then return v:sub(1, max) end
	return v
end

local function number(v)
	v = tonumber(v)
	if not v or v ~= v or v == math.huge or v == -math.huge then return nil end
	return v
end

--- Trefferlisten des offenen Builds, je Zeile des Trade-Fensters, in der Reihenfolge, die Path of Building zeigt.
-- @param build  main.modes.BUILD
-- @param args   { limit = Treffer je Slot (1..100, Standard 20) }
function M.collect(build, args)
	args = type(args) == "table" and args or {}
	local limit = math.max(1, math.min(MAX_RESULTS, math.floor(number(args.limit) or 20)))
	local tq = build and build.itemsTab and build.itemsTab.tradeQuery
	local out = { rows = {}, league = tq and text(tq.pbLeague, 100) or nil, realm = tq and text(tq.pbRealm, 40) or nil }
	if not tq or type(tq.resultTbl) ~= "table" then return out end

	local rowIndexes = {}
	for i in pairs(tq.resultTbl) do
		if type(i) == "number" then table.insert(rowIndexes, i) end
	end
	table.sort(rowIndexes)

	for _, i in ipairs(rowIndexes) do
		local results = tq.resultTbl[i]
		local slotTbl = type(tq.slotTables) == "table" and tq.slotTables[i] or nil
		if type(results) == "table" and #results > 0 and type(slotTbl) == "table" then
			local order = {}
			local sorted = type(tq.sortedResultTbl) == "table" and tq.sortedResultTbl[i] or nil
			if type(sorted) == "table" and #sorted > 0 then
				for n, entry in ipairs(sorted) do order[n] = type(entry) == "table" and entry.index or nil end
			else
				for n = 1, #results do order[n] = n end
			end
			local selected = type(tq.itemIndexTbl) == "table" and tq.itemIndexTbl[i] or nil
			local row = {
				row = i,
				slot = text(slotTbl.fullName or slotTbl.slotName, 100),
				label = text(slotTbl.slotName, 100),
				unique = slotTbl.unique and true or nil,
				total = #results,
				results = {},
			}
			for rank = 1, #order do
				if #row.results >= limit then break end
				local index = order[rank]
				local r = index and results[index] or nil
				if type(r) == "table" and type(r.item_string) == "string" then
					table.insert(row.results, {
						rank = rank,
						selected = (index == selected) and true or nil,
						amount = number(r.amount),
						currency = text(r.currency, 40),
						priceType = text(r.priceType, 40),
						item = text(r.item_string, 8000),
						whisper = text(r.whisper, 2000),
						trader = text(r.trader, 100),
						weight = number(r.weight),
						id = text(r.id, 200),
					})
				end
			end
			if #row.results > 0 then table.insert(out.rows, row) end
		end
	end
	return out
end

local function readToken()
	local path = (os.getenv("APPDATA") or ".") .. "/pob-mcp/token"
	local f = io.open(path, "rb")
	if not f then return nil end
	local t = f:read("*a")
	f:close()
	return t and t:match("^%s*(%S+)%s*$") or nil
end

local function openBuild()
	local main = launch and launch.main
	if main and main.mode == "BUILD" and not main.newMode then return main.modes.BUILD end
	return nil
end

--- Haengt das Kommando vor den Empfaenger der Bruecke. Ohne Bruecke passiert nichts.
-- @param deps  nur fuer Tests: { json = ..., token = ..., build = function() ... end }
function M.Install(deps)
	deps = deps or {}
	local original = _G.PoBMCP_Handle
	if type(original) ~= "function" then return false, "poe2-pob-mcp bridge is not loaded" end
	if M.original then return true end
	local json = deps.json or require("dkjson")
	local token = deps.token or readToken()
	local getBuild = deps.build or openBuild
	M.original = original

	_G.PoBMCP_Handle = function(line)
		if type(line) == "string" and line:find(COMMAND, 1, true) then
			local decoded, req = pcall(json.decode, line)
			-- Nur mit dem Kennwort der Bruecke; alles andere entscheidet die Bruecke selbst (sie schliesst die Verbindung).
			if decoded and type(req) == "table" and req.cmd == COMMAND and token and req.token == token then
				local ok, res = pcall(function()
					local build = getBuild()
					if not build then return nil end
					return M.collect(build, req.args)
				end)
				if not ok then
					return json.encode({ id = req.id, ok = false, code = "INTERNAL", error = tostring(res) })
				end
				if not res then
					return json.encode({ id = req.id, ok = false, code = "NO_BUILD", error = "No build is open in Path of Building." })
				end
				return json.encode({ id = req.id, ok = true, result = res })
			end
		end
		return original(line)
	end
	return true
end

return M
