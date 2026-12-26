# Paideia

Paideia verifies teaching material once and reuses it for interactive lessons, videos, and connected playlists.

**v0.4.0**

## Skills

| Skill | Job | Primary output |
|---|---|---|
| [Episteme](skills/episteme/SKILL.md) | Verify sources, concepts, prerequisites, claims, models, exports, learner settings, and spine revisions | `.lesson/<slug>/spine/{spine.json,exports.json,review.json,model.*}` |
| [Rhapsode](skills/rhapsode/SKILL.md) | Build one verified interactive technical lesson from a verified spine | `.lesson/<slug>/html/lesson.html`, `lessons/<slug>.html` |
| [Mimesis](skills/mimesis/SKILL.md) | Plan, script, critique, narrate, sound-design, and verify one clean-frame 16:9 lesson video with Remotion | `.lesson/<slug>/video/*`, `videos/<slug>.mp4`, `videos/<slug>.srt` |
| [Epos](skills/epos/SKILL.md) | Plan and produce a connected playlist of Mimesis videos | `.lesson/<series-slug>/series.json`, `playlists/<series-slug>.md` |
| [Parable](skills/parable/SKILL.md) | Run blind critique and refinement on a lesson, video plan, or complete series at `low`/`medium`/`high`/`ultra` review effort | `.lesson/<slug>/parable/{html,video,series}/` |
| [Lexis](skills/lexis/SKILL.md) | Write, edit, and lint prose in `spec` (STE-lite), `guide` (ISO 24495-1), and `spoken` (presenter) registers | Deterministic lint report (`text` or `json`) |

## Unified workspace layout

All skills share a versioned boundary under `.lesson/<slug>/` with zero cross-skill Python imports:

```text
.lesson/<slug>/
├── manifest.json     # spine hash/revision + per-modality version, completion, stale flag
├── spine/            # Episteme-owned spine.json, exports.json, review.json, reference model
├── html/             # Rhapsode drafts (v<N>/) and canonical live html/lesson.html
├── parable/          # Per-modality html/, video/, or series/ critiques, versions, logs
└── video/            # Mimesis record.md, script.md, plan.json, timeline.json, Remotion build
```

User-facing files live at the project root under `lessons/<slug>.<ext>`, `videos/<slug>.{mp4,srt}`, and `playlists/<series-slug>.md`. Working commands resolve those paths from the project root.

## Install

### Standalone single-skill installs (`npx skills add`)

Each skill installs separately. Rhapsode and spine-linked Mimesis plans require Episteme. Epos requires Episteme, Mimesis, and Parable. Install these skills under the same skills directory so the validators can find one another.

```sh
npx skills add Akhil-Theerthala/rhapsode --skill episteme
npx skills add Akhil-Theerthala/rhapsode --skill rhapsode
npx skills add Akhil-Theerthala/rhapsode --skill mimesis
npx skills add Akhil-Theerthala/rhapsode --skill epos
npx skills add Akhil-Theerthala/rhapsode --skill parable
npx skills add Akhil-Theerthala/rhapsode --skill lexis
```

Or install all six skills from this repository at once:

```sh
npx skills add Akhil-Theerthala/rhapsode --all
```

### Repository installer (`install.sh`)

Install all six repo-owned skills to `~/.agents/skills` or a custom target directory:

```sh
./install.sh
```

Include external design and document dependency skills (`anthropics/skills`, `diagram-design`, `anatomy`):

```sh
./install.sh --with-dependencies
```

### Migration from Clear Guide Writing to Lexis

The prose skill is now `lexis`. Its directory and frontmatter name changed together. `scripts/lint_style.py` and all command options stay stable.

Existing installations keep working during migration. Rhapsode and Mimesis search trusted skill roots for `lexis` first and fall back to `clear-guide-writing`. New installs use `lexis`. To migrate an old install, run `./install.sh` or:

```sh
npx skills add Akhil-Theerthala/rhapsode --skill lexis
```

The installer preserves `<skills-directory>/clear-guide-writing` and prints its path. Update any instructions that name the old skill before retiring that directory.

### Companion skills

Mimesis routes Remotion work through `remotion-best-practices`. ElevenLabs narration and sound design use the official `text-to-speech` and `sound-effects` skills while isolating `.env` inside `scripts/narrate.py`:

```sh
npx skills add remotion-dev/skills --skill remotion-best-practices
```

## Verify and package

Run the repository checks and isolated script tests with Python 3.9 or later:

```sh
python3 scripts/check_suite.py
```

Build six `.skill` archives in `dist/`. The packager moves the retired `clear-guide-writing.skill` to `clear-guide-writing.skill.bak` if present.

```sh
python3 scripts/package_skill.py
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for the full release history.
