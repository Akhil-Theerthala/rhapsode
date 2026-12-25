# Critique gate

Read this reference after Stage 3 and before Stage 4. The gate reviews the planning package while every change is still cheap. The gate catches typos, wrong examples, weak checks, and narrative gaps before Stage 4 locks voice and captions and before Stage 5 builds the video.

## Choose the critic

Use one critic per round unless the user names more. Record the choice in `record.md`.

- **Self-critique:** the author reviews the package against the checklist below. Self-critique needs no extra setup.
- **Fresh-context critic:** a new agent session receives only the sources and the planning artifacts. Fresh eyes catch what the author's context hides.
- **Other-model critic:** a reviewer model the user names. Confirm the exact model identifier before dispatch.
- **User reviewer:** the user or a domain reviewer the user names reviews the package.
- **Parable:** when it is installed and the user asks, `parable` can review the planning package as a lesson draft.

A fresh context or another model gives stronger independence than self-critique. The author's context favors the author's own choices. When the user names a critic or model, use it. Otherwise use a fresh-context critic when available, and self-critique when not.

## Inputs

Give the critic the supplied sources and these files:

- `record.md`
- `script.md`
- `plan.json`
- `timeline.json`

Withhold earlier drafts, approval history, and the author's reasoning from a fresh-context critic. A critic who cannot see why a choice was made judges the artifact the learner will receive.

## Review checklist

- **Typos and display text:** spelling, punctuation, unit symbols, line IDs, and on-screen labels.
- **Examples and claims:** every worked example, number, direction, unit, and qualifier agrees with the sources and claim records.
- **Coverage:** every core insight maps to a chapter and a check, and every deferral has a reason.
- **Chapters and checks:** each chapter has one main idea, a real question, and a check with an answer. The check tests the main idea.
- **Promises:** every spoken or on-screen promise has a later delivery line.
- **Narrative:** the through-line connects every chapter. The opening gives a concrete entry point and earns attention. Transitions earn their place.
- **Continuity:** anchors and state changes stay visible, transitions keep their carrier, and no speech crosses a transition midpoint.

`check_plan.py` already covers structure, provenance, IDs, and timing. The critic spends attention on meaning, accuracy, and teaching quality.

## Findings

Ask the critic for findings, not rewrites. Record each finding in the critique log in `record.md`.

- **Must-fix:** a typo, factual error, wrong example, invalid claim, missing core coverage, broken check, or promise without delivery. A must-fix finding needs a source, calculation, or check as evidence.
- **Should-fix:** a clarity or narrative problem that weakens understanding. State the cost and a proposed replacement.
- **Optional:** a preference or polish idea. The author may accept or decline it.

Each finding names one target ID, such as a line, scene, chapter, insight, or promise ID. Each finding also names one concrete correction. The critic leaves the artifacts unchanged. The author triages each finding and edits the stage that owns an accepted change.

## Triage and rerun

1. Resolve every must-fix finding, or reject it with a written reason and evidence.
2. Apply accepted edits in their owning stage. A narrative, coverage, or claim finding reopens Stage 1. A wording or display-text finding reopens Stage 2. A scene, cue, or continuity finding reopens Stage 3. When a fix changes an insight, claim, or coverage row, start at Stage 1.
3. Rerun the affected stage checks and derive `timeline.json` again:

   ```bash
   python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --write-timeline timeline.json
   python3 "$MIMESIS/scripts/check_plan.py" plan.json --stage plan --extract-prose script-prose.md
   ```

4. Run a second round when the first round changed claims, examples, chapters, or many lines. Stop after two rounds and escalate open disagreements to the user.

**Ready when:** Every must-fix finding is resolved or rejected with a reason. Every accepted edit is in its owning stage, and the Stage 3 checks pass again. The critique log records the critic, each finding, and its resolution.

The gate always runs in some form because self-critique needs no extra reviewer. When the user waives the gate, record the waiver in `record.md`.

## Late findings

A review after Stage 4 treats every finding as an edit. Start from the earliest invalidated stage and rerun each downstream gate. A caption-only typo reopens Stage 4. A spoken-line typo reopens Stage 2. A wrong example reopens Stage 1 or Stage 2. A narrative change reopens Stage 1.
