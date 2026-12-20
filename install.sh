#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
target="${1:-${HOME}/.config/opencode/skills/rhapsode}"

mkdir -p "$(dirname "$target")"
rm -rf "$target"
mkdir -p "$target"
cp "$repo/SKILL.md" "$target/SKILL.md"
cp -R "$repo/references" "$target/references"
cp -R "$repo/assets" "$target/assets"

printf 'Installed Rhapsode to %s\n' "$target"
