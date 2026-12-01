param(
    [string]$RepoName = "tram-meo-tech-ai"
)

$ErrorActionPreference = "Stop"

# Thêm Git và GitHub CLI vào PATH phiên hiện tại nếu vừa mới cài
$extraPaths = @(
    "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Git.MinGit_Microsoft.Winget.Source_8wekyb3d8bbwe\cmd",
    "$env:LOCALAPPDATA\Microsoft\WinGet\Links",
    "C:\Program Files\Git\cmd",
    "$env:LOCALAPPDATA\Programs\Git\cmd",
    "C:\Program Files\GitHub CLI",
    "$env:LOCALAPPDATA\Programs\GitHub CLI"
)
foreach ($p in $extraPaths) {
    if ((Test-Path $p) -and ($env:Path -notlike "*$p*")) {
        $env:Path = "$p;$env:Path"
    }
}

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Error "Chưa tìm thấy git. Hãy mở lại terminal sau khi cài Git."
}
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Error "Chưa tìm thấy gh (GitHub CLI). Hãy mở lại terminal sau khi cài GitHub CLI."
}

Write-Host "1/5 Kiểm tra đăng nhập GitHub..." -ForegroundColor Cyan
gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "Bạn chưa đăng nhập GitHub CLI. Đang mở quy trình đăng nhập..." -ForegroundColor Yellow
    gh auth login --web --git-protocol https
}

$ghUser = (gh api user --jq .login).Trim()
if (-not $ghUser) {
    Write-Error "Không lấy được tên tài khoản GitHub."
}
$liveUrl = "https://$($ghUser.ToLower()).github.io/$RepoName"
Write-Host "Tài khoản GitHub: $ghUser | URL dự kiến: $liveUrl" -ForegroundColor Green

Write-Host "2/5 Cập nhật base_url trong config/site.json và build lại web..." -ForegroundColor Cyan
$sitePath = Join-Path $root "config\site.json"
$siteObj = Get-Content $sitePath -Raw -Encoding UTF8 | ConvertFrom-Json
$siteObj.base_url = $liveUrl
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($sitePath, ($siteObj | ConvertTo-Json -Depth 10), $utf8NoBom)
python scripts/run_all.py

Write-Host "3/5 Khởi tạo Git & commit..." -ForegroundColor Cyan
if (-not (Test-Path ".git")) {
    git init -b main
}
$ErrorActionPreference = "Continue"
if (-not (git config user.name)) {
    git config user.name $ghUser
}
if (-not (git config user.email)) {
    git config user.email "$ghUser@users.noreply.github.com"
}
git add .
git commit -m "Deploy AI Content & Affiliate Studio" 2>$null | Out-Null

Write-Host "4/5 Tạo/đẩy lên kho GitHub công khai ($ghUser/$RepoName)..." -ForegroundColor Cyan
gh repo view "$ghUser/$RepoName" 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    gh repo create $RepoName --public --source=. --remote=origin --push
} else {
    $hasOrigin = git remote | Select-String -Pattern "^origin$"
    if (-not $hasOrigin) {
        git remote add origin "https://github.com/$ghUser/$RepoName.git"
    }
    git push -u origin main
}

Write-Host "5/5 Bật GitHub Pages từ thư mục /docs..." -ForegroundColor Cyan
gh api -X POST "repos/$ghUser/$RepoName/pages" -f "source[branch]=main" -f "source[path]=/docs" 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    gh api -X PUT "repos/$ghUser/$RepoName/pages" -f "source[branch]=main" -f "source[path]=/docs" 2>$null | Out-Null
}

Write-Host "`nHOÀN TẤT! Website của anh sẽ hoạt động sau khoảng 1-2 phút tại:" -ForegroundColor Green
Write-Host "  Trang chủ : $liveUrl/" -ForegroundColor Yellow
Write-Host "  Kho Deal  : $liveUrl/deals/" -ForegroundColor Yellow
