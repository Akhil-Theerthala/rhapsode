# Mimesis Workflow Architecture

Research date: 24 December 2026. Repository state: commit `e3f0c1c` of `lesson-making-skill`. Remotion guidance: installed `remotion-best-practices` at `/Users/silver/.agents/skills/remotion-best-practices`, version `4.0.551`. Line citations use `path` L<start>-<end>. Repository paths are relative to `/Users/silver/Documents/Repos/lesson-making-skill/`.

Evidence base: all files in `skills/rhapsode` and `skills/parable`, `skills/clear-guide-writing/SKILL.md` and `references/style-guide.md`, `README.md`, `install.sh`, `development/README.md`, `development/scripts/package_skill.py`, `development/scripts/validate_lesson.py`, `development/decisions.tsv`, `development/next-step-plan.md`, the installed Remotion skill router and its create, markup, audio, captions, render, studio, and interactivity references, and the ElevenLabs create-speech API reference. Shell checks on 24 December 2026 found `ffmpeg` 9.1, `ffprobe`, `node` v22.19.0, `npm`, `npx`, and `python3` 3.15.3 installed.

---

## 1. What patterns do Rhapsode and Parable use, and what should Mimesis reuse or deliberately differ from?

### Takeaway

Rhapsode and Parable share one operating pattern: a hidden slug workspace, numbered stages with bold "Ready when" gates, one owner per concern, progressive references, templates copied into the run folder, and evidence-based verification. Mimesis should reuse that skeleton. It should deliberately differ in four places: no effort tiers or councils in v1, a machine-checkable plan as the timing source of truth, secret-safe optional narration with derived freshness states, and rendered-output verification.

### Cited Findings

- **Workspace and delivery.** Rhapsode stores working files in `.rhapsode/<slug>/` and accepts a caller-named work folder such as Parable's `.rhapsode/<slug>/v<N>/`. It picks a new suffix when the folder exists. It writes the one visible lesson to `lessons/<slug>.<ext>` or a user-named file. Every other file stays inside `.rhapsode/`, and the skill forbids other visible files or folders. Source: `skills/rhapsode/SKILL.md` L18-22.
- **Six stages with "Ready when" gates.** Rhapsode has six numbered stages, each ending with a bold "Ready when:" condition (L30, L38, L50, L60, L68). Stage 6 ends with "Done when" and states that a failed gate blocks completion (L76). The delivery note reports depth, skills used, verification evidence, and any check not completed (L74).
- **One ownership boundary.** Rhapsode owns the lesson plan, concept and symbol ledger, explanation, practice, and accuracy. It does not own visual design. It routes presentation work through `references/design-routing.md` and tells the author not to repeat design rules (L16). Source: `skills/rhapsode/SKILL.md` L16 and `skills/rhapsode/references/design-routing.md` L3.
- **Design routing.** The routing table names installed skills for each kind of work. It says to load a skill when its part begins, give it only the plan details it needs, follow its rules, and not reproduce palette, typography, CSS, SVG, or layout rules in Rhapsode. Design skills guide presentation, not verification. If a named skill is missing, the author says so, uses a simple accessible fallback, and records it in the delivery note. Source: `skills/rhapsode/references/design-routing.md` L5-35.
- **Templates copied into the workspace.** Rhapsode tells the author to copy `assets/lesson-plan.md` to the run folder and fill it. The template holds destination, source position, the concept and symbol ledger, reference model, claim records, a visible scope note, lesson sequence, practice plan, build handoff, and verification fields. Source: `skills/rhapsode/assets/lesson-plan.md` L3-69 and `skills/rhapsode/SKILL.md` L34.
- **Progressive references.** Detailed rules live in five references: `design-routing.md`, `verification.md`, `pedagogy.md`, `depth.md`, and `assessment.md`. The main `SKILL.md` stays at 78 lines and points to them. Source: `skills/rhapsode/SKILL.md` L1-78.
- **Verification uses named gates and recorded evidence.** Rhapsode uses the plan, ledger, and reference model as acceptance criteria. It runs three gates: model and claims, ledger and prose, and real-browser access. It records evidence and treats a failed gate as blocking. Source: `skills/rhapsode/references/verification.md` L3-5, L17, L33, L41.
- **Parable is an iterative companion, not a second author.** Rhapsode creates one verified lesson. Parable owns effort levels, the review loop, scoring, checkpoints, and the iteration record. Rhapsode owns the lesson plan, concept model, explanation, and verification. Parable loads Rhapsode for every generation and refinement pass and asks the user to install Rhapsode if it is missing. Source: `skills/parable/SKILL.md` L14-18.
- **Parable resolves options before generation.** At invocation, Parable states the resolved effort and depth, says `medium` is the default when no effort is named, and asks for missing reviewer models before generation. Source: `skills/parable/SKILL.md` L20-28.
- **Parable workspace layout.** Parable uses `.parable/<slug>/` with `versions/v<N>/`, `critiques/`, `iteration-log.md`, and `checkpoint.md`. It stores each version's Rhapsode files under `.rhapsode/<slug>/v<N>/`, writes the selected lesson to `lessons/<slug>.<ext>`, and keeps all other files inside the two hidden folders. Source: `skills/parable/SKILL.md` L28.
- **Parable stage order.** Plan and generate, critique, check gate and triage, refine, repeat or stop, deliver and record. Verification completes before any critique. Source: `skills/parable/SKILL.md` L30-63.
- **Reviewer briefing and evidence rules.** Reviewers receive the request, sources, agreed scope, deferred list, candidate, and rubric. They do not receive author reasoning, self-assessment, verification notes, plan reviews, prior scores, or other reports. Findings carry a stable ID, severity, dimension, location, evidence, learner consequence, and required change. A confirmed hard fault blocks the gate, and a dismissed hard fault needs concrete evidence. Source: `skills/parable/SKILL.md` L38, L47 and `skills/parable/references/protocol.md` L34-72, L86-94.
- **Refinement preserves verified content.** Refinement fixes the underlying cause, updates the Rhapsode plan, model, claim records, and verification when facts change, and reruns affected Rhapsode gates. Source: `skills/parable/references/protocol.md` L107-121.
- **Effort sets process controls.** Parable's effort table sets default depth, scope, research cap, council size, plan reviews, refinement budget, and pass gate. Universal rules apply at every effort, including auditing every source, keeping Rhapsode verification, and never dropping a concept silently. Source: `skills/parable/references/effort.md` L9-31.
- **Templates named by role.** Parable has `assets/iteration-log.md` for the run record and `assets/checkpoint.md` for coverage, open findings, next task, and resume instructions. Source: `skills/parable/assets/iteration-log.md` L3-58 and `skills/parable/assets/checkpoint.md` L3-25.
- **Writing rules are delegated and linted.** The repository's `clear-guide-writing` skill defines two modes: strict technical mode for procedures, definitions, and checkpoint answers, and guide voice for scenes and motivation. Its `scripts/lint_style.py` reports hard errors in strict and step blocks and advisory notices in guide voice. Source: `skills/clear-guide-writing/SKILL.md` L12, L25-33 and `skills/clear-guide-writing/references/style-guide.md` L53-76.
- **Production skills ship no validator script.** Only `clear-guide-writing` includes a script. The 1,143-line deterministic HTML validator lives in `development/scripts/validate_lesson.py` and is described as historical tooling. `package_skill.py` packages only `rhapsode`, `parable`, and `clear-guide-writing`. `install.sh` installs core skills `rhapsode` and `parable` and optional dependencies listed in the script. Source: `development/scripts/package_skill.py` L11, `install.sh` L125-170, `development/README.md` L3-12, and `development/scripts/validate_lesson.py` L1-15.
- **README positions two skills.** The README compares Rhapsode and Parable by job, run, gate, and output. Source: `README.md` L28-36.
- **No prior Mimesis material exists in the repository.** A repository search for `Mimesis`, `Feynman`, `ElevenLabs`, `Manning`, `individual status`, and `scenes remotely` returned no matches. The target folder `research_notes/Mimesis Feynman video lesson blueprint/` was empty before this note.

### Inferences

**Conventions Mimesis should reuse**

