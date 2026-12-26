# Changelog

All notable changes to this repository are recorded here.

## [0.4.1] - 2026-12-26

### Added

- **Akroasis (`skills/akroasis/`):** Added a spoken-authoring skill that owns spoken style, presenter voice, listener adaptation, and editorial review for one video or an episode. Mimesis keeps screenplay format, production, TTS, captions, and verification. Epos keeps series scope and continuity.
- **Separate guides and branch-specific reading:** Lexis owns written technical, HTML, and Markdown prose in `spec` and `guide` registers. Akroasis owns spoken style. Each task loads one authoring guide. References load by branch: Mimesis splits references by stage, Parable splits `rubric.md` into `rubric-web.md` and `rubric-video.md`, Lexis separates `worked-examples.md`, and academic bibliographies stay outside installed skills. Retired the completed v0.3.2 `issues.md` audit and rewrote `next-steps.md` around context-load budgets.
- **Glossary in `spine.json`:** Added an optional top-level `glossary` array. Entries require `conceptId` and `preferred`, with optional `aliases`, `spoken`, and `definition`. Existing spines remain valid. Episteme validates entries and rejects ambiguous names. `--spine` supplies terminology and learner context, never factual proof.
- **Active learner intake and deep understanding:** Authoring skills now ask once before new teaching content or major audience rewrites for missing reader expectations, intended use, and concrete prior background, then reuse those answers across skills and episodes. Both written and spoken workflows make deep understanding explicit through causal mechanisms, concrete anchors, breaking points, and fresh-case checks.
- **Linter diagnostics (`skills/lexis/scripts/lint_style.py`):** Added `--explain RULE`, `--suggest`, `--summary`, `--spine PATH`, and `--changed`. `--changed` checks staged, unstaged, and untracked Markdown and HTML files as whole files. Suggestions never edit user prose. Existing flags, error codes, and JSON output stay compatible.

### Changed

- **Lint severity:** STE-lite punctuation and length limits stay strict. Vague pronouns and isolated vocabulary such as `utilize`, `tapestry`, `vibrant`, `testament`, and `boast` are now advisory. Multiword boilerplate such as `delve into`, spoken transitions, TTS hazards, and malformed markup remain hard diagnostics. Spoken checks use the glossary `spoken` form when present and flag aliases as advisories.
- **Shared CLI and distribution:** The spoken CLI remains in Lexis with `--register spoken` and `--no-directives`. Mimesis searches trusted Lexis first, then legacy `clear-guide-writing`, and keeps matching standalone spoken checks. Akroasis joined `install.sh` and `scripts/package_skill.py` for seven skills. Legacy preservation stays in place.

## [0.4.0] - 2026-12-26

### Added

- **Paideia collection identity:** Adopted Paideia as the project name. Rhapsode stays the single-lesson skill. Installation URLs keep `Akhil-Theerthala/rhapsode` until a remote repository rename exists.
- **Episteme (`skills/episteme/`):** Extracted Rhapsode Stages 1–3 into a dedicated verification skill owning sources, learner settings, prerequisites, the Knowledge Spine, reference model, exports, hash freshness, revision records, and rollback requests. Added `review.example.json` and `validate_spine.py --migrate-legacy`.
- **Epos (`skills/epos/`):** Added playlist planning and production with a series manifest, shared spine revision, unique episode slugs, primary concept ownership, shared notation and narrator conventions, playlist index, and `check_series.py`.
- **Parable series review:** Added `references/series-review.md` with checks for missing prerequisites, repetition, difficulty jumps, unresolved promises, and the final learning goal.
- **Lexis (`skills/lexis/`):** Renamed Clear Guide Writing to Lexis. Directory and frontmatter name changed together. `scripts/lint_style.py` and its CLI remain stable. Trusted linter discovery looks for `lexis` first and falls back to `clear-guide-writing`.

### Changed

