# Resuming and change impact

Read this reference when resuming an in-progress series or changing an existing one. Do not reload [Series design](series-design.md). Keep the full series gate in view: it checks every episode plan, not only the episode you reopen.

## Focused resume

1. Read `.lesson/<series-slug>/series.json` and confirm the shared spine revision and hash. Send any factual or model change to Episteme, never into the spine directly.
2. For normal progression after the series review, produce the next unfinished episode. For a change, use the table below to list affected episodes.
3. Preserve completed episodes. Load `mimesis` for each affected episode from the earliest invalidated stage, then re-verify downstream gates. Reuse verified audio and renders when the change does not invalidate them.
4. After any change, run the full series gate from the project root:

   ```bash
   python3 <epos-dir>/scripts/check_series.py .lesson/<series-slug>/series.json --workspace-root .
   ```

   Do not replace this gate with `--spine` alone, which skips episode plan checks.
5. Update each episode's `completion`, `status`, `spineRevision`, and delivered paths only when those outputs exist. Record only video and caption paths that the episode delivered.

## Change impact

Use the shared spine revision to decide what to revisit:

| Change | Episodes to revisit |
|---|---|
| Shared spine revision changes for concepts taught only in episode A | Episode A, plus later episodes that recall those concepts if their wording changed |
| Shared narrator or pronunciation choice changes | All narrated episodes not yet final, or final episodes that need a new voice |
| Visual convention changes | Episodes that have not rendered; rendered episodes stay unless consistency requires a redo |
| Episode plan changes | Only that episode and later episodes whose recall prompts quote it |
| Series-level promise changes | Episodes that open or pay off the promise |

After updating the series pin, mark older episodes `status: "stale"`. For unaffected episodes, document why the change has no impact. Recheck their plans against the new revision before updating `spineRevision` and restoring status.

For a shared spine change, update `series.spine.revision` and `series.spine.sha256` from the validated spine. Run `check_plan.py plan.json --stage plan --sync-hashes` in each affected episode folder, then rerun the full series gate. Keep the original episode revision until reverification finishes.
