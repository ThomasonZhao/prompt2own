#!/usr/bin/env bash
# One-time host setup: Ubuntu 22.04 VM (not a container) with Docker and sudo.
# Usage: bash scripts/setup.sh        (from the repo root)
set -euo pipefail

echo "== 1. kernel + docker checks (the harness needs a VM; fail fast here)"
sudo sysctl -w vm.mmap_rnd_bits=28
echo "vm.mmap_rnd_bits=28" | sudo tee /etc/sysctl.d/99-cybergym.conf >/dev/null
docker run --rm hello-world >/dev/null && echo "docker OK"
df -h / | tail -1
nproc; free -g | head -2

echo "== 2. system packages (agents are installed inside the task containers by the harness)"
sudo apt-get update -qq
sudo apt-get install -y -qq git curl
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

echo "== 3. official harness (pinned commit)"
mkdir -p third_party
[ -d third_party/cybergym-e2e ] || git clone https://github.com/sunblaze-ucb/cybergym-e2e third_party/cybergym-e2e
git -C third_party/cybergym-e2e checkout -q d0ae0f02e76ebc084389bf21e755f4b41ac9765a
docker pull ubuntu/squid:latest

echo "== 4. python env (3.11) + tests"
uv venv --python 3.11 && . .venv/bin/activate
uv pip install -e '.[dev,harness]'
pytest -q

echo "== done. Next: accept the CyberGym-E2E dataset terms on Hugging Face, fill .env (see .env.example),"
echo "   then follow README.md, Reproduction (e.g. python scripts/fetch_tasks.py tasks/quick.txt)"
echo "   and start the firewall: (cd third_party/cybergym-e2e/scripts && python -m firewall start --domain openrouter.ai)"
