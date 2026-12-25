# Changelog

All notable changes to this repository are recorded here.

## [0.3.0] - 2026-12-26

### Added

- **Unified Knowledge Spine IR (`.lesson/<slug>/spine/`):** Added `skills/rhapsode/scripts/validate_spine.py`, `skills/rhapsode/assets/spine.example.json`, and `skills/rhapsode/assets/exports.example.json` enforcing source SHA-256 provenance, concept DAG acyclicity, entry-state grounding, 1:1 symbol bijection with ElevenLabs-safe `spokenForm`, hedged atomic claims, optional `visualHandoff`, and bidirectional `spine.json` ↔ `exports.json` parity.
- **Deterministic Web Lesson Verifier (`check_lesson.py`):** Added `skills/rhapsode/scripts/check_lesson.py` checking `data-claim` bindings against `exports.json`, blocking external runtime URLs while permitting citation links and SVG namespaces, verifying no-JS static fallbacks, WCAG 2.2 live regions (`role="status"`/`aria-live`) and `prefers-reduced-motion`, and running `clear-guide-writing/scripts/lint_style.py` via portable subprocess discovery with graceful standalone degradation.
- **Repo CI Parity & Standalone Portability Suite (`scripts/check_suite.py`):** Added a stdlib-only 6-suite validator verifying Agent Skills spec compliance and budgets, skill-root link containment and zero cross-skill imports, `install.sh`/`package_skill.py` parity, cross-skill schema/enum/Tier-1 slop parity, golden `spine.example.json` → `plan.example.json` / HTML integration, and isolated single-skill `--self-test` execution with empty `HOME`.
- **Native `ultra` effort & `spinePath` in Mimesis:** Added `ultra` effort (zero-background analogy ladder + novice-viewer check) and optional `spinePath` linking `plan.json` directly to Rhapsode's `spine.json` + `exports.json` without cross-skill Python imports.
- **ElevenLabs audio-effects discovery:** Added `--list-audio-effects` (`GET /v1/audio-effects/catalog`), optional `narration.languageCode`, and per-asset SFX `modelId` overrides in `skills/mimesis/scripts/narrate.py`.

### Changed

- **Three-Register `clear-guide-writing` v2:** Unified prose rules around `spec`/`step` (ASD-STE100 Issue 9), `guide` (ISO 24495-1:2023), and `spoken` (presenter voice) with stdlib `HTMLParser` `data-register` extraction, `--register` / `--format json` / `--self-test` CLI support, domain-agnostic examples, and zero-false-positive Tier-1 vs. `--pedantic` Tier-2 slop lists (moving technical collisions like `utilization`, `underscore`, `landscape`, `pivotal`, and `leverage` out of hard errors).
- **Evidence-First Parable Rubric (Core-7 + `W1–W3` / `V1–V3`):** Upgraded `skills/parable/` to binary evidence checks before anchored 0–5 BARS scoring, a compact 10-code defect vocabulary (`HARD_FAULT | MUST_FIX | POLISH`), `>= 2 pt` council disagreement adjudication, per-round regression guards with `manifest.json` `activeVersion` rollback, unified Web + Video-Plan support, and explicit `PROVISIONAL` capping for human-only video audio/watch taste.
- **Empirical Rhapsode Pedagogy & Verification:** Upgraded `skills/rhapsode/` with the 4-branch Pedagogical Pattern Decision Tree (`REFUTATION_POE` gated on genuine misconceptions, `CONTRASTING_CASES`, `WORKED_TO_FADED`, `DIRECT_GROUNDING`), ICAP >= Constructive widget/check standards, decoupled `depth` (Webb DOK) × `entry_profile` (Expertise Reversal guard), Web Adapter design routing, Adaptive Model Test Regimes, and WCAG 2.2 real-browser checks.
- **Unified `.lesson/<slug>/{spine,html,parable,video}/` & `install.sh`:** Consolidated workspace layout across skills, moved `clear-guide-writing` into `install.sh`'s `install_core()` (matching `scripts/package_skill.py`), added `.agents/skills` and `~/.cursor/skills` to `candidate_roots`, tightened all 4 `SKILL.md` descriptions (`<= 280` chars) with a shared positive leading-word lexicon, and updated Mimesis visual/audio references for ITU-R BT.709 4:2:0 strokes, EBU R 95 title safe, two-pass `loudnorm`, and `10^(dB/20)` Remotion volume scaling.

### Fixed

