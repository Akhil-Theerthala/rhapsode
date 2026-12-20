#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
root="${1:-${HOME}/.agents/skills}"

for skill in rhapsode parable; do
  src="$repo/skills/$skill"
  target="$root/$skill"
  rm -rf "$target"
  mkdir -p "$target"
  cp "$src/SKILL.md" "$target/SKILL.md"
  cp -R "$src/references" "$target/references"
  cp -R "$src/assets" "$target/assets"
  printf 'Installed %s to %s\n' "$skill" "$target"
done