| Convention | Recommended Mimesis practice |
|---|---|
| Hidden run folder and one visible deliverable | Use `.mimesis/<slug>/` for all working files. Write the final video to `videos/<slug>.mp4` unless the user names a path. Write an optional sidecar caption file to `videos/<slug>.srt`. Add a numeric suffix when the run folder exists. |
| Numbered stages with bold gates | Use six numbered stages, each ending with a bold "Ready when:" line. End with "Done when:" and state that a failed gate blocks delivery. |
| One owner per concern | Mimesis owns the narrative decision record, script, scene plan, continuity, timing policy, and acceptance checks. Rhapsode owns the verified content basis. `clear-guide-writing` owns prose rules. `remotion-best-practices` owns Remotion mechanics. Design skills own visual identity. |
| Templates copied in | Provide one narrative decision record template and copy it to `.mimesis/<slug>/record.md`. Keep the machine-readable plan as a generated or authored JSON file. |
| Thin `SKILL.md` plus references | Keep `SKILL.md` near 80 to 110 lines. Put detailed narrative, narration, routing, verification, and schema rules in references. |
| State defaults and ask for missing required inputs | At invocation, state the target runtime, format defaults, narration mode, render intent, and final path. Ask and wait when narration is requested without a `.env` path or voice choice. |
| Evidence-based completion | Record commands, results, reviewer names, and incomplete checks in `.mimesis/<slug>/verification.md`. Report the same items in the delivery note. |

**Deliberate differences**

| Area | Rhapsode or Parable pattern | Recommended Mimesis difference | Reason |
|---|---|---|---|
| Review loop | Parable runs effort tiers, councils, plan reviews, scoring, and confirmations | No effort tiers, councils, or rubric in v1. Use one pass with a bounded repair loop and one optional fresh content review. | Parable already owns iterative critique. A video pipeline needs a smaller loop first. |
| Version folders | Parable saves each pass under `versions/v<N>/` | Keep one run folder. Track staleness with line and config hashes instead of copying whole runs. | Script edits and narration regeneration happen line by line. |
| Planning artifact format | Rhapsode uses Markdown plus model exports | Use Markdown for the decision record and script, and one `plan.json` for scenes, line timing, continuity tokens, and narration state. | Timing, captions, audio, and Remotion props must agree. A single structured source prevents drift. |
| Secrets | Existing skills do not handle credentials | Treat the user-named `.env` path as the only credential source. Never copy, print, or pass key values through workspace artifacts or shell arguments. | ElevenLabs needs an API key. Existing skills have no rule for this. |
| Rendering | Rhapsode delivers the built lesson directly | Make render an explicit run option. A request to "make the video lesson" can set it, but state that choice before building. | The installed Remotion skill says to render only when the user explicitly asks (`remotion-best-practices/SKILL.md` L92-95). |
| Deterministic validation | Production skills rely on prose rules and browser checks | Add one small `scripts/check_plan.py` for IDs, timing arithmetic, narration hashes, caption bounds, and continuity references. | Video artifacts have structured invariants that are cheap to check and costly to miss. |
| Review record | Parable keeps an iteration log and checkpoint | Write `verification.md` for checks and a short delivery note. Add checkpoint and resume only if users ask for multi-run refinement. | The smallest workflow that covers the task does not need resume machinery yet. |

**Recommended skill boundary statement for Mimesis `SKILL.md`**

Mimesis owns the narrative decision record, screenplay and spoken script, scene plan, visual continuity, timing policy, optional narration state, and completion checks. Rhapsode owns the verified concept model and claims. `clear-guide-writing` owns prose rules. `remotion-best-practices` and the installed design skills own video engineering and visual presentation. Mimesis does not re-teach Rhapsode stages, rewrite Remotion rules, or define palettes and typography.

### Gaps

- The repository has no decision yet on packaging a third skill. Implementation would touch `README.md`, `install.sh` (`install_core`), `package_skill.py`, and `development/decisions.tsv`.
- The repository has no convention for video output directories. `videos/<slug>.mp4` is a proposal that mirrors `lessons/<slug>.<ext>`.
- No checkpoint or resume convention exists for Mimesis. This is an open design choice, not a requirement from the user.

---

## 2. How should Mimesis relate to Rhapsode?

### Takeaway

Mimesis should consume a Rhapsode-verified lesson, or at minimum its concept ledger and claim records, as its content basis. It must not treat a topic, a brief, or existing lesson prose as verified by itself. Mimesis re-checks input provenance, every new claim, number, visual relation, and analogy, and the fidelity of anything it compresses or paraphrases for video.

### Cited Findings

- **Rhapsode's work products.** Rhapsode produces a lesson plan copied from `lesson-plan.md`, a concept and symbol ledger, a reference model or checked table, claim records, and JSON or checked-table exports. Source: `skills/rhapsode/SKILL.md` L32-50 and `skills/rhapsode/assets/lesson-plan.md` L17-34.
- **The ledger records source status and boundaries.** Each concept row records source status (explicit, assumed, added, or boundary only), domain and units, role and links, worked case, boundary or misconception, and first section. A concept that cannot be grounded in scope stays out or appears as an explicit boundary. Source: `skills/rhapsode/assets/lesson-plan.md` L19-21 and `skills/rhapsode/SKILL.md` L36.
- **Claim records bind computed conclusions to consumers.** Each claim record has an ID, scope and assumptions, predicate and operands, consumers, and a counterexample or boundary. Consumers include worked text, captions, feedback, answers, and accessible text. Source: `skills/rhapsode/assets/lesson-plan.md` L30-34.
- **Pedagogy rules that transfer to video.** Orient before detail. Give each point one teaching home. Make every paragraph add work. Let depth add new work. Ground each concept through instance, name, mechanism, boundary, and connection. Bind computed conclusions to claim records rather than paraphrasing them. Source: `skills/rhapsode/references/pedagogy.md` L5-39.
- **Depth is resolution, not length.** Depth changes explanatory work and not the number of repetitions. The depth table sets the learner action, prerequisite handling, practice, and minimum figures at `low`, `medium`, and `high`. Source: `skills/rhapsode/references/depth.md` L3-19.
- **Verification audits sources and claims.** Gate 1 requires every worked value, diagram value, caption, accessible description, and answer to come from a model export. It requires a fresh source-access review of model rules when available, and it blocks on unreachable states or model mismatches. Gate 2 checks grounding, one teaching home, the delete test, claims bound to clauses, and diagrams that show what the text asks. Source: `skills/rhapsode/references/verification.md` L5-31.
- **Parable keeps verification strict at every effort.** Lower effort trims scope and iteration cost, never accuracy. Every supplied source is audited. The ultra effort labels every simplification and never states a false one. Source: `skills/parable/references/effort.md` L24-31, L62-64, L71-73.
- **Rhapsode accepts non-HTML formats through design routing.** Rhapsode says to use the matching installed skill for another delivery format. A video lesson therefore uses Rhapsode's content stages, not its browser verification, as its content basis. Source: `skills/rhapsode/SKILL.md` L64-72.

### Inferences

**Recommended content-input contract**

| Input tier | What the user supplies | What Mimesis does | What Mimesis may call verified |
|---|---|---|---|
| Tier A, preferred | A completed Rhapsode lesson plus `.rhapsode/<slug>/` working files: ledger, reference model and exports, claim records, and verification evidence | Reads the files, records paths and SHA-256 hashes in `record.md`, confirms the verification evidence covers the current files, and uses the ledger as the claim authority | The parts the evidence covers. A changed file or missing evidence moves the run to provisional status. |
| Tier B | A concept and symbol ledger plus claim records, without a finished lesson | Builds the video from the ledger and runs the content checks itself or through Rhapsode | Claims present in the ledger with source status. New material still needs audit. |
| Tier C | A raw topic, notes, or brief | Loads Rhapsode and completes at least Rhapsode stages 1 through 4 before the narrative stage | Nothing until the ledger and claim records exist. |
| User refuses Rhapsode | A topic with no ledger and no research allowance | May draft a video, but labels it unverified in `record.md`, `verification.md`, and the delivery note | No verified claim. |

**What Mimesis must verify independently**

