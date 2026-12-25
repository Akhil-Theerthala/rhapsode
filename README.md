# Rhapsode, Parable, Mimesis, and Clear Guide Writing

Rhapsode builds one verified interactive lesson and canonical Knowledge Spine. Parable critiques and refines lessons or video plans with an evidence-first rubric. Mimesis turns one verified spine or brief into a captioned or narrated Remotion lesson video. Clear Guide Writing enforces three clean prose registers (`spec`, `guide`, `spoken`) with a zero-false-positive deterministic linter.

**v0.3.2**

## Skills

| Skill | Job | Primary Output |
|---|---|---|
| [Rhapsode](skills/rhapsode/SKILL.md) | Build one verified interactive technical lesson from papers, slides, notes, or a brief | `.lesson/<slug>/spine/{spine.json,exports.json}`, `lessons/<slug>.html` |
| [Parable](skills/parable/SKILL.md) | Run an iterative critique-and-refinement loop (`low`/`medium`/`high`/`ultra`) on a Rhapsode lesson or Mimesis video plan | `.lesson/<slug>/parable/{html,video}/{versions,critiques,checkpoint.md}` |
| [Mimesis](skills/mimesis/SKILL.md) | Plan, script, critique, narrate, sound-design, and verify one clean-frame 16:9 lesson video with Remotion (`qa_video.py` + starter kit) | `.lesson/<slug>/video/*`, `videos/<slug>.mp4`, `videos/<slug>.srt` |
| [Clear Guide Writing](skills/clear-guide-writing/SKILL.md) | Write, edit, and lint technical prose across `spec` (STE-lite), `guide` (ISO 24495-1), and `spoken` (presenter) registers | Deterministic lint report (`text` or `json`) |

## Unified Workspace Layout

All skills share a clean, versioned data boundary under `.lesson/<slug>/` with zero cross-skill Python imports:

```text
.lesson/<slug>/
├── manifest.json     # per-modality activeVersion pointers (html, video) + spine SHA-256
├── spine/            # Rhapsode-owned spine.json, exports.json, executable reference model
├── html/             # Rhapsode interactive HTML build & verification evidence
├── parable/          # Per-modality html/ and video/ versions/, critiques/, iteration-log.md
└── video/            # Mimesis record.md, script.md, plan.json, timeline.json, Remotion build
```

Delivered user-facing files live at `lessons/<slug>.<ext>` and `videos/<slug>.{mp4,srt}`.

## Install

### Standalone single-skill installs (`npx skills add`)

Every skill directory under `skills/` is 100% self-contained and conforms to the [Agent Skills Open Specification](https://agentskills.io/specification):

```sh
npx skills add Akhil-Theerthala/rhapsode --skill rhapsode
npx skills add Akhil-Theerthala/rhapsode --skill parable
npx skills add Akhil-Theerthala/rhapsode --skill mimesis
npx skills add Akhil-Theerthala/rhapsode --skill clear-guide-writing
```

Or install all four skills from this repository at once:

```sh
npx skills add Akhil-Theerthala/rhapsode --all
```

### Repo installer (`install.sh`)

Install all four repo-owned skills to `~/.agents/skills` (or a custom target directory):

```sh
./install.sh
```

Include external design/document dependency skills (`anthropics/skills`, `diagram-design`, `anatomy`):

```sh
./install.sh --with-dependencies
```

### Companion skills for Mimesis

Mimesis routes Remotion mechanics through `remotion-best-practices` (plus a bundled Clean-Frame starter kit in [remotion-starter](skills/mimesis/assets/remotion-starter/README.md) and automated mastering/QA via `scripts/qa_video.py`). When ElevenLabs narration or sound design is enabled (`scripts/narrate.py --env-file /path/to/.env`), Mimesis references the official ElevenLabs `text-to-speech` and `sound-effects` skills while isolating `.env` inside `scripts/narrate.py`:

```sh
npx skills add remotion-dev/skills --skill remotion-best-practices
```

## Verify & Package

Run the repo-wide CI parity and isolated standalone portability suite (stdlib-only, `< 2 s`):

```sh
python3 scripts/check_suite.py
```

Build standalone `.skill` archives in `dist/`:

```sh
python3 scripts/package_skill.py
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for the full release history.
