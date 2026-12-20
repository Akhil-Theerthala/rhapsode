#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
target="${1:-${HOME}/.agents/skills/rhapsode}"

mkdir -p "$(dirname "$target")"
rm -rf "$target"
mkdir -p "$target"
cp "$repo/skills/rhapsode/SKILL.md" "$target/SKILL.md"
cp -R "$repo/skills/rhapsode/references" "$target/references"
cp -R "$repo/skills/rhapsode/assets" "$target/assets"

printf 'Installed Rhapsode to %s\n' "$target"
