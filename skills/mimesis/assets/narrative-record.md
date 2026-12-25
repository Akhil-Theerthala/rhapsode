# Mimesis narrative record: {{Title}}

## Run options

- **Effort & tier:** {{low | medium | high}} (no length limit) | Tier {{A | B | C}} {{(Rhapsode depth if Tier C)}}
- **Sources & SHA-256:** {{paths and hashes for all supplied resources / verified claims}}
- **Learner & objective:** {{who watches, what they know, and what they can explain/predict/do after}}
- **Format & presentation:** `1920x1080 @ 30fps` | `chrome: "none"` | `captionsMode: "{{sidecar | burned}}"`
- **Narration:** {{`off`, or `elevenlabs` (`text-to-speech` skill) — `.env` path (never opened), model `eleven_v4`, chosen voice name/ID & profile}}
- **Sound design:** {{`minimal` when narrated — looping room tone + 4–6 micro-SFX kit via `sound-effects` skill / `narrate.py --generate-sfx`; or `off`}}
- **Render intent & paths:** {{preview only | render to `videos/<slug>.mp4` + `videos/<slug>.srt`}} | run folder `.mimesis/<slug>/`

## Presenter and retention plan

- **Voice energy baseline:** {{e.g., warm, curious, clear close-mic presenter — conversational, never monotone or salesy}}
- **10-second Cold Open ("What, then Why"):** {{striking scale, paradox, or broken intuition before naming the mechanism}}
- **Central question & starting misconception:** {{one answerable question; learner's likely wrong model in plain words}}
- **Curiosity loop & re-hooks:** {{open loop pulling across scenes + mid-video re-hooks / pattern interrupts}}
- **Vocal contrast map:** {{where pace accelerates, where volume drops to lean-in intimacy, where strategic silence lands}}
- **Narrative spine:** {{chosen spine}} | **Rejected alternative:** {{serious alternative and why it loses}}

## Visual style brief

- **4-token palette:** ground `{{#...}}`, primary ink `{{#...}}`, muted secondary `{{#...}}`, focal accent `{{#...}}`
- **Typography:** display `{{font}}`, body/mono `{{font}}` (`@remotion/google-fonts`)
- **Clean frame commitment:** full-bleed 16:9 cinema, `>=35%` negative space, progressive on-canvas reveals, zero HUD/chrome/persistent panels, `onScreen: ""` default when visuals speak.
- **Primary visual metaphor:** {{anchor object/motion carrying the invariant}} | **Rejected representation:** {{what lost and why}}

## Source coverage matrix

Cover every core insight across all supplied resources at every effort. Mirror every ID in `plan.json.insights`.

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

## Notation, fidelity limits, and runtime

- **Notation contract** *(when symbols appear across notations)*: {{`symbol` -> formal meaning / exact spoken wording / on-screen label / `claim:ID`}}
- **Simplification, analogy & claim limits:** {{where each model or analogy breaks; label stable, simplified, dated, or contested}}
- **Provisional runtime:** {{estimated seconds from `words / WPM + holds` (`155–180` WPM hooks/builds, `125–140` WPM dense math)}}

## Critique log

Withhold author rationale from fresh-context critics. Every `must-fix` requires evidence and resolution before Stage 4.

| Round | Critic | ID | Severity | Target | Evidence | Resolution |
|---|---|---|---|---|---|---|
| {{1}} | {{fresh-context / model / user / self}} | {{F01}} | {{must-fix / should-fix / optional}} | {{S01-L01 / CH01 / I01}} | {{source, test, or read-aloud check}} | {{Fixed / Rejected (reason)}} |
