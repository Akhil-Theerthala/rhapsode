# Changelog

All notable changes to this repository are recorded here.

## [0.2.1] - 2026-12-25

### Added

- Added a critique gate between Stages 3 and 4. Self-critique, a fresh-context reviewer, another model, Parable, or the user reviews the planning package before voice lock and video build. Findings carry severity, target IDs, evidence, and resolutions, and the loop records outcomes in `record.md`.
- Added `references/critique.md` and a critique log to the narrative record template.

### Changed

- Updated Mimesis routing, verification, effort, and the narrative record for the critique gate.
- Refined Mimesis documentation after a self-critique pass. Fixed the timing-change rerun order in routing and aligned critic terminology across the skill.

## [0.2.0] - 2026-12-25

Changes since v0.1.3.

### Added

- Added Mimesis, a third core skill that turns a verified content scope into a captioned or narrated lesson video built with Remotion.
- Added six gated Mimesis stages: narrative and source coverage, screenplay, chapter and continuity plan, voice and caption lock, Remotion build, and verification and delivery.
- Added low, medium, and high Mimesis effort levels aligned with Parable content scopes. Low covers every core insight across supplied resources, effort sets no video length limit, and production quality stays constant across levels.
- Added source coverage matrices, chapter checks, machine-checked insight and promise registries, procedure cards, persistent reference panels, notation contracts, and promise ledgers.
- Added a version 2 plan schema with derived timing, explicit line roles, holds, cue landing, transition carriers, audio bridges, sample frames, and safe caption generation.
- Added `check_plan.py` with plan, lock, and deliver stages, script order checks, spoken prose checks, timeline derivation, caption generation, alignment cue validation, provenance checks, and self-tests.
- Added `narrate.py` for optional ElevenLabs narration. The helper reads the user-named `.env` file in its own process with no secret exposure to the agent transcript. The helper supports resumable generation, request stitching, voice samples, WAV wrapping for PCM output, cue sync, and key-leak scanning.
- Added verification gates that separate agent-executable checks from user sign-off and require provisional status when listening or final-watch review is missing.
- Added matched example artifacts: `plan.example.json` and `script.example.md`.

### Changed

- Replaced the single-idea video model with one through-line, multiple chapters, and a check inside every chapter.
- Removed all runtime targets and minute-based beat limits. Video length now follows content coverage and derived timing.
- Updated README to cover Rhapsode, Parable, and Mimesis and set the release version to v0.2.0.
- Updated `install.sh` to install Mimesis alongside Rhapsode and Parable.
- Moved the packaging utility to `scripts/package_skill.py` and included Mimesis in `.skill` archives.
- Cleaned the repository for publishing by removing internal development history, evaluation artifacts, research notes, and forward-planning notes from the package tree. Historical files remain available in git history.

### Fixed

- Fixed caption generation for balanced cue chunks, fast speech, shortened holds, transition midpoints, video end boundaries, caption subdirectories, and long tokens.
- Fixed narration retry safety, partial-plan editing, stale cue timing after cue edits, request-id header capture, key scan pruning, and secret handling.
- Fixed plan validation crashes on malformed types, nested field typos, negative audio bridge windows, and deferred insights mapped to chapters. Fixed numeric verbalization false positives and output path resolution.