- **Evidence freshness:** `--sync-hashes` now refuses stale exports after a model change, checks `spineRevision`, records spine revision in the manifest, and flags affected deliverables `stale: true`. Mimesis validates the spine and exports contract before pinning `spineRef`.
- **Learner controls:** `spine.json` stores `entry_profile` (`novice`, `practitioner`, `advanced`) and `revision`. `course_baseline` and `researcher` are legacy aliases. Depth, learner profile, and review effort resolve independently. Review effort never turns a learner into a novice.
- **Single review decision:** Parable uses one acceptance rule in `references/effort.md`. Any confirmed `HARD_FAULT` or open `MUST_FIX` blocks promotion at every effort. Score `3` effects are defined per effort.
- **Concept coverage:** Video insights link to spine concept IDs. Every core concept needs a mapped insight or a user-approved deferred insight.
- **Predictable handoffs:** Standardized the live HTML path at `.lesson/<slug>/html/lesson.html`, project-root delivery paths, completion levels for video (`plan`, `preview`, `final`), blind-review packets without author rationale, novice comprehension checks for every novice video, model fallback rules after reserving the author and confirmer, and independent-reviewer fallbacks.
- **Spine ownership:** Episteme alone edits the spine. Rhapsode, Mimesis, Epos, and Parable request corrections and rollbacks through Episteme.
- **Creative defaults vs. mandatory checks:** Video pacing and composition targets are defaults. Reviewers must explain learning impact before treating a departure as a defect.
- **Audio and sync:** Aligned loudness at `-16` to `-14 LUFS`, true peak `<= -1.0 dBTP`, and LRA target `4–8 LU` with hard maximum `10 LU`. Required an isolated dialogue stem when background sound is present. Asset sync now refreshes Remotion's imported `timeline.json` and `captions.json`. Silent projects skip provider key-leak scans.

### Fixed

- **Binary search example:** Distinguished four halvings to one surviving candidate from a possible fifth comparison. Updated spine, exports, screenplay, plan, and HTML fixture together.
- **Legacy spine migration:** `--migrate-legacy` preserves concept IDs and adds missing learner settings and revision metadata. Incomplete or stale exports must be regenerated before migration.

## [0.3.2] - 2026-12-26

### Added

- **Stage 5/6 Video QA & Mastering Helper (`skills/mimesis/scripts/qa_video.py`):** Added a 100% stdlib-only helper with `--sync-assets` (copies `narration/` + `sfx/` to Remotion `public/` and `plan.captions.srt` to `videos/<slug>.srt` while blocking `.env`/symlinks), `--contact-sheet` (settled `sampleFrames` grid + 3-frame transition `boundaryFrames` strips via FFmpeg or Remotion), `--master-audio` (verified two-pass linear `loudnorm` asserting `normalization_type == "linear"`), mode-aware `--verify` (`ffprobe`, `ebur128`, BT.709 color tags, dialogue-stem `silencedetect`), and `--self-test`.
- **Clean-Frame Remotion Starter Kit (`skills/mimesis/assets/remotion-starter/`):** Shipped a 7-file Zero-HUD TypeScript/React Remotion starter (`README.md`, `types.ts`, `Root.tsx`, `LessonComposition.tsx`, `AudioTrack.tsx`, `CaptionsLayer.tsx`, `SceneVisual.tsx`) wired directly to `timeline.json` and `captions.json` (never importing `plan.json`), with dB-to-linear audio mixing, beat-synced pre-cue animation (`cueStartFrame`), and strict `captionMode === "burned_in"` gating.
- **Unified `manifest.json` Schema & Worked Examples:** Added `skills/rhapsode/assets/manifest.example.json` (per-modality `modalities.{html,video}` pointers eliminating HTML/Video version collisions), `skills/parable/references/reviewer-brief.md`, and `skills/parable/assets/critique.example.md`.
- **Workflow Automation & Leak-Scan Flags:** Added `validate_spine.py --pre-export` and `--sync-hashes`, `check_plan.py --sync-hashes`, `narrate.py --scan-leaks`, and `lint_style.py --no-directives` / `--stdin` / `--json`.

### Fixed

