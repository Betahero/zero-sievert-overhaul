# Adds the overhaul's screen files to the game, or takes them out again. Started by the two .bat files next to it.
# It changes five of the game's own screen files, and only when they are exactly the ones of the game version below.
param([string]$Do = "install", [string]$Game = "", [switch]$NoWait)
$ErrorActionPreference = "Stop"
$version = "1.5.2"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$utf8 = New-Object System.Text.UTF8Encoding($false)

# before / after: the SHA-256 of the file as the game ships it, and with the overhaul's line in it
$files = @(
    @{ name = "inventory_exec_shared.ui"; edit = "bag tracked"; before = "0732d8ff8792ad90a6a19bf003a0c00e3d7de1803d294f46cd265e658b99214c"; after = "c349118436e6bf0e8ae6d25c2bbd4130b0a5e60bb96935e52cdca830fa812e5d" }
    @{ name = "dlc_pet_screen.ui"; edit = "bag"; before = "b76555be6c3f65e8a2ee5d41d7fe50f69377d3e7ff77a1606b3201d2f8b17d1b"; after = "f691f2e9540c021d84dcd7ecc23001e1b5c7515efbfdc7981316a31f68903c62" }
    @{ name = "dlc_pet_inventory.ui"; edit = "bag"; before = "acd3c1480553b9ffa7d511b3a7bbbe5b9b7d6fc3d68ba3ecaad0bec89a623789"; after = "8d3104351b9cbf06b1a141a13134f6879a05f1a02687e37f9dad600ae897feb1" }
    @{ name = "mm_settings.ui"; edit = "settings"; before = "c79e40346dc6e826749dbef08f1189e2e4b95c500e7e23ae45e6e5baa60e5a27"; after = "ff83ca0a77b1df470cb6b779f06de6f41bda71dbc5ffbc19216c0d84914cad87" }
    @{ name = "choose_map.ui"; edit = "testmap"; before = "2b8c5f065d61b318e6602cbdf5d4e979fb8e0cff48d7a3dcbbc47289c3440b8c"; after = "a3e19f3b34da88b0b6cae3735bf5e9375840b33278b84cae69c1ff8218dca1e6" }
)

function Stop-With($text) {
    Write-Host ""
    Write-Host $text -ForegroundColor Yellow
    if (-not $NoWait) { Read-Host "Press Enter to close" | Out-Null }
    exit 1
}

function Get-Sum($bytes) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    return ([System.BitConverter]::ToString($sha.ComputeHash([byte[]]$bytes)) -replace "-", "").ToLower()
}

function Read-Sum($path) {
    if (-not (Test-Path -LiteralPath $path)) { return "" }
    return Get-Sum ([System.IO.File]::ReadAllBytes($path))
}

function Test-Game($folder) {
    return $folder -and (Test-Path -LiteralPath (Join-Path $folder "ZS_vanilla/ui/mm_settings.ui"))
}

# The folder this file is in or one above it, then the Steam libraries, then ask.
function Find-Game {
    if ($Game) { return $Game }
    $up = $here
    while ($up) {
        if (Test-Game $up) { return $up }
        $up = Split-Path -Parent $up
    }
    $steam = (Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction SilentlyContinue).SteamPath
    if ($steam) {
        $libraries = @($steam)
        $list = Join-Path $steam "steamapps/libraryfolders.vdf"
        if (Test-Path -LiteralPath $list) {
            foreach ($m in [regex]::Matches([System.IO.File]::ReadAllText($list), '"path"\s+"([^"]+)"')) {
                $libraries += $m.Groups[1].Value -replace "\\\\", "\"
            }
        }
        foreach ($l in $libraries) {
            $folder = Join-Path $l "steamapps/common/ZERO Sievert"
            if (Test-Game $folder) { return $folder }
        }
    }
    Write-Host "The game folder was not found. In Steam: right-click ZERO Sievert, Manage, Browse local files."
    return (Read-Host "Paste the path of that folder here").Trim('" ')
}

