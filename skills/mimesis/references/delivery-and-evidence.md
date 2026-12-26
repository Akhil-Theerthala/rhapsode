# Delivery and evidence (Stage 6)

Read this reference in Stage 6 for every completion level. For `final` renders, also read [Final render audit](final-render-audit.md).

Resolve delivery paths from the project root. Run verification against the real existence level.

## Completion levels

| Level | Required evidence | Manifest | Not required |
|---|---|---|---|
| **`plan`** | `check_plan.py --stage plan`, Stage 3.5 review closed, spine revision pinned | `completion: "plan"`, `deliveredPath: null`, `captionsPath: null` | Narration, Remotion build, preview, MP4 |
| **`preview`** | Plan complete, synced assets, Remotion Studio preview opens cleanly, contact sheets saved and audited | `completion: "preview"`, `deliveredPath: null`, preview evidence path | Final MP4, full render verification, human watch sign-off |
| **`final`** | Plan and preview complete, all applicable final audit gates, delivered MP4, SRT, human sign-off or provisional status | `completion: "final"`, real `deliveredPath` and `captionsPath`, `spineRevision`, `spineSha256`, `stale: false` | Nothing on the final path |

Never report an MP4 or caption file at the `plan` or `preview` level. For explicit Tier C waivers, leave spine fields null and mark every output unverified.

## Modality honesty rule

Deterministic scripts and vision inspection verify structure, timing, loudness telemetry, caption sync, and still pixels. They do not verify acoustic warmth, prosody, pronunciation nuance, subtle artifacts, or full-motion watch feel. Stage 6 `V3` caps at `4` (`PROVISIONAL` / `HUMAN_GATE_PENDING`) until explicit human listening and watch sign-off is recorded.

## Lean `verification.md` template

```markdown
# Mimesis verification: {{Title}}

- **Run folder:** `.lesson/<slug>/video/` | **Spine revision:** `{{N}}` (`{{sha256}}`) | **Depth:** `{{low/medium/high}}` | **Entry profile:** `{{novice/practitioner/advanced}}` | **Review effort:** `{{low/medium/high/ultra}}`
- **Completion:** `{{plan | preview | final}}` | **Presentation:** chrome=`none`, captionsMode=`{{sidecar/burned}}` | **Narration:** {{off, or voice name/ID + model}}
- **Outputs that exist:** `{{paths or None}}` | **Status:** {{Verified | PROVISIONAL (HUMAN_GATE_PENDING)}}

| Gate | Check | Result | Evidence |
|---|---|---|---|
| 1 | Spine coverage, promises, spoken lint (with `--spine` when linked), Stage 3.5 log, comprehension check | {{Pass/Fail/N/A}} | {{command output + record log}} |
| 2 | `check_plan.py --stage deliver`, leak scan (if provider used), caption/SRT sync | {{Pass/Fail/N/A}} | {{command output}} |
| 2 | ffprobe parity, ebur128 loudness/LRA, dialogue-stem silencedetect | {{Pass/Fail/N/A}} | {{LUFS, dBTP, LRA, stream match}} |
| 3 | Contact sheet, boundary stills, clean-frame and caption audit | {{Pass/Fail/N/A}} | {{paths and defects}} |
| 3 | Human listening, pronunciation, watch sign-off | {{Pass/HUMAN_GATE_PENDING/N/A}} | {{response or gap}} |

## Skipped checks and limits
{{Unrun or inapplicable checks with reasons, or None}}
```

Record skipped or inapplicable checks with reasons under `Skipped checks and limits`.

## Delivery note

Report completion level, runtime when rendered, resolution and fps, voice and caption mode, real output paths, spine revision, depth, `entry_profile`, review effort, coverage summary, Gate 1–3 evidence, and `Verified` or `PROVISIONAL` status.