1. **Input freshness and gate status.** Record the input paths, hashes, date, and the verification evidence that exists. If an input file changed after verification, re-run affected Rhapsode checks or mark the result provisional.
2. **New claims.** Any new fact, example, number, comparison, direction, or visual relation needs a source. Ground it in a reference-model export or a cited source. Add it to a claims table in the narrative record before it reaches the script.
3. **Medium transformation.** Spoken paraphrase, compression, changed examples, on-screen text, and diagrams can introduce errors. Check that each spoken claim matches its claim record. Check that no qualifier disappears. Check that each displayed value matches the spoken value's export.
4. **Analogy fidelity.** Label each analogy as an analogy. State its limit when the similarity breaks. Test it against the exact rule as Rhapsode's pedagogy guidance requires (`skills/rhapsode/references/pedagogy.md` L41-45).
5. **Visual semantics.** An arrow direction, sign, unit, axis label, state order, or animation must express the same relation as the spoken claim. This is a content check, not only a design check.
6. **Omissions and scope.** A video covers less than a lesson because time is bounded. List every cut concept in the narrative record with a reason. Check that no remaining explanation depends on a cut concept without a brief inline bridge.
7. **Independent source-backed review.** Use a fresh reviewer with source access for any new claim. Use one for any Tier B or Tier C input. Use one for any claim changed after verification. Record the reviewer and result in `verification.md`. If no reviewer is available, the author cites each new claim to its source and records the gap.

**How Rhapsode concepts map into a video**

| Rhapsode element | Mimesis use |
|---|---|
| Overall frame before case study | The opening scene or first two scenes state the overall idea before any worked case applies it |
| One teaching home per point | Each definition, distinction, rationale, or caution lands in one scene or continuous sequence. Later scenes refer back or apply it without re-explaining. |
| Grounding pattern | Scene beats: concrete instance or question, name and definition, mechanism, boundary or misconception, connection to the next scene |
| Depth level | Amount of mechanism, derivation, or diagnosis in the spoken script, not the number of repetitions |
| Concept and symbol ledger | Source table for scope, labels, symbols, units, and cut decisions |
| Claim records and exports | Source for spoken numbers, on-screen values, diagram labels, and animation states |
| Practice and checks | Optional one-way prediction beat, such as a pause question answered in the next scene. Mimesis does not inherit Rhapsode's multiple-choice or written-recall requirements. |
| Browser and offline checks | Replaced by composition, audio, caption, and rendered-video checks |

**What Mimesis should not do**

- Do not treat the finished lesson prose as the script. Spoken prose, reading load, and visual support differ from a written lesson.
- Do not inherit Rhapsode's interactive widget, keyboard, no-script, print, or offline requirements. They do not apply to an MP4 video.
- Do not claim that a video is "Rhapsode verified" unless its claims come from a verified ledger and any additions passed the checks above.

### Gaps

- The `lesson-plan.md` template has no machine-readable verification status or input hash. Mimesis can record the evidence it finds, but no existing field tells it that all gates passed. A small optional status block in the Rhapsode template or in `record.md` would close this gap.
- It is unresolved whether Mimesis may edit a Rhapsode lesson when a video rewrite exposes a content defect. The safer rule is to send the defect back to Rhapsode and keep the video run read-only against the input.
- Parable's `checkpoint.md` lists covered and deferred concepts, but no convention maps a Parable checkpoint directly to a Mimesis run.

---

## 3. What end-to-end stages, working artifacts, and ready/done conditions should Mimesis have?

### Takeaway

Mimesis needs six gated stages after a short run-options step: narrative decisions, screenplay and script, scene plan and continuity, voice and timing lock, Remotion build, and verify and deliver. Two Markdown files carry human decisions. One `plan.json` carries machine-checkable scenes, lines, continuity tokens, and narration state. Voice and timing run before the visual build so animations follow measured speech, not guesses.

### Cited Findings

- **Parable resolves options before its first numbered stage.** Its "Set the run options" section is not numbered. It states defaults and asks for missing inputs before work starts. Source: `skills/parable/SKILL.md` L20-28.
- **Rhapsode's stage gates each name a concrete condition.** Stage 1 requires concept support and a stated source boundary. Stage 2 requires a ledger row and role for each concept. Stage 3 requires passing assertions, source audit, exports, and prerequisite order. Stage 4 requires grounding, one teaching home, and a unique answer. Stage 5 requires each concept to link to an explanation, worked case, boundary, and check. Stage 6 requires model, text, interaction, and display to agree. Source: `skills/rhapsode/SKILL.md` L24-76.
- **Rhapsode's lesson plan ends with a build handoff.** It names writing, visual design, diagrams and models, and the output skill. Source: `skills/rhapsode/assets/lesson-plan.md` L54-59.
- **Remotion timing follows audio.** The installed audio reference says to measure each audio file with `getAudioDuration` and use `calculateMetadata` to set composition duration when scene timing follows the audio. It also says to account for transition overlaps. Source: `remotion-markup/audio.md` L10-14.
- **Transition series shorten the timeline.** In `TransitionSeries`, transitions overlap adjacent scenes and reduce total duration. Overlays do not change total duration. Source: `remotion-markup/transitions.md` L240-247, L271-290.
- **Scenes have editable units.** Remotion guidance says to choose what a user should move, trim, or delete together before writing markup. It distinguishes independent scenes on a `Track` from adjacent scenes in a `TransitionSeries`. Source: `remotion-interactivity/timeline-structure.md` L3-21 and `remotion-markup/multi-scene-video.md` L3-15.
- **Remotion warnings about content drift.** Remotion recommends keeping markup editable in Studio and keeping captions inline on their caption component for editing. Source: `remotion-markup/REFERENCE.md` L20-25 and `remotion-captions/display-captions.md` L29-39.
- **Clear Guide Writing has two modes.** Strict technical mode covers definitions, procedures, and checkpoint answers. Guide voice covers scenes, motivation, and transitions. The linter reports hard errors in strict blocks and advisory notices in guide voice. Source: `skills/clear-guide-writing/SKILL.md` L18-33.

### Inferences

**Stage 0. Resolve run options before Stage 1**

State the resolved options in chat and write them at the top of `record.md`.

| Option | Values or default | Required action |
|---|---|---|
| Content input | Path to a Rhapsode lesson and its working folder, ledger, or topic | Identify the input tier from question 2. A topic requires running Rhapsode first. |
| Learner and purpose | Free text | Ask if absent. The narrative depends on both. |
| Target runtime | A target in seconds with a tolerance, or a range such as 3 to 5 minutes | Propose a range from scope and depth, then confirm or record it. |
| Video format | Width, height, fps, aspect ratio | Use one declared default, such as 1920x1080 at 30 fps, and record any override. |
| Captions | Burned-in captions plus sidecar SRT by default when narration exists | Record any exception. |
| Narration | `off` by default, or `elevenlabs` | If `elevenlabs` is named, require the `.env` path, voice ID, and model or declared defaults. |
| Render | `render` or `preview only` | State which applies. A request for a finished video lesson counts as `render` when stated. |
| Output path | `videos/<slug>.mp4` unless the user names a path | Record the path. |

**Stage 1. Decide the narrative and write the narrative decision record**

- **Output:** `.mimesis/<slug>/record.md`, copied from `assets/narrative-record.md`.
- **Contents:** input paths and hashes, learner, purpose, one-sentence takeaway, the question or promise the video answers, scope table mapping each retained concept to its ledger ID and claim IDs, cut list with reasons, chosen narrative shape, scene outline with time budget, spoken-versus-shown split, analogy list with labels and limits, new-claim table, and prediction beats if any.
- **Ready when:** Every retained concept maps to a ledger row and every factual beat maps to a claim ID or a source. Every cut concept is listed with a reason. The time budget sums to the target within tolerance. The opening scene states the overall idea before any case study applies it. No new claim lacks a source or verification plan.

**Stage 2. Write the screenplay and spoken script**

