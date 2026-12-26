# Parable Checkpoint: {{Title}}

## Run

- **Modality Pack & Stage:** {{Web (W1–W3) | Video-Plan (V1–V3, Stage 3.5) | Video-Render (V1–V3, Stage 6) | Series}}
- **Review Effort / Depth / Entry Profile:** {{low|medium|high|ultra}} / {{low|medium|high}} / {{novice|practitioner|advanced}}
- **Review Strategy & Seat Map:** {{council|advisor|self-critique}} · `degraded_diversity: {{false|true}}` · `independent_review: {{available|unavailable}}` — {{seat -> exact model ID + reasoning effort}}
- **Status:** {{Verified | Provisional (reason / degraded_diversity / independence / HUMAN_GATE_PENDING) | Threshold not met}}
- **Active Version (`manifest.json`):** `modalities.{{html|video}}.activeVersion = {{vN}}` · `spine.revision: {{N}}` · `spine.sha256: {{hash}}`
- **Spine Revision Behind Deliverable:** `modalities.{{html|video}}.spineRevision = {{N}}` · `stale: {{false|true}}`
- **Canonical / Delivered Paths:** `{{html/lesson.html -> lessons/<slug>.html | video/plan.json -> Mimesis Stage 4–6 (completion: plan | preview | final) | playlists/<series-slug>.md}}`
- **Workspace:** `.lesson/{{slug}}/` (`spine/`, `manifest.json`, `parable/{{html|video|series}}/`, `{{html|video}}/`)

## Coverage (`spine.json` concept IDs)

| Concept ID (`spine.json`) | Name | Status | Reason or boundary note |
|---|---|---|---|
| `{{K01}}` | {{Concept name}} | {{core|prereq|boundary|deferred}} | {{Why covered, bounded, or deferred (`deferReason`)}} |

- **Demonstrated Capabilities:** {{What the learner can now predict, construct, or diagnose}}
- **Comprehension Gate (if active):** {{PASS (0 blocking) | FAIL (open items) | N/A}}
- **Open / Deferred Findings:** {{Finding IDs with `[SEVERITY] [CODE]`, or None}}
- **Human Sign-Off (Video Stage 6):** {{Passed | HUMAN_GATE_PENDING (audio taste, pronunciation, watch feel) | N/A}}
- **Next Recommended Task:** {{Next topic, review effort, depth, `entry_profile`, or Mimesis Stage 4–6 handoff}}

## Resume

Continue with `continue {{slug}} at <effort | depth | entry_profile>`. Reuse `.lesson/{{slug}}/spine/` (`spine.json`, `exports.json`, `review.json`), `.lesson/{{slug}}/manifest.json`, and earlier snapshots under `.lesson/{{slug}}/parable/{{html|video}}/versions/`. Request spine changes through Episteme.
