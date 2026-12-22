#@ SimpleGraphic
-- Exile Companion: Starter fuer Path of Building (PoE2).
--
-- Starte Path of Building mit dieser Datei statt mit PoBMCP.lua:
--   "Path of Building-PoE2.exe" "<Ordner von Path of Building>\ExileCompanion.lua"
-- Sie laedt zuerst unveraendert den Starter des Projekts poe2-pob-mcp (und damit Path of Building selbst) und
-- ergaenzt danach ein einziges Lese-Kommando fuer die Trefferlisten aus "Trade for these items".
-- Weder diese Datei noch der Ordner ExileCompanion stehen in der Update-Liste von Path of Building.

local scriptDir = GetScriptPath()
dofile(scriptDir .. "/PoBMCP.lua")

local ok, err = pcall(function()
	local addon = dofile(scriptDir .. "/ExileCompanion/TradeResults.lua")
	local installed, reason = addon.Install()
	if not installed then error(reason, 0) end
end)
if not ok then
	ConPrintf("Exile Companion: add-on not active: %s", tostring(err))
end
