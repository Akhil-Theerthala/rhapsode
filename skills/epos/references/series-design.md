# Series design and production

Read this reference in Epos Stages 1–3 and whenever resuming a series.

## Learning architecture

1. **Final learning goal:** State what a learner can do after the full playlist. Use Episteme to verify concepts and prerequisite order against this goal.
2. **Episode count:** Default to three or four episodes based on topic depth. A shallow topic may need two. A deep topic may need more than four. Explain any departure in `episodeCountRationale`.
3. **Central question:** Each episode answers one question. A question with several independent parts belongs in separate episodes.
4. **Distinct outcome:** Each episode teaches a capability no other episode teaches first. If two episodes claim the same outcome, merge them or move a concept.
5. **Worked example:** Each episode carries one worked example that makes its main idea concrete.

## Concept assignments

| Field | Rule |
|---|---|
| `primaryConceptIds` | Spine concept IDs first taught in this episode. Each core concept appears in exactly one episode. |
| `prerequisiteEpisodeSlugs` | Earlier episodes that teach required knowledge. Slugs must exist and have lower `order`. |
| `recallConceptIds` | Concepts from earlier episodes used through short recall prompts or fresh applications. |

A later episode may use an earlier concept. It must not re-teach the full explanation. Use one compact recall prompt, then apply the idea to a fresh case. Link to the single teaching home only in post-attempt feedback.

## Shared conventions

Record one series-wide value for each decision:

- **Notation:** symbols, variable names, units, and spoken forms. Copy exact `spokenForm` values from the shared spine.
- **Recurring examples:** anchor examples that stay consistent across episodes.
- **Visual conventions:** palette roles, fonts, stroke weights, negative-space targets, and metaphor tokens from `spine.visualHandoff`.
- **Pronunciation:** terms that need a fixed spoken treatment or pronunciation dictionary entry.
- **Narrator:** Set `voiceId` and `voiceName`. Record the model, settings, and delivery instructions in `notes`. Keep one voice unless the user asks for a change.

Set `appliesTo: "series"`. If an episode departs from a shared decision, record the reason in that episode's `record.md` and confirm it does not confuse continuity.

## Series manifest fields

Each episode entry records:

```json
{
  "order": 2,
  "lessonSlug": "binary-search-bound",
  "title": "Four halvings and one final check",
  "centralQuestion": "...",
  "learningOutcome": "...",
  "workedExample": "...",
  "primaryConceptIds": ["K03"],
  "prerequisiteEpisodeSlugs": ["binary-search-halving"],
  "recallConceptIds": ["K02"],
  "planPath": ".lesson/binary-search-bound/video/plan.json",
  "deliveredVideoPath": null,
  "deliveredCaptionsPath": null,
  "reviewPath": ".lesson/binary-search-series/parable/series/series-review.md",
  "completion": "plan",
  "status": "planned",
  "spineRevision": 1
}
```

Use `completion` as the honest state of the output:

- `plan` — episode plan exists and passes Stage 3 checks. No narration or video required.
- `preview` — Studio preview and contact sheets exist. No MP4 required.
- `final` — MP4, captions, and verification exist.

Use `status` for review state: `planned`, `plan-reviewed`, `previewed`, `rendered`, `verified`, `provisional`, or `stale`.

## Prepare all plans first

Do not generate narration or render any episode until every episode plan exists, pins the current shared spine revision, and passes the series review. This makes scope, prerequisites, and conventions cheap to change.

For each episode, invoke Mimesis Stages 1–3 with:

- Episode slug, title, central question, learning outcome, and worked example.
- Assigned `primaryConceptIds`.
- Earlier `recallConceptIds` and prerequisite episodes.
- Shared conventions.
- Path to the shared spine.

From each episode folder, run `check_plan.py plan.json --stage plan --sync-hashes`. Review each episode at Stage 3.5 before reviewing the series.

## Resuming and change impact

Use the shared spine revision to decide what to revisit:

| Change | Episodes to revisit |
|---|---|
| Shared spine revision changes for concepts taught only in episode A | Episode A, plus later episodes that recall those concepts if their wording changed |
| Shared narrator or pronunciation choice changes | All narrated episodes not yet final, or final episodes that need a new voice |
| Visual convention changes | Episodes that have not rendered; rendered episodes stay unless consistency requires a redo |
| Episode plan changes | Only that episode and later episodes whose recall prompts quote it |
| Series-level promise changes | Episodes that open or pay off the promise |

After updating the series pin, mark older episodes `status: "stale"`. For unaffected episodes, document why the change has no impact. Recheck their plans against the new revision before updating `spineRevision` and restoring status. Reuse verified audio and renders.

## Playlist index

Write `playlists/<series-slug>.md` in episode order. Include for each episode:

- Episode number, title, lesson slug, and central question.
- Video path and caption path.
- Completion and verification status.
- Outstanding review items.

List any provisional or stale episode near the top. Do not list files that do not exist. Link the series review and state the shared spine revision.
