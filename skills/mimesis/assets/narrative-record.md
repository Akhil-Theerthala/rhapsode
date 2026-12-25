# Mimesis narrative record: {{Title}}

## Run options

- **Effort, `entry_profile` & tier:** {{low | medium | high | ultra}} (no length limit) | `entry_profile`: {{novice | course_baseline | advanced}} | Tier {{A | B | C}} | **Spine:** {{`../spine/spine.json` or `null` (standalone)}}
- **Manifest pointer:** `.lesson/<slug>/manifest.json` (`modalities.video.{activeVersion,planPath,deliveredPath,captionsPath,parableDir}`)
- **Sources & SHA-256:** {{inherited from `spine.json`, or paths and hashes for all supplied resources}}
- **Learner floor & objective:** {{who watches, assumed background (`ultra`: literacy + everyday arithmetic only), and target capability}}
- **Format & presentation:** `1920x1080 @ 30fps` | `chrome: "none"` | `captionsMode: "{{sidecar | burned}}"`
- **Narration:** {{`off`, or `elevenlabs` — `.env` path (never opened), model `eleven_v4`, `languageCode`, chosen voice name/ID & profile}}
- **Sound design:** {{`minimal` when narrated — looping room tone (`-22 dB` relative gain) + 4–6 micro-SFX via `narrate.py --generate-sfx`; or `off`}}
- **Render intent & paths:** {{preview only | render to `videos/<slug>.mp4` + `videos/<slug>.srt`}} | run folder `.lesson/<slug>/video/`

## Presenter and retention plan

- **Voice energy baseline:** {{e.g., warm, curious, clear close-mic presenter — conversational, never monotone or salesy}}
- **10-second Cold Open ("What, then Why"):** {{striking scale, paradox, or real broken intuition before naming the mechanism}}
- **Central question & starting misconception:** {{one answerable question; learner's genuine misconception in plain words}}
- **Curiosity loop & re-hooks:** {{open loop pulling across scenes + 60–90 s micro-rehooks / pattern interrupts}}
- **Vocal contrast map:** {{where pace accelerates (155–185 WPM), drops to lean-in intimacy, or slows (125–145 WPM) with strategic silence}}
- **Narrative spine:** {{chosen spine}} | **Rejected alternative:** {{serious alternative and why it loses}}

## Visual style brief

- **4-token palette (`>= 7:1` ink contrast, 4:2:0 safe):** ground `{{#...}}`, primary ink `{{#...}}`, muted secondary `{{#...}}`, focal accent `{{#...}}` {{(from `spine.json::visualHandoff` if present)}}
- **Typography (`>= 28–32 px` floor):** display `{{font}}`, body/mono `{{font}}` (`@remotion/google-fonts`)
- **Clean frame commitment:** full-bleed 16:9 cinema, `chrome: "none"`, `>= 35%` negative space, EBU Title Safe (`96×54 px` + `140–160 px` bottom buffer), `>= 2.5 px` / `>= 3.5 px` strokes, `onScreen: ""` default.
- **Primary visual metaphor:** {{anchor object/motion carrying the invariant}} | **Rejected representation:** {{what lost and why}}

## Source coverage matrix

Cover every core insight across all supplied resources at every effort (zero silent Pareto cuts). Mirror every ID in `plan.json.insights` (and `spine.json.concepts` when linked).

| Insight ID | Source & section | Core insight (with prerequisites) | Chapter | Status / deferral reason |
|---|---|---|---|---|
| {{I01}} | {{Source}} | {{Core insight}} | {{CH01}} | {{core, or deferred: reason}} |

## Chapter and promise map

| Chapter | Question | Main idea | Scenes | Optional check line |
|---|---|---|---|---|
| {{CH01}} | {{Answerable question}} | {{Single load-bearing idea}} | {{S01, S02}} | {{S02-L03 or none}} |

| Promise ID | Curiosity promise (stakes, not syllabus) | Spoken by | Delivered by |
|---|---|---|---|
| {{P01}} | {{e.g., Why 1 billion sorted names takes only 30 guesses}} | {{S01-L03}} | {{S02-L04}} |

## Notation, analogy ladder (`ultra`), limits, and runtime

- **Notation contract** *(inherited from `spine.json.symbols` when linked)*: {{`symbol` -> formal meaning / exact `spokenForm` / on-screen label / `claim:ID`}}
- **Zero-Background Analogy Ladder** *(required when `effort == "ultra"`)*:

| Concept / Symbol | Everyday concrete anchor (literacy + arithmetic) | First introduced (Line ID) | Analogy breaking point (`boundary` Line ID) |
|---|---|---|---|
| {{Term/symbol}} | {{Concrete everyday anchor}} | {{S01-L01}} | {{S01-L04}} |

- **Simplification, analogy & claim limits:** {{where each model or analogy breaks; label verified, simplified, dated, or contested}}
- **Provisional runtime:** {{estimated seconds from `words / WPM + holds` (`155–185` WPM hooks/builds, `125–145` WPM dense pivots)}}

## Critique log (Stage 3.5 — Core-7 + `V1–V3`)

Withhold author rationale from blind reviewers. Every `HARD_FAULT` and `MUST_FIX` (including the `ultra` Novice-Viewer Script Check) requires resolution before Stage 4.

| Round | Critic / Role | ID | Severity | Code | Target | Evidence | Resolution |
|---|---|---|---|---|---|---|---|
| {{1}} | {{blind-critic / novice-viewer / parable}} | {{F01}} | {{HARD_FAULT / MUST_FIX / POLISH}} | {{FACT / SCOPE / ORDER / GROUND / LOAD / PRACTICE / VISUAL / ACCESS / PACING / AUDIO_SPEC}} | {{S01-L01}} | {{source, check, or read-aloud evidence}} | {{Fixed / Rejected (reason)}} |
