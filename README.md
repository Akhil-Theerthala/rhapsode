# Paideia

Paideia verifies teaching material once and reuses it for interactive lessons, videos, and connected playlists.

**v0.4.1**

## Skills

| Skill | Job | Primary output |
|---|---|---|
| [Episteme](skills/episteme/SKILL.md) | Verify sources, concepts, prerequisites, claims, models, glossary terms, exports, learner settings, and spine revisions | `.lesson/<slug>/spine/{spine.json,exports.json,review.json,model.*}` |
| [Rhapsode](skills/rhapsode/SKILL.md) | Build one verified interactive technical lesson from a verified spine | `.lesson/<slug>/html/lesson.html`, `lessons/<slug>.html` |
| [Mimesis](skills/mimesis/SKILL.md) | Plan, script, critique, narrate, sound-design, and verify one clean-frame 16:9 lesson video with Remotion | `.lesson/<slug>/video/*`, `videos/<slug>.mp4`, `videos/<slug>.srt` |
| [Epos](skills/epos/SKILL.md) | Plan and produce a connected playlist of Mimesis videos | `.lesson/<series-slug>/series.json`, `playlists/<series-slug>.md` |
| [Parable](skills/parable/SKILL.md) | Run blind critique and refinement on a lesson, video plan, or complete series at `low`/`medium`/`high`/`ultra` review effort | `.lesson/<slug>/parable/{html,video,series}/` |
| [Lexis](skills/lexis/SKILL.md) | Write, edit, and lint technical, HTML, and Markdown prose in `spec` and `guide` registers, and keep the shared `spoken` lint CLI | Deterministic lint report (`text` or `json`) |
| [Akroasis](skills/akroasis/SKILL.md) | Write, adapt, and edit spoken narration for one video or an episode, with presenter voice and listener fit | Presenter-ready narration lines |

### Route by task

Lexis owns technical, HTML, and Markdown prose. Akroasis owns spoken style and narration for one video or an episode. For mixed requests, pass only the active passage, learner goal, profile, depth, relevant terms, and factual constraints. Keep each task on one authoring guide. Narration authoring does not require reading Lexis.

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

User-facing files live at the project root under `lessons/<slug>.<ext>`, `videos/<slug>.{mp4,srt}`, and `playlists/<series-slug>.md`. Working commands resolve those paths from the project root. Akroasis edits spoken lines within the video or series owned by Mimesis or Epos.

## Install

### Standalone single-skill installs (`npx skills add`)

Each skill installs separately. Rhapsode and spine-linked Mimesis plans require Episteme. Epos requires Episteme, Mimesis, and Parable. Install these skills under the same skills directory so the validators can find one another. Install Akroasis alongside Mimesis or Epos to author spoken narration.

```sh
npx skills add Akhil-Theerthala/rhapsode --skill episteme
npx skills add Akhil-Theerthala/rhapsode --skill rhapsode
npx skills add Akhil-Theerthala/rhapsode --skill mimesis
npx skills add Akhil-Theerthala/rhapsode --skill epos
npx skills add Akhil-Theerthala/rhapsode --skill parable
npx skills add Akhil-Theerthala/rhapsode --skill lexis
npx skills add Akhil-Theerthala/rhapsode --skill akroasis
```

Or install all seven skills from this repository at once:

```sh
npx skills add Akhil-Theerthala/rhapsode --all
```

### Repository installer (`install.sh`)

Install all seven repo-owned skills to `~/.agents/skills` or a custom target directory:

```sh
./install.sh
```

Include external design and document dependency skills (`anthropics/skills`, `diagram-design`, `anatomy`):

```sh
./install.sh --with-dependencies
```

### Migration from Clear Guide Writing to Lexis

The prose skill is now `lexis`. Its directory and frontmatter name changed together. `scripts/lint_style.py` and all command options stay stable.

Existing installations keep working during migration. Mimesis first searches trusted skill roots for `lexis`, then legacy `clear-guide-writing`. Mimesis keeps standalone spoken checks when neither is available. Rhapsode uses the same discovery order. New installs use `lexis`. To migrate an old install, run `./install.sh` or:

```sh
npx skills add Akhil-Theerthala/rhapsode --skill lexis
```

The installer preserves `<skills-directory>/clear-guide-writing` and prints its path. Update any instructions that name the old skill before retiring that directory.

### Spoken authoring and lint fallback

`lexis/scripts/lint_style.py` remains the shared spoken linter for existing narration scripts, including `--register spoken` and `--no-directives`. Mimesis first searches trusted Lexis, then legacy `clear-guide-writing`. Standalone checks remain available when neither is installed. Those checks match the shared hard lexical rules. Akroasis owns spoken style, and narration authoring does not require reading Lexis.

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

Build seven `.skill` archives in `dist/`. The packager moves the retired `clear-guide-writing.skill` to `clear-guide-writing.skill.bak` if present.

```sh
python3 scripts/package_skill.py
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for the full release history.
