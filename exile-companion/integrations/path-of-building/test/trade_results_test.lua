-- Test des Lese-Moduls mit nachgestellten Daten (LuaJIT, ohne Path of Building):
--   luajit test/trade_results_test.lua
local json = require("dkjson")
local addon = dofile("ExileCompanion/TradeResults.lua")

local failures = 0
local function check(name, cond)
	if cond then print("ok   " .. name) else failures = failures + 1; print("FAIL " .. name) end
end

local function result(n, amount, currency)
	return { amount = amount, currency = currency, priceType = "~b/o", item_string = "Rarity: RARE\nItem " .. n .. "\nTopaz Ring\nItem Level: 80\nImplicits: 0\n+30% to Lightning Resistance",
		whisper = "@Seller" .. n .. " Hi, I would like to buy your Item " .. n, trader = "Seller" .. n, weight = tostring(100 - n), id = "id" .. n }
end
local build = { itemsTab = { tradeQuery = {
	pbLeague = "Standard", pbRealm = "poe2",
	slotTables = { [1] = { slotName = "Weapon 1" }, [3] = { slotName = "Ring 1" }, [4] = { slotName = "Socket #1", fullName = "Jewel 61419" }, [9] = { slotName = "Megalomaniac", unique = true } },
	resultTbl = { [3] = { result(1, 5, "exalted"), result(2, 1, "divine"), result(3, 20, "exalted") }, [4] = { result(4, 2, "exalted") }, [9] = {}, [12] = { result(5, 1, "chaos") } },
	sortedResultTbl = { [3] = { { index = 2 }, { index = 3 }, { index = 1 } } },
	itemIndexTbl = { [3] = 3 },
} } }

local out = addon.collect(build, { limit = 2 })
check("league and realm", out.league == "Standard" and out.realm == "poe2")
check("only rows with results and a known slot", #out.rows == 2 and out.rows[1].row == 3 and out.rows[2].row == 4)
check("slot names", out.rows[1].slot == "Ring 1" and out.rows[2].slot == "Jewel 61419" and out.rows[2].label == "Socket #1")
check("limit and PoB's order", #out.rows[1].results == 2 and out.rows[1].total == 3 and out.rows[1].results[1].trader == "Seller2" and out.rows[1].results[2].trader == "Seller3")
check("selected result is marked", out.rows[1].results[2].selected == true and out.rows[1].results[1].selected == nil)
check("price, item text, whisper", out.rows[1].results[1].amount == 1 and out.rows[1].results[1].currency == "divine" and out.rows[1].results[1].item:find("Topaz Ring", 1, true) ~= nil and out.rows[1].results[1].whisper:find("@Seller2", 1, true) == 1)
check("weight is a number", out.rows[1].results[1].weight == 98)
check("unsorted rows keep their natural order", out.rows[2].results[1].trader == "Seller4")
check("no trade data: empty rows", #addon.collect({ itemsTab = {} }, {}).rows == 0 and #addon.collect(nil, nil).rows == 0)
check("hostile input is cut and cleaned", (function()
	local b = { itemsTab = { tradeQuery = { slotTables = { { slotName = string.rep("x", 500) } }, resultTbl = { { { item_string = string.rep("y", 20000), amount = 0 / 0, whisper = 42 } } } } } }
	local r = addon.collect(b, { limit = 1e9 }).rows[1]
	return #r.slot == 100 and #r.results[1].item == 8000 and r.results[1].amount == nil and r.results[1].whisper == nil
end)())
check("result encodes as JSON", type(json.encode(out)) == "string" and json.decode(json.encode(out)).rows[1].results[1].id == "id2")

-- Einhaengen vor die Bruecke
check("without the bridge nothing is installed", addon.Install({ json = json, token = "T" }) == false)
local seen = {}
_G.PoBMCP_Handle = function(line) table.insert(seen, line); return "#ORIG" end
local current = build
check("install", addon.Install({ json = json, token = "SECRET", build = function() return current end }) == true)
local reply = json.decode(PoBMCP_Handle(json.encode({ id = 7, token = "SECRET", cmd = "exile_trade_results", args = { limit = 1 } })))
check("own command answers", reply.ok == true and reply.id == 7 and #reply.result.rows == 2 and #reply.result.rows[1].results == 1 and #seen == 0)
check("wrong token goes to the bridge", PoBMCP_Handle(json.encode({ id = 8, token = "WRONG", cmd = "exile_trade_results" })) == "#ORIG" and #seen == 1)
check("other commands go to the bridge", PoBMCP_Handle(json.encode({ id = 9, token = "SECRET", cmd = "pob_state" })) == "#ORIG" and #seen == 2)
check("garbage goes to the bridge", PoBMCP_Handle("exile_trade_results{{{") == "#ORIG" and PoBMCP_Handle(nil) == "#ORIG")
current = nil
local none = json.decode(PoBMCP_Handle(json.encode({ id = 10, token = "SECRET", cmd = "exile_trade_results" })))
check("no open build", none.ok == false and none.code == "NO_BUILD")
check("second install keeps a single wrapper", addon.Install({ json = json, token = "SECRET" }) == true)

print(failures == 0 and "ALL OK" or (failures .. " FAILED"))
os.exit(failures == 0 and 0 or 1)
