#!/usr/bin/env bash
# Creates a fresh demo working directory from demos/start and pre-downloads everything,
# so nothing is downloaded on stage.
#   ./demos/setup.sh [dir]        (default: ~/allium-demo; an existing dir is replaced)
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
dir="${1:-$HOME/allium-demo}"

rm -rf "$dir"
cp -r "$repo/demos/start" "$dir"
cd "$dir"
git init -q
git add -A
git commit -qm "start" --no-gpg-sign

echo "Pre-downloading the Scala dependencies…"
scala-cli compile --test . > /dev/null

echo "Pre-downloading the pinned allium CLI (by running example 01)…"
(cd "$repo/examples/01-plan" && scala-cli run . > /dev/null)

cli="$(ls -d "$HOME"/.cache/allium-cli/*/allium | sort -V | tail -1)"
echo
echo "Ready: $dir"
echo "allium on PATH: $(allium --version 2>/dev/null || echo 'none')"
echo "pinned CLI:     $("$cli" --version)"
echo "If the PATH one is missing or older than the pinned one, Claude Code uses the wrong CLI."
echo "Update it (brew upgrade allium / cargo install allium-cli --force) or link the pinned one:"
echo "  ln -sf $cli ~/.local/bin/allium"
