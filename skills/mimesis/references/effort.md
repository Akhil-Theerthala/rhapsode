# Choose the effort

Effort sets the content scope and depth of the lesson. Use the same `low`, `medium`, and `high` content scopes as Parable. [Parable effort](../../parable/references/effort.md) is the source of truth for the scope definitions. The table below translates those scopes for video.

Effort is not a runtime limit or a production tier. Animation, choreography, scene count, voice work, previsualization, and verification stay at the same standard.

Use `medium` when the user names no effort, and state the resolved effort and content scope when the run starts. Accept `med` as shorthand for `medium`. An explicit user choice wins.

## Content contract

| Control | `low` | `medium` (default) | `high` |
|---|---|---|---|
| Identity | Exam checkpoint | Understanding pass | Mastery pass |
| Scope | Every core insight across all supplied resources, with its prerequisite closure. Source weight sets emphasis and check placement. | All essentials plus commonly missed distinctions, cases, missing steps, and one fresh application for each major misconception. | Full capability plus a connected prerequisite ramp, derivations, implementation, and diagnosis. |
| Video treatment | State each essential once with one concrete anchor and one check. Keep the treatment terse and skip optional extensions. | Show the mechanism, distinctions, missed steps, and applications. Check each major misconception. | Show prerequisite connections, derivations or symbolic traces, implementation, diagnosis, and boundary or failure cases. |
| Feynman work | Concrete case, question, one model, one test, name or rule, and check for each essential idea. | Full cycle with comparison, repair, and formal statement. | Full cycle with assumptions, limits, multiple tests, and return to the opening. |

Low effort still covers **all core insights** across the supplied resources. Source weight decides emphasis and where checks go. Source weight never grants permission to drop a core insight. When the video needs to be shorter, tighten the wording and remove restatement. Keep the core coverage.

Medium effort starts from the same full core coverage and adds the commonly missed distinctions, connecting steps, and applications that turn coverage into working understanding.

High effort starts from the same one-idea discipline and builds the capability to derive, implement, or diagnose. High effort deepens the content and adds new explanatory work. High effort stays within one lesson rather than combining two lessons or repeating a point.

## There is no video length limit

**There is no video length limit.** Effort sets no minimum, target, or maximum runtime. Scope comes first. Length follows from the content needed to teach that scope and the spoken words and holds it requires.

- Estimate runtime from the finished spoken script at the recorded pace plus holds.
- Set `targetSeconds` from the content budget. The checker validates the plan against that chosen target, not against an effort band.
- Cut a core insight only when the source contract removes it. Record every deferred non-core concept.
- Split a long lesson into parts when comprehension benefits. Let each part stand as a complete lesson. Effort sets no cap on the number of parts or their length.

## Rhapsode depth is separate

Rhapsode depth is a per-concept resolution setting. Effort is the video content contract. Do not derive one directly from the other.

When Tier C or expanded content needs Rhapsode, choose the Rhapsode depth that supplies the requested content scope and verify every new claim. When a verified lesson already supplies more depth than requested, select the content that serves the effort scope and record the rest as deferred. To raise effort from an existing lesson, expand verified content through Rhapsode before video planning.

## What stays the same

Use the same production standard at every effort. Scene count, transition choice, choreography, animation polish, previsualization, voice audition, captions, and verification depend on the lesson, not on the effort level.

- Build every lesson around the continuity stack and semantic transitions in [Scenes, continuity, and timing](scenes-and-continuity.md).
- Run the same previsualization: beat board, greybox animatic, boundary strip, sound-only listen, and muted greybox watch.
- Use the same voice audition, model settings, timing lock, and caption checks in [Narration, timing, and captions](narration-and-timing.md).
- Run all three verification gates and keep the same render permission rule.
- Give a low-effort video the same visual craft and choreography as a high-effort video. Low effort changes the amount and depth of content, not its presentation quality.

## Record the choice

Write the effort and selected content scope in `record.md`. Set `meta.effort` in `plan.json` to `low`, `medium`, or `high`. The checker validates the value only and sets no runtime, scene, transition, or choreography limit.
