# Checks that your laptop is ready for the course (Windows).
# Run it from the repository root in PowerShell:
#   powershell -ExecutionPolicy Bypass -File setup\check_setup.ps1
# Take a screenshot of the result and send it to the teacher.

Set-Location (Join-Path $PSScriptRoot "..")
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$script:ok = 0; $script:fail = 0; $script:warn = 0
function Pass($msg) { Write-Host "  [OK]   $msg" -ForegroundColor Green; $script:ok++ }
function Fail($msg, $fix) { Write-Host "  [FAIL] $msg" -ForegroundColor Red; Write-Host "         -> $fix"; $script:fail++ }
function Warn($msg, $fix) { Write-Host "  [WARN] $msg" -ForegroundColor Yellow; Write-Host "         -> $fix"; $script:warn++ }
function Has($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

Write-Host ""
Write-Host "Herramientas de ultima generacion para BigData - setup check"
Write-Host "============================================================="
Write-Host ("Date: {0}   System: Windows {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm"), [Environment]::OSVersion.Version)
Write-Host ""

Write-Host "1. Tools"
if (Has git) { Pass ("Git " + ((git --version) -split ' ')[2]) }
else { Fail "Git not found" "Install Git: https://git-scm.com/downloads" }

if (Has code) { Pass "VS Code (command 'code' found)" }
else { Warn "VS Code command 'code' not found" "Install VS Code: https://code.visualstudio.com/" }

if (Has docker) { Pass ("Docker CLI " + (((docker --version) -split ' ')[2]).TrimEnd(',')) }
else { Fail "Docker not found" "Install Docker Desktop: https://docs.docker.com/desktop/setup/install/windows-install/" }

Write-Host ""
Write-Host "2. WSL 2 and Docker"
if (Has wsl) {
    $wslStatus = (wsl --status 2>&1) -join " "
    if ($LASTEXITCODE -eq 0) { Pass "WSL is installed" }
    else { Fail "WSL is not working" "Open PowerShell as administrator and run: wsl --install   (then restart)" }
} else { Fail "WSL not found" "Open PowerShell as administrator and run: wsl --install   (then restart)" }

docker info *> $null
if ($LASTEXITCODE -eq 0) {
    Pass "Docker is running"
    docker compose version *> $null
    if ($LASTEXITCODE -eq 0) { Pass ("Docker Compose " + (docker compose version --short)) }
    else { Fail "Docker Compose v2 not found" "Update Docker Desktop to the latest version" }

    $memGb = [math]::Floor([double](docker info --format '{{.MemTotal}}') / 1GB)
    if ($memGb -ge 4) { Pass "Docker can use $memGb GB of RAM" }
    else { Warn "Docker can only use $memGb GB of RAM" "Give WSL more memory, see setup/README.md -> Troubleshooting" }

    foreach ($img in (docker compose --profile all config --images)) {
        docker image inspect $img *> $null
        if ($LASTEXITCODE -eq 0) { Pass "Image $img" }
        else { Fail "Image $img is missing" "Run at home: docker compose --profile all pull" }
    }
} else {
    Fail "Docker is not running" "Start Docker Desktop and wait until it says 'Engine running'"
}

Write-Host ""
Write-Host "3. Ports (must be free, or used by our own containers)"
$dockerPorts = (docker ps --format '{{.Ports}}' 2>$null) -join " "
foreach ($port in 6789, 8081, 6333, 5678, 5432, 8080) {
    $inUse = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if (-not $inUse) { Pass "Port $port is free" }
    elseif ($dockerPorts -match ":$port->") { Pass "Port $port (used by a course container)" }
    else { Warn "Port $port is used by another program" "Close that program before class (e.g. a local PostgreSQL on 5432)" }
}

Write-Host ""
Write-Host "4. Disk"
$drive = (Get-Location).Drive
$freeGb = [math]::Floor($drive.Free / 1GB)
if ($freeGb -ge 10) { Pass "$freeGb GB free disk space" }
else { Warn "Only $freeGb GB free disk space" "Free up space: at least 10 GB is recommended" }

Write-Host ""
Write-Host "5. Ollama (Day 4)"
if (Has "ollama") {
    Pass "Ollama installed"
    $models = (ollama list 2>$null) | Out-String
    if ($LASTEXITCODE -eq 0) {
        if ($models -match "(?m)^bge-m3") { Pass "Model bge-m3 downloaded" }
        else { Fail "Model bge-m3 is missing" "Run at home: ollama pull bge-m3" }
    }
    else { Fail "Ollama is not running" "Start the Ollama app (system tray)" }
}
else { Fail "Ollama not found" "Install it: https://ollama.com/download (setup/README.md, B4)" }

Write-Host ""
Write-Host "6. Course data"
if (Test-Path "data/shop/orders.csv") { Pass "NovaShop data found in data/shop/" }
else { Fail "NovaShop data not found" "Run 'git pull' in the repository folder" }

Write-Host ""
Write-Host "============================================================="
Write-Host ("Result: {0} OK   {1} WARN   {2} FAIL" -f $script:ok, $script:warn, $script:fail)
if ($script:fail -eq 0) { Write-Host "Your laptop is ready! Send a screenshot of this window to the teacher." -ForegroundColor Green }
else { Write-Host "Please fix the FAIL items (see setup/README.md -> Troubleshooting) and run the check again." -ForegroundColor Red }
Write-Host ""