- **Output:** `.mimesis/<slug>/script.md`. This one file holds both the screenplay layer and the spoken script.
- **Structure:** Scene headings in order. Under each scene, visual action and on-screen text appear on separate lines from spoken lines. Each spoken line has a stable ID such as `S03-L02`, the exact spoken text, its claim or source tags, and its kind: `claim`, `narrative`, `analogy`, or `boundary`. Pronunciation notes appear beside names, symbols, and numbers.
- **Writing rules:** Load `clear-guide-writing`. Use guide voice for motivation, story, and transitions. Use strict technical mode for definitions, procedures, and condition-first warnings. Run `lint_style.py` on the script.
- **Spoken style:** One idea per sentence. Read every line once without visual support. Do not require the viewer to read a dense formula or table while listening. Define a symbol or term aloud before its first use.
- **Ready when:** Every factual line and on-screen factual text has a claim or source tag that exists in the ledger or new-claim table. Every number matches the reference model or a recorded calculation. Spoken wording is hearable once. Each scene has at least one spoken line or a declared silent beat. The linter has no hard errors. Reading the script at the planned pace fits the time budget.

**Stage 3. Build the scene plan and continuity registry**

- **Output:** `.mimesis/<slug>/plan.json`. This is the machine source of truth for scenes, line timing, continuity tokens, and narration state.
- **Required sections:** `meta`, `continuity`, `scenes`, `lines`, and `captions`.
- **Scene fields:** `sceneId`, `index`, `title`, `purpose`, `durationInFrames`, `transitionOut` with type and overlap frames, ordered `lineIds`, `visuals`, and `enter` and `exit` state per continuity entity. A `visuals` entry names a `continuityId`, the action or state change, and the on-screen text.
- **Line fields:** `lineId`, `sceneId`, `spoken`, `onScreen`, `kind`, `claimIds`, `sourceRefs`, planned start and end in seconds, and a `narration` object. The `narration` object holds state, spoken-text hash, voice-config hash, audio path, and measured duration.
- **Continuity registry:** Each entity has an ID, its one learner-facing label, allowed symbols, a visual token, and notes on state changes. Each scene declares which entities appear and how their state changes. A later scene inherits the prior exit state unless it declares a cut or reset.
- **Durations before narration:** Use a declared planning pace, such as 140 words per minute, plus short pauses. Mark the result as estimated. Measured narration replaces it in Stage 4.
- **Ready when:** Every script line ID appears once in `plan.json`, and every scene line belongs to its scene. Every visual references a registered continuity entity. Frame counts are integers at the declared fps. Scene durations and transition overlaps sum to the target within tolerance. Every scene has a purpose sentence that names what the viewer now understands. Every scene's `enter` state matches the previous scene's `exit` state unless a cut or reset is declared.

**Stage 4. Generate voice, lock timing, and build captions**

- **Outputs:** Narration files, updated `plan.json` with measured line timing and a `timingLock` value, and `.mimesis/<slug>/captions.json` in the Remotion `Caption` shape.
- **With narration:** Synthesize each pending or stale line (see question 4). Measure each file. Set line windows from measured duration plus declared padding. Check that every line fits its scene before transition overlap. Update scene durations if the plan allows flexible scenes, then recheck frame totals. Captions come from the script text and the measured line windows, split into readable cues at phrase boundaries. If word-level timing is available from transcription, use it. Otherwise distribute cue times across the line and mark caption timing as line-aligned.
- **Without narration:** Keep estimated line timings. Mark every line and the plan as `estimated`. Build captions from the script and those timings if captions are requested for silent playback.
- **Timing lock:** Changing a line window, padding, transition overlap, or scene duration increments `timingLock`. The Remotion build must read the locked plan. Any later change to a locked field reopens this stage.
- **Ready when:** In narrated mode, every line is `current` with a measured duration and matching audio file. In silent mode, every line has an estimated duration and the mode is declared. Captions cover every spoken line, are monotonic, stay inside their line windows, and pass cue length and reading-rate checks. No line window crosses a scene boundary or overlaps another line.

**Stage 5. Build in Remotion**

- **Output:** A Remotion project under `.mimesis/<slug>/video/`, wired to the locked `plan.json`, `captions.json`, narration files, and visual assets.
- **Handoff:** Load `remotion-best-practices` and follow its router. Load design skills through Mimesis `references/routing.md` for visual identity, diagrams, physical models, and static art. Use `clear-guide-writing` for any new prose.
- **Data flow:** The Remotion project reads the plan and captions as build-time data. Scene timing, labels, and caption text come from the plan, not from hand-copied constants. Visual styling comes from the design system. Studio edits to styling are allowed. Studio edits to text, timing, captions, or audio must be written back to the plan, or they are discarded, because verification compares the plan with the render.
- **Scaffold rule:** If creating a new project, follow the installed Remotion scaffold instructions and tell the user where files go, that dependencies will be installed, and that Git may be initialized. Avoid leaving a nested `.git` folder inside the user's repository without saying so.
- **Preview:** Open Remotion Studio once the project runs and verify that the composition preview loads. Record the composition ID.
- **Ready when:** Every scene in `plan.json` has an implemented component. No placeholder text or asset remains. The composition's frame count and fps match the plan's total. Narration and captions render at the planned frames. The project builds without missing-asset errors. Studio shows the complete video.

**Stage 6. Verify and deliver**

- **Outputs:** `.mimesis/<slug>/verification.md`, the rendered `videos/<slug>.mp4` plus optional `videos/<slug>.srt`, and a delivery note in chat.
- **Actions:** Run Gate 1 content and claims, Gate 2 plan, timing, narration, and captions, and Gate 3 rendered output and accessibility. Render the final MP4 only when the run option allows it. Inspect the encoded file, not only the composition. Fix findings and repeat affected checks.
- **Done when:** All three gates pass. The recorded output file exists, its measured properties match the plan, and the delivery note states runtime, format, narration mode and voice, captions, verification evidence, skipped checks, and any provisional status.

**Handoffs and invalidation rules**

| Change or handoff | What it invalidates | Required action |
|---|---|---|
| Rhapsode ledger, model, or claim record changes | Narrative record claim mapping, script lines that cite it, captions, and the final video | Re-audit affected lines, regenerate spoken lines, relock timing, rebuild, and re-verify |
| Script spoken line changes | That line's narration is stale, its captions and timing change, its scene timing may change, and the final render is stale | Regenerate the line in Stage 4, update the plan, rebuild Stage 5, rerun gates |
| On-screen text or visual action changes | Continuity check, scene build, and rendered frames | Update `plan.json`, rebuild, rerun Gate 2 continuity and Gate 3 frame checks |
| Voice ID, model, or voice settings change | Every narrated line in `narration` state | Warn about the count and cost, then regenerate all lines and relock timing |
| Narration switched off | Narration timing becomes irrelevant and estimated timings return | Rebuild with silent timings and captions, and mark the delivery as silent |
| Design system or diagram changes | Visual continuity tokens and rendered frames | Confirm meaning against claims, update tokens, rebuild, and re-run frame review |
| Remotion version or rendering settings change | Final rendered output | Rerun Gate 3 |

### Gaps

- The target runtime tolerance and planning pace are design choices. The report writer should not present 140 words per minute or a specific tolerance as a repository fact.
- Whether video output defaults to 16:9 at 1080p and 30 fps is unstated. Mimesis must state its chosen default and record overrides.
- The user did not say whether "render" is always implied by "turn into a video". The Remotion skill's explicit-render rule creates a real decision point.
- A `plan.json` design gives one source of truth, but it conflicts with Remotion's preference for Studio-editable text and captions. The recommended rule is that content edits return to the plan.

---

## 4. How should the optional ElevenLabs flag and `.env` path fit the invocation and workspace?

### Takeaway

Narration is off by default. Enable it only when the user asks for ElevenLabs narration, and require the user to name the `.env` path. Read only the needed key from that file, keep it out of every workspace artifact and log, and derive narration state per line from content and voice-configuration hashes. A run is narration-complete only when every spoken line has current audio.

### Cited Findings

