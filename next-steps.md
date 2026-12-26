# Paideia roadmap and agent-load plan

This file tracks Paideia after **v0.4.1**. Historical v0.3.2 audit notes and v0.4.0 release details remain in git history and [CHANGELOG.md](CHANGELOG.md).

## Current state (v0.4.1)

Paideia ships seven skills with clear single-owner boundaries:

| Skill | Owns | `SKILL.md` size |
|---|---|---:|
| **Episteme** | Sources, learner settings, prerequisites, Knowledge Spine, glossary, models, exports, revisions | 10,251 B |
| **Rhapsode** | Single interactive HTML lesson planning, pedagogy, build, and web verification | 9,489 B |
| **Mimesis** | Single video screenplay format, motion plan, captions, TTS/SFX, Remotion build, delivery | 15,992 B |
| **Epos** | Multi-episode series scope, order, concept assignments, shared conventions, playlist index | 8,754 B |
| **Parable** | Blind critique, council adjudication, regression guards, and series review | 13,701 B |
| **Lexis** | Written technical, Markdown, and HTML prose (`guide`, `spec`, `step`) plus shared lint CLI | 3,991 B |
| **Akroasis** | Spoken narration, presenter voice, listener adaptation, delivery cues, series voice continuity | 3,868 B |

### Completed in v0.4.1

- [x] Split written prose (`lexis`) from spoken narration (`akroasis`) so no task loads both guides.
- [x] Added one-time active learner intake and observable deep-understanding moves across authoring skills.
- [x] Added optional `glossary` validation in `spine.json` and `--explain`, `--suggest`, `--summary`, `--spine`, and `--changed` in `lint_style.py`.
- [x] Split Mimesis references by stage, split Parable rubrics by modality (`rubric-web.md`, `rubric-video.md`), moved Lexis worked examples on demand, and kept academic research bibliographies out of installed skills.
- [x] Enforced 4 KiB `SKILL.md` budgets on `lexis` and `akroasis` and verified non-SOTA model behavior (`hy4-flash-free`, `mimo-v2.6-flash-free`, `muse-ember-1.1-free`, `deepseek-flash`).

## Primary goal: minimize agent context load

Context is a finite resource, especially on smaller and faster models (`deepseek-flash`, `hy4-flash`, `savant`). Every always-loaded byte and every unconditional reference read increases drift and wastes instruction budget.

### 1. Shrink always-loaded `SKILL.md` entry points

`lexis` and `akroasis` stay under 4 KiB. The five older skills still load 8.8 KiB to 16.0 KiB on every invocation.

- [ ] Reduce `mimesis/SKILL.md` (16.0 KiB) below 8 KiB by moving workspace schemas and stage-option details into stage references.
- [ ] Reduce `parable/SKILL.md` (13.7 KiB) below 7 KiB by keeping only the state machine and branch pointers in `SKILL.md`.
- [ ] Reduce `episteme/SKILL.md` (10.3 KiB), `rhapsode/SKILL.md` (9.5 KiB), and `epos/SKILL.md` (8.8 KiB) below 7 KiB without losing explicit stop-and-ask or completion gates.
- [ ] Keep every skill's YAML description concise so aggregate always-loaded metadata stays below 1,550 characters.

**Done when:** Every `SKILL.md` is self-sufficient for intake and routing, loads only branch-relevant references, and fits within an explicit byte cap.

### 2. Remove duplicated policy text across skills

Shared rules currently repeat across four or five skills, inflating context and risking drift.

- [ ] Give `entry_profile`, `depth`, and `review_effort` definitions one canonical home in Episteme, leaving one-line pointers in downstream skills.
- [ ] Trim repeated learner-intake wording in downstream skills (`rhapsode`, `mimesis`, `epos`) so only entry points carry full question templates.
- [ ] Trim oversized references where branches still bundle unrelated rules: `akroasis/references/listening-pass.md` (14.3 KiB), `mimesis/references/elevenlabs-narration.md` (13.0 KiB), and `parable/references/protocol.md` (12.2 KiB).

**Done when:** Each shared policy lives in one file and every branch loads only the rules that change its decisions.

### 3. Automate path-level context budgets and non-SOTA checks

Byte counts do not measure quality, so pair load limits with behavioral tests.

- [ ] Extend `scripts/check_suite.py` with per-skill `SKILL.md` ceilings and scripted path budgets for common tasks (Lexis lint, Akroasis edit, Rhapsode new and edit, Mimesis plan, silent, and narrated, Epos resume).
- [ ] Add a repeatable behavioral probe script for non-SOTA models checking four paths: incomplete brief stops and asks, complete brief skips intake and teaches causally, skip-intake uses provisional assumptions, and narrow edits bypass intake without cross-skill reads.
- [ ] Re-run probes on `subq-savant-1.5` once provider quota is available.

**Done when:** Regressions in either context load or non-SOTA instruction following fail automated checks before release.

### 4. End-to-end media validation and migration cleanup

- [ ] Run a full live ElevenLabs TTS plus Remotion render and `qa_video.py` audit on a sample lesson video to verify real audio, captions, and leak scans end to end.
- [ ] Retire legacy `clear-guide-writing` discovery fallbacks and `course_baseline`/`researcher` aliases once existing installations migrate.
- [ ] Decide whether to rename the remote GitHub repository from `rhapsode` to `paideia` and update `npx skills add` URLs together.

**Done when:** Live audio and video pipelines pass deterministic and human gates, and legacy shims are cleanly retired.
