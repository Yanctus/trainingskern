<#
.SYNOPSIS
  Richtet das Zusatzmodul von Exile Companion in Path of Building (PoE2) ein.

.DESCRIPTION
  Voraussetzung: Die Bruecke des Projekts poe2-pob-mcp ist bereits installiert
  (dessen install.ps1 legt PoBMCP.lua, den Ordner PoBMCP und das Kennwort in
  %APPDATA%\pob-mcp\token an). Fuer Exile Companion reicht dort "install.ps1 -NoHost".

  Dieses Skript
  - kopiert ExileCompanion.lua und den Ordner ExileCompanion in den Ordner von Path of Building.
    Beide stehen nicht in der Update-Liste von Path of Building und bleiben bei dessen Updates liegen.
    Dateien von Path of Building und der Bruecke werden nicht veraendert.
  - legt die Verknuepfung "Path of Building (PoE2) + Exile Companion" an (Desktop und Startmenue).

  Entfernen: die Verknuepfungen, ExileCompanion.lua und den Ordner ExileCompanion loeschen.
#>
param(
	[string]$InstallDir = (Join-Path $env:APPDATA "Path of Building Community (PoE2)"),
	[switch]$NoShortcut
)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

$InstallDir = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine((Get-Location).ProviderPath, $InstallDir))
if (-not (Test-Path (Join-Path $InstallDir "Launch.lua")) -and (Test-Path (Join-Path $InstallDir "src\Launch.lua"))) {
	$InstallDir = Join-Path $InstallDir "src"
}
if (-not (Test-Path (Join-Path $InstallDir "Launch.lua"))) {
	throw "Launch.lua nicht gefunden in '$InstallDir'. Gib mit -InstallDir den Ordner von Path of Building (PoE2) an."
}
if (-not (Test-Path (Join-Path $InstallDir "PoBMCP.lua"))) {
	throw "PoBMCP.lua fehlt in '$InstallDir'. Installiere zuerst die Bruecke poe2-pob-mcp (deren install.ps1, fuer Exile Companion genuegt -NoHost)."
}
$tokenFile = Join-Path (Join-Path $env:APPDATA "pob-mcp") "token"
if (-not (Test-Path $tokenFile)) {
	throw "Kennwort der Bruecke nicht gefunden ($tokenFile). Fuehre zuerst die install.ps1 von poe2-pob-mcp aus."
}

Copy-Item (Join-Path $root "ExileCompanion.lua") $InstallDir -Force
New-Item -ItemType Directory -Force (Join-Path $InstallDir "ExileCompanion") | Out-Null
Copy-Item (Join-Path $root "ExileCompanion\*.lua") (Join-Path $InstallDir "ExileCompanion") -Force
Write-Host "Zusatzmodul kopiert nach $InstallDir"

if (-not $NoShortcut) {
	$exe = Get-ChildItem $InstallDir -Filter "Path of Building*.exe" | Select-Object -First 1
	if (-not $exe) { throw "Programmdatei von Path of Building nicht gefunden in $InstallDir" }
	$shell = New-Object -ComObject WScript.Shell
	$targets = @(
		[Environment]::GetFolderPath("Desktop"),
		(Join-Path ([Environment]::GetFolderPath("StartMenu")) "Programs")
	)
	foreach ($dir in $targets) {
		$lnk = $shell.CreateShortcut((Join-Path $dir "Path of Building (PoE2) + Exile Companion.lnk"))
		$lnk.TargetPath = $exe.FullName
		$lnk.Arguments = '"' + (Join-Path $InstallDir "ExileCompanion.lua") + '"'
		$lnk.WorkingDirectory = $InstallDir
		$lnk.IconLocation = $exe.FullName + ",0"
		$lnk.Description = "Path of Building (PoE2) mit Bruecke und dem Lese-Modul von Exile Companion"
		$lnk.Save()
		Write-Host "Verknuepfung: $($lnk.FullName)"
	}
}

Write-Host ""
Write-Host "Fertig. Starte Path of Building ueber die Verknuepfung 'Path of Building (PoE2) + Exile Companion'"
Write-Host "und schalte in Exile Companion unter Einstellungen > Datenquellen 'Path of Building (lokale Verbindung)' ein."
