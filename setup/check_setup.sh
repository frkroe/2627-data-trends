#!/usr/bin/env bash
# Checks that your laptop is ready for the course (macOS / Linux).
# Run it from the repository root:   bash setup/check_setup.sh
# Take a screenshot of the result and send it to the teacher.

cd "$(dirname "$0")/.." || exit 1

OK=0
FAIL=0
WARN=0
pass() { echo "  ✅ $1"; OK=$((OK + 1)); }
fail() { echo "  ❌ $1"; echo "     → $2"; FAIL=$((FAIL + 1)); }
warn() { echo "  ⚠️  $1"; echo "     → $2"; WARN=$((WARN + 1)); }

echo ""
echo "Herramientas de última generación para BigData — setup check"
echo "============================================================="
echo "Date: $(date '+%Y-%m-%d %H:%M')   System: $(uname -s) $(uname -m)"
echo ""

echo "1. Tools"
if command -v git >/dev/null 2>&1; then pass "Git $(git --version | awk '{print $3}')"
else fail "Git not found" "Install Git: https://git-scm.com/downloads"; fi

if command -v code >/dev/null 2>&1; then pass "VS Code (command 'code' found)"
else warn "VS Code command 'code' not found" "Install VS Code, or enable 'Shell Command: Install code in PATH' (macOS)"; fi

if command -v docker >/dev/null 2>&1; then pass "Docker CLI $(docker --version | awk '{print $3}' | tr -d ',')"
else fail "Docker not found" "Install Docker Desktop: https://docs.docker.com/desktop/"; fi

echo ""
echo "2. Docker"
if docker info >/dev/null 2>&1; then
  pass "Docker is running"
  if docker compose version >/dev/null 2>&1; then pass "Docker Compose $(docker compose version --short)"
  else fail "Docker Compose v2 not found" "Update Docker Desktop to the latest version"; fi

  MEM_BYTES=$(docker info --format '{{.MemTotal}}' 2>/dev/null)
  MEM_GB=$((MEM_BYTES / 1024 / 1024 / 1024))
  if [ "$MEM_GB" -ge 4 ]; then pass "Docker can use ${MEM_GB} GB of RAM"
  else warn "Docker can only use ${MEM_GB} GB of RAM" "Docker Desktop → Settings → Resources: give it at least 4 GB"; fi

  MISSING=0
  for img in $(docker compose --profile all config --images 2>/dev/null); do
    if docker image inspect "$img" >/dev/null 2>&1; then pass "Image $img"
    else fail "Image $img is missing" "Run at home: docker compose --profile all pull"; MISSING=1; fi
  done
else
  fail "Docker is not running" "Start Docker Desktop and wait until it says 'Engine running'"
fi

echo ""
echo "3. Ports (must be free, or used by our own containers)"
for port in 6789 8081 6333 5678 5432 8080; do
  if (exec 3<>/dev/tcp/127.0.0.1/$port) 2>/dev/null; then
    exec 3>&- 2>/dev/null
    if docker ps --format '{{.Ports}}' 2>/dev/null | grep -q ":$port->"; then pass "Port $port (used by a course container)"
    else warn "Port $port is used by another program" "Close that program before class (e.g. a local PostgreSQL on 5432)"; fi
  else
    pass "Port $port is free"
  fi
done

echo ""
echo "4. Disk"
FREE_GB=$(df -Pk . | awk 'NR==2 {print int($4/1024/1024)}')
if [ "$FREE_GB" -ge 10 ]; then pass "${FREE_GB} GB free disk space"
else warn "Only ${FREE_GB} GB free disk space" "Free up space: at least 10 GB is recommended"; fi

echo ""
echo "5. Ollama (Day 4)"
if command -v ollama >/dev/null 2>&1; then
  pass "Ollama installed"
  if ollama list >/dev/null 2>&1; then
    if ollama list | grep -q "^bge-m3"; then pass "Model bge-m3 downloaded"
    else fail "Model bge-m3 is missing" "Run at home: ollama pull bge-m3"; fi
    if [ "$(uname -s)" = "Linux" ] && command -v ss >/dev/null 2>&1 && ss -ltn | grep -q "127.0.0.1:11434"; then
      warn "Ollama only listens on 127.0.0.1" "Docker cannot reach it: set OLLAMA_HOST=0.0.0.0 (setup/README.md, B4 step 2)"
    fi
  else
    fail "Ollama is not running" "Start the Ollama app (Linux: sudo systemctl start ollama)"
  fi
else
  fail "Ollama not found" "Install it: https://ollama.com/download (setup/README.md, B4)"
fi

echo ""
echo "6. Course data"
if [ -f data/shop/orders.csv ]; then pass "NovaShop data found in data/shop/"
else fail "NovaShop data not found" "Run 'git pull' in the repository folder"; fi

echo ""
echo "============================================================="
echo "Result: $OK ✅   $WARN ⚠️   $FAIL ❌"
if [ "$FAIL" -eq 0 ]; then echo "🎉 Your laptop is ready! Send a screenshot of this window to the teacher."
else echo "Please fix the ❌ items (see setup/README.md → Troubleshooting) and run the check again."; fi
echo ""
