# Choose the effort

Effort sets the content scope and depth of the lesson. Use the same `low`, `medium`, and `high` content identities as Parable. Keep this reference self-contained. If Parable is installed, keep the content scopes aligned and record any deliberate difference.

Effort is not a runtime limit or a production tier. Animation, choreography, scene count, voice work, previsualization, and verification stay at the same standard.

Use `medium` when the user names no effort, and state the resolved effort and content scope when the run starts. Accept `med` as shorthand for `medium`. An explicit choice wins. Map a request for `ultra` to `high` and say so.

## Content contract

| Control | `low` | `medium` (default) | `high` |
|---|---|---|---|
| Identity | Exam checkpoint | Understanding pass | Mastery pass |
| Scope | Every core insight across all supplied resources, with its prerequisite closure. Source weight sets emphasis and check placement. | All essentials plus commonly missed distinctions, cases, missing steps, and one fresh application for each major misconception. | Full capability plus a connected prerequisite ramp, derivations, implementation, and diagnosis. |
| Video treatment | State each essential once with one concrete anchor and one check. Keep the treatment terse and skip optional extensions. | Show the mechanism, distinctions, missed steps, and applications. Check each major misconception. | Show prerequisite connections, derivations or symbolic traces, implementation, diagnosis, and boundary or failure cases. |
| Feynman work | Concrete case, question, one model, one test, name or rule, and check for each essential idea. | Full cycle with comparison, repair, and formal statement. | Full cycle with deeper stress tests, multiple contrasts, and stronger diagnostic checks. |

Low effort still covers **all core insights** across every supplied resource. Source weight decides emphasis and where checks go. Source weight never permits dropping a core insight.

Mimesis low differs from Parable low in one place. When assessment evidence is absent, Parable low may stop at an 80 percent Pareto cutoff. Mimesis low covers all core insights and never applies that cutoff.

Medium starts from the same full core coverage and adds the commonly missed distinctions, connecting steps, and applications that turn coverage into working understanding.

High starts from the same core coverage and builds the capability to derive, implement, or diagnose. High deepens one through-line with additional explanatory work rather than combining unrelated lessons or repeating a point.

Labeling limits, assumptions, and returning to the opening happen at every effort. High adds deeper stress tests, not the first mention of limits.

## There is no video length limit

**There is no video length limit.** Effort sets no minimum, target, or maximum runtime. Scope comes first. Length follows from the content needed to teach that scope and the spoken words and holds it requires.

- Estimate runtime from the finished spoken script at the recorded pace plus holds.
- Record the provisional runtime in `record.md`. Derive exact timing in `timeline.json`.
- Cut a core insight only when the coverage matrix and supplied resources no longer require it. Record every deferred non-core concept with a reason.
- Split a long lesson into complete parts when comprehension benefits. Each part gets its own run folder, plan, timeline, and delivery. Effort sets no cap on the number of parts or their length.

## Rhapsode depth is separate

Rhapsode depth is a per-concept resolution setting. Effort is the video content contract. Do not derive one directly from the other.

When Tier C or expanded content needs Rhapsode, choose the Rhapsode depth that supplies the requested content scope and verify every new claim. When a verified lesson already supplies more depth than requested, select the content that serves the effort scope and record the rest as deferred. To raise effort from an existing lesson, expand verified content through Rhapsode before video planning.

## What stays the same

Use the same production standard at every effort. Effort sets no scene quota, transition menu, or choreography limit.

- Build every lesson around the continuity stack and semantic transitions in [Scenes, continuity, and timing](scenes-and-continuity.md).
- Run the same previsualization: beat board, greybox animatic, boundary strip, and contact-sheet review.
- Use the same voice profile or audition, model settings, timing, caption checks, and audio QA in [Narration, timing, and captions](narration-and-timing.md).
- Run the same critique gate between Stages 3 and 4, with one critic and the same readiness bar.
- Run all three verification gates and keep the same render permission rule.
- Give a low-effort video the same visual craft and choreography as a high-effort video.

## Record the choice

Write the effort and selected content scope in `record.md`. Set `meta.effort` in `plan.json` to `low`, `medium`, or `high`. The checker validates the value only and sets no runtime, scene, transition, or choreography limit.