# Loads one of the overhaul's files as the last thing in a screen.
function Add-Line($text, $own) {
    $at = $text.LastIndexOf("}")
    return $text.Substring(0, $at) + "`r`n`tFileExecute(`"ZS_vanilla/ui/$own`")`r`n" + $text.Substring($at)
}

# The game's file with the overhaul's line in it.
function Edit-Screen($bytes, $edit) {
    $text = $utf8.GetString($bytes)
    if ($edit -like "*bag*") {
        $find = New-Object regex('build UiDnDInventory \{(?:(?!\n\t*\}).)*?identifier = "player inventory".*?\n\t*\}', "Singleline")
        $text = $find.Replace($text, 'FileExecute("ZS_vanilla/ui/zso_bag.ui")')
    }
    if ($edit -like "*tracked*") { $text = Add-Line $text "zso_tracked.ui" }
    if ($edit -like "*settings*") { $text = Add-Line $text "zso_settings_key.ui" }
    if ($edit -like "*testmap*") { $text = Add-Line $text "zso_testmap.ui" }
    return $utf8.GetBytes($text)
}

try {
    $root = Find-Game
    if (-not (Test-Game $root)) { Stop-With "That is not the ZERO Sievert folder. Nothing was changed." }
    if (Get-Process -Name "ZERO Sievert" -ErrorAction SilentlyContinue) { Stop-With "Close ZERO Sievert first, then run this again. Nothing was changed." }
    Write-Host "Game folder: $root"
    $ui = Join-Path $root "ZS_vanilla/ui"
    $keep = Join-Path $root "ZS Overhaul backups/screen files $version"

    if ($Do -eq "install") {
        # First work everything out, then write: the game never ends up with half of it.
        $write = @()
        foreach ($f in $files) {
            $path = Join-Path $ui $f.name
            $copy = Join-Path $keep $f.name
            $sum = Read-Sum $path
            if ($sum -eq $f.after) { continue }
            if ($sum -ne $f.before) {
                Stop-With ("$($f.name) is not the one of game version $version. Nothing was changed.`n" +
                    "If the game was updated, this needs a new version of the overhaul. The mod still works without the screen files.`n" +
                    "If it was not, let Steam repair it: right-click the game, Properties, Installed Files, Verify.")
            }
            $old = [System.IO.File]::ReadAllBytes($path)
            $new = Edit-Screen $old $f.edit
            if ((Get-Sum $new) -ne $f.after) { Stop-With "Could not change $($f.name) the right way. Nothing was changed." }
            $write += @{ path = $path; copy = $copy; old = $old; new = $new }
        }
        New-Item -ItemType Directory -Force -Path $keep | Out-Null
        foreach ($w in $write) { [System.IO.File]::WriteAllBytes($w.copy, $w.old) }
        # The overhaul's own files go first, because the changed ones load them.
        # Always with Windows line ends, so that both players have the same files whatever git made of them.
        foreach ($own in Get-ChildItem -LiteralPath (Join-Path $here "files") -Filter "zso_*.ui") {
            $text = [System.IO.File]::ReadAllText($own.FullName, $utf8).Replace("`r`n", "`n").Replace("`n", "`r`n")
            [System.IO.File]::WriteAllBytes((Join-Path $ui $own.Name), $utf8.GetBytes($text))
        }
        foreach ($w in $write) { [System.IO.File]::WriteAllBytes($w.path, $w.new) }
        Write-Host ""
        Write-Host "Done. The overhaul's screen files are in." -ForegroundColor Green
        Write-Host "The game's own files are kept in: $keep"
        Write-Host "Your co-op partner has to run this too."
    } else {
        $back = @()
        foreach ($f in $files) {
            $path = Join-Path $ui $f.name
            $copy = Join-Path $keep $f.name
            if ((Read-Sum $path) -ne $f.after) { continue }
            if ((Read-Sum $copy) -ne $f.before) {
                Stop-With "The kept copy of $($f.name) is missing or changed. Let Steam repair the game: right-click it, Properties, Installed Files, Verify."
            }
            $back += @{ path = $path; copy = $copy }
        }
        foreach ($b in $back) { Copy-Item -LiteralPath $b.copy -Destination $b.path -Force }
        # A changed game file that is not ours may still load them, so look before taking them away.
        $used = Get-ChildItem -LiteralPath $ui -Filter "*.ui" | Where-Object { $_.Name -notlike "zso_*" } |
            Where-Object { [System.IO.File]::ReadAllText($_.FullName, $utf8).Contains("ZS_vanilla/ui/zso_") }
        if ($used) { Stop-With "Still in use by $($used.Name -join ', '), so the overhaul's files stay. Let Steam verify the game files, then run this again." }
        Get-ChildItem -LiteralPath $ui -Filter "zso_*.ui" | Remove-Item -Force
        Write-Host ""
        Write-Host "Done. The game has its own screens back." -ForegroundColor Green
        Write-Host "Items in the extra rows of your bag move up the next time you open it. If they find no room, make some and open it again."
    }
} catch {
    Stop-With "It stopped: $($_.Exception.Message)`nIf it says access is denied, right-click the .bat file and choose Run as administrator."
}
if (-not $NoWait) { Read-Host "Press Enter to close" | Out-Null }
