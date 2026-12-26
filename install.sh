#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd -P)"
root="${HOME}/.agents/skills"
with_deps=0
deps_only=0
root_set=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [options] [skills-directory]

Install Paideia skills: Episteme, Rhapsode, Mimesis, Epos, Parable, Lexis, and Akroasis.

Options:
  --with-dependencies  Also install external dependency skills
  --dependencies-only  Install external dependencies only
  -h, --help           Show this help

The default skills directory is ~/.agents/skills.
EOF
}

for arg in "$@"; do
  case "$arg" in
    --with-dependencies|--with-deps) with_deps=1 ;;
    --dependencies-only|--deps-only) deps_only=1 ;;
    -h|--help) usage; exit 0 ;;
    -*)
      printf 'Unknown option: %s\n' "$arg" >&2
      usage >&2
      exit 2
      ;;
    *)
      if [ "$root_set" -eq 1 ]; then
        printf 'Only one skills directory may be given.\n' >&2
        exit 2
      fi
      root="$arg"
      root_set=1
      ;;
  esac
done

if [ "$with_deps" -eq 1 ] && [ "$deps_only" -eq 1 ]; then
  printf 'Use --with-dependencies or --dependencies-only, not both.\n' >&2
  exit 2
fi

mkdir -p "$root"
root="$(cd "$root" && pwd -P)"
case "$root/" in
  "$repo/skills/"*)
    printf 'Choose an installation directory outside %s/skills.\n' "$repo" >&2
    exit 1
    ;;
esac

tmp=""
cleanup() {
  if [ -n "$tmp" ]; then
    rm -rf "$tmp"
  fi
}
trap cleanup EXIT

install_skill_dir() {
  local name="$1"
  local src="$2"
  local target="$root/$name"
  case "$repo/" in
    "$target/"*)
      printf 'Install target contains the source repository: %s\n' "$target" >&2
      return 1
      ;;
  esac
  if [ ! -f "$src/SKILL.md" ] || [ "$target" -ef "$src" ]; then
    printf 'Invalid source or overlapping install path: %s -> %s\n' "$src" "$target" >&2
    return 1
  fi
  if [ -e "$target" ] || [ -L "$target" ]; then
    rm -rf "$target"
  fi
  mkdir -p "$target"
  COPYFILE_DISABLE=1 tar -C "$src" --exclude='.git' --exclude='__pycache__' \
    --exclude='*.pyc' --exclude='.DS_Store' -cf - . | tar -C "$target" -xf -
  printf 'Installed %s to %s\n' "$name" "$target"
}

candidate_roots=(
  ".agents/skills"
  "$HOME/.agents/skills"
  "$HOME/.config/opencode/skills"
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.cursor/skills"
  "$HOME/.gemini/antigravity/skills"
  "$HOME/.minimax/skills"
)

existing_dependency() {
  local name="$1"
  local base
  if [ -f "$root/$name/SKILL.md" ]; then
    printf '%s\n' "$root/$name"
    return 0
  fi
  for base in "${candidate_roots[@]}"; do
    if [ "$base" = "$root" ]; then
      continue
    fi
    if [ -f "$base/$name/SKILL.md" ]; then
      printf '%s\n' "$base/$name"
      return 0
    fi
  done
  return 1
}

copy_dependency() {
  local name="$1"
  local src="$2"
  local existing
  if existing="$(existing_dependency "$name")"; then
    printf 'Dependency %s already present at %s\n' "$name" "$existing"
    return 0
  fi
  install_skill_dir "$name" "$src"
}

ensure_tmp() {
  if [ -z "$tmp" ]; then
    tmp="$(mktemp -d)"
  fi
}

clone_repo() {
  if ! command -v git >/dev/null 2>&1; then
    printf 'git is required to install dependency skills.\n' >&2
    exit 1
  fi
  git clone --depth 1 -q "$1" "$2"
}

install_core() {
  local skill
  for skill in episteme rhapsode mimesis epos parable lexis akroasis; do
    install_skill_dir "$skill" "$repo/skills/$skill"
  done
  if [ -d "$root/clear-guide-writing" ]; then
    printf 'Legacy skill preserved at %s. Update your references to lexis before retiring it.\n' "$root/clear-guide-writing"
  fi
}

install_dependencies() {
  local anthropic_skills
  local name
  local loc
  local need_anthropic

  anthropic_skills=(frontend-design canvas-design pdf docx pptx xlsx web-artifacts-builder)
  need_anthropic=0
  for name in "${anthropic_skills[@]}"; do
    if ! existing_dependency "$name" >/dev/null; then
      need_anthropic=1
    fi
  done
  if [ "$need_anthropic" -eq 1 ]; then
    ensure_tmp
    clone_repo "https://github.com/anthropics/skills.git" "$tmp/anthropics"
    for name in "${anthropic_skills[@]}"; do
      copy_dependency "$name" "$tmp/anthropics/skills/$name"
    done
  fi

  if loc="$(existing_dependency "diagram-design")"; then
    printf 'Dependency diagram-design already present at %s\n' "$loc"
  else
    ensure_tmp
    clone_repo "https://github.com/cathrynlavery/diagram-design.git" "$tmp/diagram-design"
    copy_dependency "diagram-design" "$tmp/diagram-design/skills/diagram-design"
  fi

  if loc="$(existing_dependency "anatomy")"; then
    printf 'Dependency anatomy already present at %s\n' "$loc"
  else
    ensure_tmp
    clone_repo "https://github.com/wheresryan22/anatomy.git" "$tmp/anatomy"
    copy_dependency "anatomy" "$tmp/anatomy"
  fi
}

if [ "$deps_only" -eq 0 ]; then
  install_core
fi

if [ "$with_deps" -eq 1 ] || [ "$deps_only" -eq 1 ]; then
  install_dependencies
fi
