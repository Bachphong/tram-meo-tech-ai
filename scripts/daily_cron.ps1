$ErrorActionPreference = "SilentlyContinue"
$env:Path = "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Git.MinGit_Microsoft.Winget.Source_8wekyb3d8bbwe\cmd;C:\Program Files\GitHub CLI;$env:Path"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

python scripts\run_all.py *> "$root\inbox\last_cron.log"
git add inbox/ docs/ output/social/
git commit -m "chore: daily auto trends & site rebuild" 2>$null | Out-Null
git push origin main *>> "$root\inbox\last_cron.log"