- **Agent Skills Open Spec & Standalone Portability:** Fixed `skills/clear-guide-writing/SKILL.md` frontmatter `name` (`Clear Guide Writing` → `clear-guide-writing`), removed root-escaping `../rhapsode/SKILL.md` in `skills/parable/SKILL.md` and upward `../assets/checkpoint.md` chain in `skills/parable/references/effort.md`.
- **ElevenLabs SFX & Stitching Bugs (`narrate.py`):** Fixed SFX endpoint (`POST /v1/sound-effects` → `POST /v1/sound-generation`), added 25-minute `requestId` expiry fallback to `previous_text`/`next_text`, stripped `use_speaker_boost` on `eleven_v4`/`eleven_v4_turbo`, and adjusted default `roomTone.volumeDb` to `-22`.
- **Strict Clean Frame (`check_plan.py`):** Removed legacy `chrome: "minimal"` from `CHROME_MODES` (strictly `{"none"}`) while preserving `SOUND_DESIGN_MODES = {"minimal", "off"}`.

## [0.2.2] - 2026-12-26

### Added

- **ElevenLabs voice discovery, Voice Design v4, and SFX v3 in `narrate.py`:** Added secret-safe `--list-voices`, `--search-voices` (with free `--download-previews`), `--add-voice`, `--design-voice` (`eleven_ttv_v4`), `--save-designed-voice`, standalone `--sample-text`, `--generate-sfx` / `--sfx-prompt` (`eleven_text_to_sound_v3` looping room tone and micro-SFX), `narration.audioEffects` passthrough, free-plan `402` pre-made voice guidance, and sandbox-safe in-process `--self-test`.
- **ElevenLabs skill routing:** Wired Mimesis directly to the official `text-to-speech` and `sound-effects` skills while preserving strict `.env` isolation through `scripts/narrate.py`.
- **Plan schema v3 (`check_plan.py`):** Added top-level `presentation` (`chrome: "none" | "minimal"`, `captionsMode: "sidecar" | "burned"`, `styleBrief`), optional `soundDesign` (`mode`, `roomTone`, `kit`, `sfxEvents` in `timeline.json`), multi-cue `cues[]` & nullable `cue`, `delivery` and `visualBeat` fields, `transitionIn.allowSpeechBridge`, `--write-script`, `@remotion/captions`-compatible `captions.json` fields (`timestampMs`, `confidence`), and craft warnings (static visual droughts `>7s`, `>2` SFX/scene, `>35%` dead-air).
- **Evidence-backed lesson-video craft:** Integrated Vinh Giang's five vocal foundations, cold-open/curiosity-loop/resonant-ending structure, Mayer's cognitive multimedia principles, 1080p/mobile typography floors (`>= 28-32 px`), 4-7s visual rhythm, and four-tier audio mixing (continuous studio room tone + restrained tactile micro-SFX + `-14` to `-16 LUFS`, `LRA 4-8 LU`).

### Changed

- **Clean Frame / Zero-HUD default:** Replaced forced burned-in captions, persistent reference panels, and procedure cards with `chrome: "none"`, `captionsMode: "sidecar"` default when narrated, `onScreen: ""` default, progressive on-canvas reveals, and explicit Gate 3 visual bans on progress bars, clocks, `CAPTIONS ON` badges, scene/chapter counters, and boxes-inside-boxes dashboard layouts.
- **Presenter voice over manual prose:** Decoupled spoken narration from `clear-guide-writing` strict manual mode (`lint_style.py --pedantic`) in favor of `check_plan.py`'s built-in spoken check (allowing contractions, `This/That/It`, em dashes, ellipses, short punches, and `[audio tags]` in `ttsText` while blocking AI-slop clichés, semicolons, slash tokens, and raw SSML).
- **Consolidated Mimesis references (7 → 4):** Replaced `effort.md`, `narrative-and-script.md`, `scenes-and-continuity.md`, `narration-and-timing.md`, `routing.md`, `critique.md`, and `verification.md` with `script-and-story.md`, `visuals-and-motion.md`, `narration-and-captions.md`, and `critique-and-verification.md`; trimmed `narrative-record.md` and rewrote `script.example.md` and `plan.example.json` in energetic presenter style.

### Fixed

- Fixed ElevenLabs request stitching in `narrate.py`: persisted `requestId`, preserved stitching across skipped lines, added `next_text` / `next_request_ids` lookahead, reset boundaries on chapter changes and `scene.reset`, guarded model-specific `voice_settings` (`eleven_v4` vs `eleven_v3`), sanitized `HTTPError` detail messages with key redaction, honored `Retry-After`, and fixed `O(N^2)` re-hashing.
- Fixed fast-speech caption validation self-contradiction in `check_plan.py` (short punchline duration floor and `240 WPM` hard ceiling) and stripped `[audio tags]` during cue counting and alignment matching with `normalized_alignment` fallback.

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