- **No existing credential convention.** Rhapsode and Parable define hidden working folders and forbid stray visible files. Neither skill mentions API keys, `.env` files, or outside services. Source: `skills/rhapsode/SKILL.md` L18-22 and `skills/parable/SKILL.md` L28.
- **Remotion expects user-supplied or generated audio.** Audio guidance says to use audio supplied by the user or generated with the user's chosen tools, save local files in `public/`, and reference them with `staticFile()`. Source: `remotion-markup/audio.md` L10-14.
- **Remotion measures audio for timing.** `getAudioDuration` uses Mediabunny to return duration in seconds, in the browser, Node, or Bun. `calculateMetadata` can set composition duration from measured audio. Source: `remotion-multimedia/get-audio-duration.md` L17-25, L45-58 and `remotion-markup/calculate-metadata.md` L27-44.
- **Remotion detects silence and loudness with FFmpeg.** The silence-detection reference uses `loudnorm` in JSON mode for EBU R128 integrated loudness and gating threshold, then `silencedetect` with the adaptive threshold. It calls FFmpeg through `npx remotion ffmpeg`. Source: `remotion-markup/silence-detection.md` L14-41.
- **Remotion captions use a fixed JSON shape.** A `Caption` has `text`, `startMs`, `endMs`, `timestampMs`, `confidence`, and optional `pageBreakAfter`. Captions must be processed in JSON. Source: `remotion-captions/REFERENCE.md` L7-24.
- **Remotion can transcribe audio for caption timing.** `@remotion/whisper-webgpu` runs Whisper locally and `npx remotion whisper transcribe` writes a captions JSON file. A compatible GPU is required, and Node ONNX Runtime is unavailable on Linux arm64. Source: `remotion-captions/transcribe-captions.md` L3-30.
- **ElevenLabs API facts.** Text-to-speech is `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}` with the key in the `xi-api-key` header and JSON body fields including `text` and `model_id`. The default model is `eleven_multilingual_v2`. The `output_format` query parameter defaults to `mp3_44100_128`. The body accepts `voice_settings` (`stability`, `similarity_boost`, `style`, `speed`, `speaker_boost`) and `previous_text` and `next_text` for continuity across separate generations. A `seed` is best-effort and determinism is not guaranteed. Source: [ElevenLabs create speech API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- **No ElevenLabs skill is installed.** A listing of `~/.agents/skills` and `~/.claude/skills` found no voice or text-to-speech skill on 24 December 2026.
- **Local tools exist for measurement.** `ffmpeg` 9.1, `ffprobe`, `node` v22.19.0, and `python3` 3.15.3 are installed on this machine.

### Inferences

**Invocation design**

- A natural-language request states narration. For example: "Make a narrated lesson video with ElevenLabs, using `/path/to/.env`." A command-style equivalent could be `--narrate elevenlabs --env /path/to/.env`. The skill itself does not need to define a CLI binary.
- If narration is not requested, use silent mode with captions and estimated timings. State that narration is off at invocation.
- If ElevenLabs is requested without a `.env` path, ask for the path and wait. Do not search for `.env` files anywhere.
- The `.env` file supplies `ELEVENLABS_API_KEY`. The voice ID and model may come from the user request, from declared optional keys in the named env file, or from defaults stated at invocation. The fetched API docs do not name an environment variable, so `ELEVENLABS_API_KEY` is a recommended convention, not a documented fact.
- Record in `record.md` only the provider name, the env file path, the voice ID, the model ID, the output format, and the voice settings. Never record key values.

**Safe `.env` handling**

1. Accept only the exact path the user names. Resolve it and confirm it is readable.
2. Parse `KEY=VALUE` lines as text. Do not source or execute the file.
3. Keep the key in process memory and pass it only in the `xi-api-key` request header. Never pass it as a command-line argument. Never write it into workspace files, logs, the Remotion project, or error messages.
4. Redact provider response bodies before printing errors. A provider error can echo request details.
5. If the named env file sits inside a Git repository, confirm that it is ignored before reading it. Never copy it into `.mimesis/`.
6. After narration work, scan `.mimesis/<slug>/` and the output folder for the key value without printing the key. A match blocks delivery.
7. Do not auto-discover other environment files or reuse credentials from earlier runs without naming the path again.

**Narration state model**

State is derived, never typed in by the author. The manifest records `textSha256` over the exact spoken line and `voiceConfigHash` over provider, voice ID, model ID, output format, and voice settings.

| Line state | How it arises | How it is derived | Effect |
|---|---|---|---|
| `absent` | Narration mode is `off` | Mode in `record.md` is `off` | No audio required. Timings are estimated. |
| `pending` | Narration is on and the line has never been synthesized | No audio file and no recorded hash match | Blocks narrated delivery. Synthesize. |
| `current` | Audio matches the current line and voice configuration | File exists, both hashes match, and measured duration matches the manifest | Line can be used in the timing lock. |
| `stale` | Spoken text or any voice-setting field changed after synthesis | One or both hashes differ | Blocks narrated delivery. Regenerate this line only. |
| `failed` | Provider request failed or returned no audio | Manifest records error with the current hashes, and no usable file exists | Retry once, then stop and report. Do not silently reuse older audio. |
| `mismatch` | File was deleted, replaced, or its measured duration differs from the manifest | File check or duration measurement disagrees | Treat as stale or failed. Re-measure, then regenerate if needed. |
| `retired` | A line was deleted from the script | No current script line references it | Ignore in timing. Keep or delete the orphan file, and record the choice. |

**Run-level narration status**

| Run status | Derived condition | Delivery effect |
|---|---|---|
| `off` | Mode is `off` | Silent delivery is allowed. Captions and estimated timing are required. |
| `in progress` | Some lines are `pending`, `stale`, `failed`, or `mismatch` while others are `current` | Preview builds may use available audio. Narrated delivery is blocked. |
| `complete` | Every spoken line in the current script is `current` and the timing lock matches | Narrated delivery is allowed. |
| `stale` | The plan was locked, then a narrated line or voice setting changed | Reopen Stage 4. Final render is stale. |
| `disabled after use` | Narration was generated and the user later sets mode to `off` | Silent delivery is allowed after timings, captions, and the render are rebuilt. Old audio stays in the run folder unless removed. |

**Synthesis and timing rules**

- Synthesize per line, using `previous_text` and `next_text` from adjacent script lines to improve continuity across requests. Per-line files make partial regeneration and timing updates cheap.
- Name files by line ID and a short content hash, such as `narration/S03-L02-8f2c1a.mp3`, and place them in the Remotion project's `public/` folder or copy them there without renaming. Old files never masquerade as current audio.
- Measure each file. Trim leading and trailing silence over a declared threshold, or account for it as padding. Keep intentional pauses in the plan.
- Warn before a voice-configuration change that makes every line stale. State the line count and the approximate character count before calling the provider.
- Rate-limit retries. Stop after one retry per line and report the failing lines and redacted error.
- Never rely on `seed` for reproducibility. Re-measure every regenerated file.

### Gaps

- The fetched ElevenLabs documentation does not name an environment variable. The key name and any voice or model keys inside the user's `.env` must be confirmed with the user or from current provider documentation at implementation time.
- The user may want word-level or character-level timestamps from ElevenLabs. The fetched API page did not document them in the fields read. Do not assume they exist. Local Whisper transcription is an option, but it needs a compatible GPU.
- Whether users may supply a non-ElevenLabs recorded voice track is unstated. The line-based manifest could accept it, but v1 should keep only `off` and `elevenlabs`.
- Cost limits and retry budgets are unstated. The skill should ask before regenerating many lines.

---

## 5. How should Mimesis hand work to `remotion-best-practices` and design skills?

### Takeaway

Mimesis should own what the video says, what each scene must show, and the acceptance checks. It should hand Remotion project setup, markup, timing mechanics, audio wiring, captions rendering, preview, and render commands to the installed `remotion-best-practices` router. Visual identity and explanatory visuals go to design skills. Mimesis gives each skill a short brief plus the locked plan, then verifies the result itself.

### Cited Findings

- **Rhapsode's routing pattern.** Rhapsode publishes a work-to-skill table, loads each skill when its part begins, gives each skill only the plan details it needs, and does not copy design rules into its own references. Design skills guide presentation, not verification, and the author still runs Rhapsode verification. Source: `skills/rhapsode/references/design-routing.md` L3-35.
- **Remotion is a router.** `remotion-best-practices` says to load `remotion-create/REFERENCE.md` when the user asks to make, create, or build a new video, whether or not a project exists. It routes markup, elements, maps, multimedia, interactivity, timeline markers, Studio, captions, rendering, docs, license, and upgrades to separate references. Source: `remotion-best-practices/SKILL.md` L15-49.
- **Remotion create rules.** The create reference gives scaffold commands for empty and non-empty folders, says to explain new files, dependencies, and possible Git initialization, and says to open Studio before building the video. It routes multi-scene videos to `remotion-markup/multi-scene-video.md`. Source: `remotion-create/REFERENCE.md` L10-57.
- **Remotion keeps user changes.** The router says to change only files for requested work, explain dependency or configuration changes, and not overwrite surprising changes. Source: `remotion-best-practices/SKILL.md` L7-13.
- **Video layout rules live in Remotion guidance.** Its video layout reference says to design a video, not a webpage. For 1080px-wide video it recommends 80px side margins, 100px top and bottom margins, an 84px main headline, and 44px supporting text, scaled to width. Source: `remotion-create/video-layout.md` L1-9.
- **Remotion markup rules stay with Remotion.** Markup guidance covers frame hooks, `interpolate`, `Easing`, inline keyframes for Studio, per-frame audio volume in small components, assets in `public/` with `staticFile()`, and media components. Source: `remotion-markup/REFERENCE.md` L20-112.
- **Remotion render rules.** The render reference says to pass the composition ID, shows how to pass props as JSON or a file, describes license keys and `--is-production=false`, and shows frame and still rendering. The router says to render only when the user explicitly asks. Source: `remotion-render/REFERENCE.md` L15-72 and `remotion-best-practices/SKILL.md` L92-105.
- **Remotion captions have an Elements install step.** The display-captions reference says to use Basic Captions, dry-run installation and show proposed changes before installing, and not to edit the generated element file. Source: `remotion-captions/display-captions.md` L18-25.
- **Remotion has a docs route.** The router points to `remotion-docs/REFERENCE.md` for current Remotion documentation. Source: `remotion-best-practices/SKILL.md` L115-117.
- **Installed design skills.** The repository's install script names `frontend-design`, `canvas-design`, `diagram-design`, and `anatomy` as dependencies, alongside document skills. Source: `install.sh` L132-170 and `skills/rhapsode/references/design-routing.md` L5-16.

### Inferences

**Recommended routing table for Mimesis**

| Work to do | Skill to load | What Mimesis hands over | What the skill decides |
|---|---|---|---|
| New Remotion project, composition registration, markup, scene sequencing, timing primitives, audio and caption components, Studio preview, render and frame extraction | `remotion-best-practices` router, then the sub-reference it names | Locked `plan.json`, `captions.json`, narration files, asset list, composition ID target, render option, output path | Project structure, Remotion APIs, component patterns, timing props, render commands |
| Current Remotion API or CLI detail not covered by installed references | `remotion-docs` through the router | The specific API question | Current documented usage |
| Visual identity for the video: typography, palette, scene layout system, contrast, motion tone | `frontend-design` | Video dimensions and frame format, safe-area rules from Remotion's layout reference, continuity tokens, scene list with hierarchy and required states | Type system, palette, composition, visual identity |
| Explanatory diagrams, charts, timelines, state machines, flow diagrams, concept maps | `diagram-design` | Which concept or process each visual must explain, the exact states, labels, values, units, and direction of change from `plan.json` | Diagram type, geometry, layout, color |
| Physical or mechanical models where an instrument or cutaway makes the idea clearer | `anatomy` | Mechanism, moving parts, and the quantity or state each step changes | Form, construction, interaction of parts |
| Static illustrations or artwork | `canvas-design` | Visual idea and essential labels | Style and composition |
| Spoken and on-screen prose rules, definitions, procedures | `clear-guide-writing` | Script blocks and their modes | Word-level and structural writing rules |

**Briefing rules**

- Give the Remotion builder the locked plan and captions. Tell it which scenes exist, what each must show, and which values come from the plan. Let it choose React structure and Remotion APIs from its own skill.
- Give `frontend-design` the frame size, duration context, continuity token requirements, and the one thing each scene must make visible first. Let it choose colors, type, and layout. Do not specify its palette in Mimesis references.
- Give `diagram-design` the semantic content for each diagram: nodes, relationships, arrows, labels, units, and states over time. Tell it that direction and labels are factual constraints from the claim records.
- Do not repeat Remotion rules in Mimesis references. Reference the installed skill and its router instead. This keeps Mimesis from going stale when Remotion versions change.
- The Remotion skill controls how a composition is built. If its mechanics change scene or transition durations, the builder reports the change. Mimesis updates `plan.json`, increments `timingLock`, and re-runs Gate 2 before rendering.
- Design skills guide presentation, not verification. Mimesis still runs its own frame and content checks.
- If a named skill is missing, say so, use a simple accessible fallback, and record the missing skill in `verification.md` and the delivery note, following Rhapsode's rule.

**Boundaries that prevent duplication**

- Mimesis references hold no Remotion code patterns such as `useCurrentFrame`, `interpolate`, `staticFile`, `TransitionSeries`, or `calculateMetadata`. They may name the data files and the stage handoff only.
- Mimesis references hold no palette, font, or CSS values. They hold semantic continuity tokens such as "entity `demand-curve`, label `demand`, visual role `primary line`". The design skill maps roles to actual values.
- Mimesis references hold no ElevenLabs client implementation details beyond the request fields needed for the manifest and the security rules.

### Gaps

- No installed skill owns video-specific motion design or sound design. `frontend-design` covers visual identity, and the Remotion layout reference covers sizing and safe areas, but motion rhythm, transitions tone, and sound design have no named owner. Mimesis can leave these to the Remotion craft references and author review in v1.
- The repository install script does not install `remotion-best-practices`. If Mimesis depends on it, installation instructions must name that dependency or `install.sh` must add it.
- How a skill discovers the installed Remotion skill across hosts is unresolved. Parable handles a missing Rhapsode with an install instruction. Mimesis needs the same rule for `remotion-best-practices`.

---

## 6. What continuity, timing, audio, caption, accessibility, factual, and rendered-output checks should gate completion?

### Takeaway

Use three gates: content and claims, plan and media consistency, and rendered output and access. Put mechanical consistency in a small deterministic script and media tools. Put meaning, fidelity, continuity judgment, prosody, and visual quality in source-backed review and a full watch. A failed gate blocks delivery.

### Cited Findings

- **Rhapsode's gate structure and evidence rule.** Rhapsode runs three gates against its plan and model, records evidence, and blocks completion on a failed gate. Gate 1 checks model exports, assertions, source audit, reachable states, and claim predicates. Gate 2 checks grounding, one teaching home, the delete test, claims bound to clauses, and diagram fidelity. Gate 3 opens the built lesson in a real browser and checks interactive states, captions, focus, no-script reading, print, offline loading, and console errors. Source: `skills/rhapsode/references/verification.md` L3-41.
- **Rhapsode's linter step.** Gate 2 extracts lesson prose, wraps strict blocks for `lint_style.py --pedantic`, and reads the lesson end to end. Source: `skills/rhapsode/references/verification.md` L19 and `skills/clear-guide-writing/SKILL.md` L25-33.
- **Remotion audio and timing capabilities.** The installed skill documents duration measurement, `calculateMetadata`, transition overlap arithmetic, loudness and silence detection, and frame rendering at selected frames. Source: `remotion-multimedia/get-audio-duration.md` L17-25, `remotion-markup/transitions.md` L271-290, `remotion-markup/silence-detection.md` L14-41, and `remotion-render/REFERENCE.md` L52-72.
- **Remotion caption capabilities.** Captions use JSON with start and end milliseconds, can come from SRT import, local transcription, or direct arrays, and must be displayed as a component. Source: `remotion-captions/REFERENCE.md` L7-42, `remotion-captions/import-srt-captions.md` L10-47, and `remotion-captions/display-captions.md` L18-39.
- **Remotion Studio and markers support review.** Studio lets the author preview and steer at the playhead. Timeline markers attach notes to frames or ranges. Source: `remotion-studio/REFERENCE.md` L7-24 and `remotion-studio/markers.md` L5-22.
- **Remotion license and render flags exist.** The render reference covers license keys and production flags. Source: `remotion-render/REFERENCE.md` L37-50.
- **Parable's review reports separate evidence from preference.** Findings carry location, quote, learner consequence, and severity. A hard fault overrides scores. Reviewers record checks completed and checks not completed. Source: `skills/parable/references/protocol.md` L57-72 and `skills/parable/references/rubric.md` L37-58.

### Inferences

**Gate 1. Content and claims**

| Check | Pass condition | Method | Class |
|---|---|---|---|
| Input provenance | Record cites input files with hashes and the verification evidence that exists. A changed input reopens verification. | Hash comparison plus author check | Deterministic plus review |
| Claim coverage | Every factual spoken line and on-screen factual text has a claim or source tag that exists in the ledger or new-claim table. Every non-factual line is marked narrative, analogy, or boundary. | `check_plan.py` ID lookup, author check of tags | Deterministic plus review |
| Numbers and computed claims | Spoken numbers, on-screen values, graph values, and animation states match the claim exports or a recorded calculation. | Compare parsed values in script and plan with export values. Review derived wording. | Deterministic for bound values, review for wording |
| Qualifiers and direction | Conditions, domains, comparisons, causes, and arrow directions match the ledger. No compression reverses or strengthens a claim. | Fresh source-backed review | Review |
| Analogy fidelity | Each analogy is labeled, does not assert a false mechanism, and states its limit where the limit matters. | Review against the exact rule | Review |
| Script writing | Strict blocks pass the linter with no hard errors. Guide-voice notices are reviewed. Definitions and procedures use strict mode. | `lint_style.py --pedantic` | Deterministic plus review |
| Narrative load | Opening frame comes before cases that apply it. Each point has one teaching home. Scenes add new understanding instead of restating. No scene depends on a term introduced later. | Author read-through, optional fresh reviewer | Review |
| Two-channel completeness | A listener without the picture gets the complete explanation. A muted viewer with captions gets the complete explanation. Visual-only essentials are also spoken and captioned. | Author checks script text alone and captions plus frames | Review |

**Gate 2. Plan, continuity, timing, narration, and captions**

| Check | Pass condition | Method | Class |
|---|---|---|---|
| Plan schema and references | JSON is valid. IDs are unique. Every script line appears once. Every scene line belongs to that scene. Every visual references a declared continuity entity. Every claim ID exists. | `check_plan.py` | Deterministic |
| Continuity state | Each scene's `enter` state equals the prior scene's `exit` state unless a cut or reset is declared. Labels, symbols, units, visual tokens, and direction of change stay consistent. | State comparison in `check_plan.py`, frame review for what is actually shown | Deterministic plus review |
| Frame arithmetic | Scene frames are integers. Line windows stay inside scene duration and inside the composition. No two line windows overlap. Transition overlaps are subtracted from total duration. Total length matches the target runtime within tolerance. | `check_plan.py` | Deterministic |
| Narration freshness | In narrated mode every spoken line is `current` and the timing lock matches. In silent mode every timing is marked estimated. | Hash and file check in `check_plan.py` | Deterministic |
| Narration measurement | Recorded line durations match measured files. A narrated video has an audio stream. | `ffprobe` or Mediabunny measurement | Deterministic |
| Audio level and silence | Integrated loudness and true peak fall inside the declared target. No clipping. Leading or trailing silence and gaps over the declared threshold are explained or trimmed. | `ffmpeg loudnorm` and `silencedetect` | Deterministic |
| Caption bounds | Cues cover every spoken line without gaps that drop words. Cues are monotonic, stay inside line windows, meet minimum duration, and do not overlap. Sidecar SRT matches the JSON. | `check_plan.py` | Deterministic |
| Caption reading load | Cues respect maximum characters per line and characters per second. Breaks fall at phrase boundaries and split at natural points. | Line and rate check deterministic. Phrase quality review. | Deterministic plus review |
| Voice quality | Technical terms, names, symbols, and numbers are pronounced correctly. Continuous speech across per-line files does not sound spliced. Pace is appropriate for the learner. | Listen to every line and the joined narration | Review |

**Gate 3. Rendered output and accessibility**

| Check | Pass condition | Method | Class |
|---|---|---|---|
| Composition health | Project type-checks or builds. `npx remotion compositions` lists the target composition. Studio preview loads. No missing asset or console errors. | Remotion CLI plus Studio check | Deterministic plus check |
| Encoded output properties | Container, resolution, fps, duration, frame count, codecs, and audio stream match the planned output. | `ffprobe` on final file | Deterministic |
| Frame sampling | Render stills at the first, last, and middle frame of every scene and at each transition midpoint. No blank frames, clipped or overlapping text, caption collisions, unsafe margins, or unreadable values. | Remotion `--frames` or `ffmpeg` extraction, then visual review | Deterministic sampling plus review |
| Caption rendering | Captions appear when spoken, stay readable for their full duration, do not cover essential visuals, and match the sidecar file. | Frame review at caption start, middle, and end | Review plus deterministic bounds |
| Contrast and text size | On-screen text meets contrast and size guidance from the design skill and Remotion layout reference throughout. Color is not the only carrier of a distinction. | Frame review against the declared visual tokens | Review |
| Motion safety | No rapid flashing, unexplained fast motion, or essential action that finishes before a viewer can read or hear it. | Full watch plus frame sampling | Review |
| Audio in output | Narration is audible and speech-forward in the final file. No abrupt cutoffs, clipping, or unintended silence. | Deterministic loudness check plus listen to final file | Deterministic plus review |
| Full watch | Author watches the final file once with sound and once muted with captions. Findings are fixed and rechecked. | Author review | Review |
| Independent review | A fresh reviewer checks content, clarity, and source fidelity when Gate 1 required one. | Reviewer report in `review/` with severity and evidence | Review |
| Rights and attribution | Remotion license choice is recorded. Voice use and asset licenses are recorded. | Author check | Review |
| Evidence record | `verification.md` lists commands, results, sampled frames, reviewer names, unresolved findings, and skipped checks. | Author check | Review |

**What belongs in `scripts/check_plan.py`**

Use Python standard library only, matching the repository's existing validator style. The script takes the run folder and returns pass or fail with file and item locations.

- Validate required fields, types, and unique IDs in `record.md` metadata, `script.md` line IDs, and `plan.json`.
- Cross-check script line IDs against `plan.json` lines and scene assignments.
- Check claim ID existence when a claim table is supplied as JSON or CSV.
- Check continuity references, declared incoming and outgoing entity states, and numeric state values.
- Check integer frames, scene order, line windows, overlap, transition arithmetic, and total runtime tolerance.
- Check narration state by hashing spoken text, comparing voice configuration, checking file existence, and reading recorded duration against the manifest.
- Check caption cue order, bounds, minimum duration, maximum line length, characters per second, and agreement with the sidecar SRT.
- Support a strict narrated mode that fails on any stale or missing line.

**What the deterministic script cannot decide**

Meaning, claim fidelity, analogy truth, narrative order, scene purpose, visual clarity, pronunciation, prosody, caption phrase quality, continuity in the rendered pixels, accessibility judgment, and rights review. Those require the author or a fresh reviewer to record evidence.

**Evidence format**

Keep `verification.md` short: one row per check with gate, pass or fail, command or reviewer, artifact path, and note. List every skipped check and unresolved finding. A failed gate blocks delivery. A provisional run may deliver only with the deficiency stated in the delivery note.

### Gaps

- No subtitle standard is adopted in the repository. Maximum line length, characters per second, minimum cue duration, loudness target, and true-peak target are Mimesis defaults to declare and record.
- The exact tolerance for target runtime and silence gaps is unset.
- Automatic visual checks such as text overflow or contrast on rendered frames are possible with image analysis, but the repository has no tool for them. Frame review by an agent or human is the realistic v1 method.

---

## 7. Which skill files and reference documents would make Mimesis concise and usable?

### Takeaway

Mimesis needs eight files: a short `SKILL.md`, one copied decision-record template, one example plan file, four focused references, and one deterministic plan checker. Storyboard images, separate continuity templates, review-loop machinery, ElevenLabs client code, and copied Remotion rules do not earn a place in v1.

### Cited Findings

- **Existing skill footprints.** Rhapsode has `SKILL.md`, five references, and one asset template. Parable has `SKILL.md`, three references, and two asset templates. The writing dependency adds one script and one reference. Source: file listing of `skills/rhapsode`, `skills/parable`, and `skills/clear-guide-writing`.
- **Rhapsode uses one template per run folder.** The skill says to copy the template into the workspace. Parable does the same for its iteration log and checkpoint. Source: `skills/rhapsode/SKILL.md` L34 and `skills/parable/SKILL.md` L28.
- **Skill descriptions carry trigger guidance.** Both skills use YAML frontmatter with a folded `description` that names when to use the skill. Source: `skills/rhapsode/SKILL.md` L1-8 and `skills/parable/SKILL.md` L1-10.
- **Historical validator is long and out of the skill package.** `validate_lesson.py` is 1,143 lines and lives outside `skills/`. Source: `development/scripts/validate_lesson.py` L1-15 and `development/scripts/package_skill.py` L11-25.
- **Clear Guide Writing owns the existing prose linter.** Its script accepts files, directories, or globs and a `--pedantic` flag. Source: shell check of `python3 skills/clear-guide-writing/scripts/lint_style.py --help`.

### Inferences

**Recommended files**

| File | Purpose | Why it earns its place |
|---|---|---|
| `skills/mimesis/SKILL.md` | Frontmatter description and triggers. Run options. Ownership boundary. Workspace layout. Six stages with ready conditions. Verification and delivery. Routing pointer. | The entry point must let an agent resolve the run and follow the workflow without loading everything. Target 80 to 110 lines. |
| `assets/narrative-record.md` | Template for `.mimesis/<slug>/record.md`: run options, input provenance and hashes, takeaway, scope and cut table, narrative shape, time budget, analogy list, new-claim table. | One copied template anchors decisions and provenance, as Rhapsode and Parable do for their run folders. |
| `references/narrative-and-script.md` | Narrative shapes that fit short lessons of several minutes, time budgeting, the spoken-versus-shown split, scene purpose sentences, script line conventions, grounding beats, prediction beats, analogy labeling, read-aloud checks. | Narrative quality is the hardest part to get from a bare stage list. This keeps the main skill concise. |
| `references/narration-and-timing.md` | Narration flag and `.env` path rules, safe parsing, line hashes, state table, synthesis and retry rules, duration measurement, timing lock, caption generation, silent mode. | The optional voice path has security and state rules that an agent must follow exactly. |
| `references/routing.md` | Work-to-skill table for `remotion-best-practices`, `remotion-docs`, `frontend-design`, `diagram-design`, `anatomy`, `canvas-design`, and `clear-guide-writing`. Briefs for each. Missing-skill fallback. | Mirrors Rhapsode's design routing and keeps visual and technical rules out of Mimesis. |
| `references/verification.md` | Three gates with check tables, deterministic versus review classification, evidence format, and blocking rule. | Completion criteria must be inspectable and consistent across runs. |
| `assets/plan.example.json` | A small valid example of `plan.json` with metadata, one continuity entity, two scenes, lines, narration object, transition, and caption reference. | The plan is the contract between the checker, the author, and the Remotion builder. An example removes field-name ambiguity. |
| `scripts/check_plan.py` | Deterministic checks for schema, IDs, references, continuity states, frame arithmetic, narration freshness, caption bounds, and sidecar agreement. Standard library only. | Structured drift between script, plan, audio, and captions is the most likely failure and is cheap to detect. |

**Optional only if needed**

- `assets/script-skeleton.md` is unnecessary if `references/narrative-and-script.md` shows the heading and line format in a short example.
- A separate `continuity.md` is unnecessary because continuity tokens and scene states belong in `plan.json`. If a human-readable continuity table helps review, the checker or author can print one from the plan.

**Deliberately exclude from v1**

- Storyboard image templates. The scene plan carries intent. Draw frames only when a scene is ambiguous.
- Effort levels, plan review stages, councils, scoring rubrics, iteration logs, and checkpoints. Parable owns iterative critique, and the user asked for a smallest workflow.
- A copied Remotion style guide, code snippets, or component templates. The installed Remotion skill owns them and changes with versions.
- A full ElevenLabs client library. Use a small request step that reads only the needed fields from current provider docs and records request metadata.
- A second prose linter. Reuse `clear-guide-writing/scripts/lint_style.py`.
- Multiple templates per artifact. One record template and one example plan are enough.

**Repository integration touchpoints when the skill is implemented**

- Add `mimesis` to the skill list and comparison table in `README.md`.
- Add `mimesis` to `install_core` and the help text in `install.sh`.
- Add `mimesis` to the packaging loop in `development/scripts/package_skill.py`.
- Record the design decision in `development/decisions.tsv`.
- State the `remotion-best-practices` dependency and how a user installs it, because `install.sh` does not manage it.

### Gaps

- No naming convention exists for a deterministic checker across production skills. One script is justified here, but whether the repository wants scripts inside skills is a maintainer decision.
- Whether `clear-guide-writing`'s linter handles a screenplay-style Markdown file depends on how script lines are written. It treats ordered list items as steps and ordinary prose as guide voice. A script format may need a small convention, such as fenced narration blocks, or a linter mode addition.
- Frontmatter wording and trigger phrases for Mimesis are not settled.

---

## 8. What do "individual status of the videos", "Manning video", and "plan the scenes remotely" mean?

### Takeaway

None of these phrases appears in the repository, so their meaning comes from the original request and remains unconfirmed. The report should state plausible readings and avoid designing hidden requirements around any one of them. The architecture above already supports per-run status, a user-supplied context label, and portable planning artifacts without committing to a particular reading.

### Cited Findings

- **No matches in the repository.** A search of the repository on 24 December 2026 for `Mimesis`, `Feynman`, `ElevenLabs`, `Manning`, `individual status`, and `scenes remotely` found no occurrences.
- **The target notes folder was empty.** The folder name `research_notes/Mimesis Feynman video lesson blueprint/` is the only place the name Feynman appears in this task's local context.
- **Parable has a per-run record.** Parable already writes one checkpoint per run with coverage, findings, next task, and paths. A per-video status can follow that pattern. Source: `skills/parable/assets/checkpoint.md` L3-25.
- **Remotion timeline markers support video feedback.** Markers store notes at frames or ranges in Studio and can be read and removed. Source: `remotion-studio/markers.md` L5-38.

### Inferences

**"Individual status of the videos"**

- Possible meanings:
  1. A per-video summary in a series that shows stage, gate, narration state, and output path.
  2. The status of each stage inside one video run.
  3. Reviewing each video separately instead of reviewing one combined output.
- Recommended handling: derive a short status block from artifacts for each run. Include stage completion, narration state (`off`, `in progress`, `complete`, `stale`), gate results, output path, and unresolved findings. Put it in `record.md` or the delivery note. If the user wants a multi-video series view, add a separate series index later. Do not build batch orchestration in v1.

**"Manning video"**

- Possible meanings:
  1. A video tied to a Manning book, course, or liveBook, which is audience or source context.
  2. A person, publisher, or channel named Manning.
  3. A deliverable label, project name, or typo for another word.
- Recommended handling: treat it as a user-supplied label or context. Do not encode Manning-specific behavior, styling, or sources. If it implies a book or course, add that material as a Rhapsode source. Confirm the title before using "Manning" in narration or on-screen text.

**"Plan the scenes remotely"**

- Possible meanings:
  1. Produce the narrative, script, and scene plan without local repository or Remotion access. Another person or agent builds from that portable handoff later.
  2. Use a remote model or service for scene planning.
  3. Plan scenes for remote or on-location filming.
- Recommended handling: make Stages 1 through 3 produce a self-contained, secret-free planning package that another operator can review or build from. `record.md`, `script.md`, and `plan.json` already serve that purpose. Do not assume a remote model workflow or location shooting.

**"Feynman video lesson blueprint" folder name**

- Possible meanings: a video about the Feynman technique, a Feynman-style explanation built from simple concrete examples, or content about Richard Feynman.
- Recommended handling: do not state which one is intended in the final report without confirmation. The workflow supports any of them because narrative choices live in `record.md`.

### Gaps

- The original sentence or conversation that produced these phrases is not in the repository or this assignment. All three interpretations are reasonable readings, not confirmed facts.
- If "individual status" means a machine-readable status file for an external tracker, no schema or consumer is known.
- If "Manning" names a specific source or licensee, source access and usage rights are unknown.
- If "remotely" means another agent plans while a local agent builds, the handoff format and shared folder path are unknown.


