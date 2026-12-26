# Change review, revisions, and rollback

Read the full reference before editing a verified spine or after a spine change. For routine handoffs, read only [Bounded handoff to written and spoken tasks](#bounded-handoff-to-written-and-spoken-tasks).

## Ownership

Episteme owns the verified spine, including `glossary`, learner settings, sources, concepts, symbols, claims, revisions, and exports. Episteme is the only skill that edits `.lesson/<slug>/spine/{spine.json,exports.json,model.*}`.

- **Rhapsode** reads the spine to build a lesson. Rhapsode requests a change when presentation work discovers a factual, learner, or term problem.
- **Lexis** reads relevant spine terms for written prose. Lexis requests term or factual changes through Episteme.
- **Mimesis** reads the spine to plan a video. Mimesis requests a change when scripting or visual work discovers a factual, learner, or term problem.
- **Akroasis** reads relevant spine terms and symbols for spoken lines. Akroasis requests term or factual changes through Episteme.
- **Epos** uses Episteme to define a series goal and shared spine, then assigns concepts to episodes.
- **Parable** never edits the spine. It sends a correction request with evidence. For a rollback, it selects the target revision and asks Episteme to restore it.

Episteme records every accepted change as a new revision. Written and spoken task owners treat the spine as read-only.

When Episteme is unavailable, consumers stop and ask the user to install it. Do not patch the spine directly.

## Bounded handoff to written and spoken tasks

Send only the slice a task needs: the active passage, learner goal, `depth`, `entry_profile`, and relevant prior knowledge from `entryState` and prerequisite concepts. Include relevant glossary entries with `conceptId`, `preferred`, `aliases`, `spoken`, and `definition`. Include relevant factual conditions: claim scope, hedge notes, counterexamples, concept boundaries, and approved deferrals.

For spoken tasks, include available `spoken` forms and exact `symbols[].spokenForm` values. `symbols[].spokenForm` remains authoritative for notation. For written tasks, include `preferred` terms and definitions. Treat aliases as review prompts, not automatic replacements. Never require both authoring guides. Each task loads only its own writing guide.

## When a new review is required

Every accepted change increments `spine.revision`. Record the trigger and checks in `review.json`.

| Change | Required review before the new revision is current | Affected outputs |
|---|---|---|
| **Source added, removed, or changed** | Re-hash file sources; audit every claim and model rule that cites the source; update counterexamples and exports | Deliverables teaching affected claims |
| **Scope or concept changed** | Re-check coverage, prerequisite DAG, symbols, claims, model rules, and exports; re-run Stage 1–2 plan review | Deliverables teaching affected concepts |
| **Learner setting changed** (`entry_profile` or `depth`) | Re-check prerequisite ramp, worked-example fade, assessment level, and notation order; content claims may stay unchanged | All deliverables for that scope |
| **Glossary term changed** (entry, preferred name, alias, spoken form, or definition) | Revalidate glossary names, IDs, and spoken forms; review aliases; re-audit affected claims when meaning changes | Deliverables that teach or speak affected terms |
| **Model changed** | Regenerate `exports.json`; rerun every applicable `R1`–`R6` and `P1` regime; verify counterexamples; then sync hashes | Deliverables using changed values or claims |
| **Presentation-only metadata changed** (`visualHandoff` in spine) | Validate symbols and metaphor concept IDs; no factual re-review | HTML and video visual identity |
| **Rollback to an earlier snapshot** | Restore the selected spine files with a new revision; revalidate; record why the later revision failed | Deliverables built on either side of the rollback |
| **Typo in summary with no claim meaning change** | Re-run validation and hash checks; record the edit | Deliverables quoting changed text |

A change is not current until `review.json` lists what passed and what remains open. Open checks block promotion of affected deliverables.

## Review record

Write `.lesson/<slug>/spine/review.json` matching [review.example.json](../assets/review.example.json):

```json
{
  "spineSlug": "binary-search",
  "spineRevision": 2,
  "trigger": "model",
  "entry_profile": "practitioner",
  "depth": "medium",
  "checksPassed": ["source-hashes", "spine-validation", "exports-fresh", "model-regimes"],
  "checksOpen": [],
  "affectedDeliverables": ["html", "video"],
  "notes": "Regenerated exports after fixing the binary-search comparison count."
}
```

Use `glossary` as the `trigger` value for term-only changes. Use these check names consistently: `source-hashes`, `scope-coverage`, `prerequisite-dag`, `spine-validation`, `model-regimes`, `counterexample`, `exports-fresh`, `claim-audit`, `plan-review`, `learner-settings`, `html-gates`, `video-gates`.

If a check cannot run, put it in `checksOpen` with a reason. An open `source-hashes`, `exports-fresh`, or `claim-audit` check blocks use of the spine.

## Rollback procedure

1. Receive the target snapshot or revision from Parable or the user.
2. Record the live revision before restoring `spine.json` and any archived model files to `.lesson/<slug>/spine/`.
3. Set `revision` to one more than the recorded live revision.
4. Write `review.json` with trigger `rollback`, the selected source revision, and the reason.
5. If the model uses exports, regenerate them for the new revision. Run `validate_spine.py --sync-hashes`.
6. `--sync-hashes` flags every deliverable built on a different revision as stale. Report which outputs must be rebuilt or restored.
7. Tell Rhapsode, Mimesis, or Epos to rebuild affected deliverables and record the new revision.

## Recording a deliverable as current

After the owner rebuilds and verifies a deliverable against the new spine:

1. Update `.lesson/<slug>/manifest.json` `modalities.<modality>.spineRevision` and `spineSha256` to the current spine.
2. Set `modalities.<modality>.stale: false` and remove `staleReason`.
3. Update `updatedAt`.
4. Keep earlier Parable snapshots untouched under `parable/<modality>/versions/`.

Do not clear `stale` without re-running the affected deterministic gates. A new hash without new verification is stale evidence.