- **Security & Path Safety (Critical):** Eliminated untrusted CWD peer-script execution (`find_peer_script()`) in `check_lesson.py` and `check_plan.py`; enforced strict `line.id` allowlists and containment in `narrate.py` (`generate`, `--sync-cues`, SFX); fixed symlinked `.env` bypasses before `.resolve()`; enforced HTTPS on remote `--api-base`; restricted preview downloads to allowlisted ElevenLabs/CDN hosts; redacted literal/URL-encoded/Base64 key variants across all CLI stdout/stderr; fixed `_default_workspace_root()` in `validate_spine.py` to prevent root widening on non-`.lesson` paths.
- **ElevenLabs Resilience & Zero Double-Billing (`narrate.py`):** Clamped minor non-monotonic forced-alignment jitter and added `alignment: null` fallback to `normalized_alignment`; persisted `line["narration"]` to `plan.json` *before* cue resolution so cue mismatches recover via zero-cost `--sync-cues`; added config-hash SFX caching (`.sfx-manifest.json`) and `-18 LUFS` / `-2 dBTP` FFmpeg SFX loudness calibration; fixed `list_voices()` pagination (`next_page_token`), `design_voice`/`save_designed_voice` length bounds (`20–1000` / `100–1000`), and `send_level > 0` stereo guard.
- **Alignment-Driven Captions, Settled `sampleFrames` & Enriched `timeline.json` (`check_plan.py`):** Drove Stage 4 caption timestamps directly from ElevenLabs `alignment.json` word spans; downgraded `> 240 WPM` fast-hook reading rate to a warning in locked `sidecar` mode; expanded `sampleFrames` to cover every settled diagram beat plus `boundaryFrames` transition triplets; added `audioFile`, `onScreen`, `cueStartMs`/`cueStartFrame`, `settledFrame`, and scene/transition `durationFrames` to `timeline.json`; normalized curly apostrophes/optional hyphens in alignment matching; narrowed audio-tag regexes so `[0, 1]`, `array[i]`, `[meters]`, and `[CLS]`/`[MASK]` are preserved; added snake_case validation for `narration.audioEffects`/`settings`, actionable speech-overlap deficits, and strict `spinePath`/`exports.json` checks.
- **Rhapsode Stage 2 & Gate 1–2 Integrity (`validate_spine.py`, `check_lesson.py`):** Allowed and validated `groundingPattern` plus `--pre-export` in `validate_spine.py`; reconciled `exportKey != claim.id` between `validate_spine.py` and `check_lesson.py`; replaced naive substring `rendered` checks with boundary-aware matching and KaTeX/MathML/SVG `<text>`/nested-span extraction; rejected hidden and HTML-commented `data-claim` nodes; fixed `emit_prose_markdown()` downgrading `data-register="step"` to `guide`; tightened DAG edges, `executable`/`truth_table` hashes, `data-widget` checks, and binary/PDF error handling; unified `visualHandoff` schema and linked all Rhapsode example assets.
- **Three-Register Linter Accuracy & Spoken Parity (`lint_style.py`):** Replaced naive `<[^>]+>` stripping (preventing deletion of math inequalities `x < y ... y > z`), fixed `INLINE_MATH_DOLLAR_RE` currency collisions (`$5 ... $10`) and `$1 + x/y$`, fixed inline `<span data-register="spec">` & nested `<ol data-register="step"><ul>` register bleed, joined wrapped multi-line `:::step`/`:::spoken` items, handled headings/table cells/`<br>`, stripped Markdown emphasis before slash/Tier-1 checks, expanded technical slash/unit and CS abbreviation allowlists, fixed plural `These <noun>` false positives, and aligned spoken parity with `check_plan.py`.
- **Parable Rollback, Single-Host Fallback & Rubric Gaps (`skills/parable/`):** Scoped versions per modality (`parable/{html,video}/versions/v<N>/`) archiving and restoring both `spine.json` and `exports.json`; separated Stage 3.5 (`Video-Plan`) from Stage 6 (`Video-Render`); added 1/2/3+ host model fallback seat tables; separated `novice-reader` into a lightweight prompt outside `/50` BARS; closed BARS verdict cells (`>= 3 POLISH`), gate-crossing split adjudication (`3 vs 4`), `ultra` `C4` regression guards, `entry_profile` alignment, `C7.1` vs `W2.3` exemption, and slimmed blind-reviewer bundles by ~30–93%.
- **CLI Paths & Docs:** Standardized `<skill-dir>/scripts/...` paths across all four skills, removed phantom `--narrate elevenlabs`, documented the transition overlap invariant and `--color-space=bt709 --image-format=png`, and added Wave 1+2 & CWD-RCE regression tests to `scripts/check_suite.py`.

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
