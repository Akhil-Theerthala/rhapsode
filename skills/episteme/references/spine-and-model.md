# Spine schema, reference model, and exports

Read this reference in Episteme Stages 2 and 3 and when refreshing a model, export, or hash.

## `spine.json` contract

Match [spine.example.json](../assets/spine.example.json). Schema version stays `1` so older valid workspaces stay readable.

| Field | Rule |
|---|---|
| `version` | `1` |
| `slug` | Stable lesson slug; matches `exports.json.spineSlug` |
| `title` | Non-empty lesson title |
| `depth` | `low`, `medium`, or `high` |
| `entry_profile` | `novice`, `practitioner`, or `advanced`; legacy aliases accepted |
| `revision` | Positive integer; increments on every accepted spine change |
| `entryState` | Non-empty list of `E01`-style `{id, label}` assumptions |
| `sources` | `SRC01`-style records with kind and hash rules |
| `concepts` | `K01`-style records with status, source status, grounding pattern, boundary, and source refs |
| `edges` | `requires`, `causes`, `contrasts_with`, or `example_of`; `requires` and `causes` form an acyclic DAG |
| `symbols` | `SYM01`-style records; strict 1:1 mapping between symbol, quantity, spoken form, and on-screen form |
| `glossary` | Optional term records with required `conceptId` and `preferred`, plus optional `aliases`, `spoken`, and `definition` |
| `claims` | `C01`-style atomic records with scope, counterexample, concept IDs, source IDs, and export key when computed |
| `model` | `mode` (`executable`, `truth_table`, or `none`), `scriptPath`, `command`, `exportsPath`, `exportsSha256` |
| `visualHandoff` | Optional semantic theme, palette, typography, symbol roles, and metaphors |

Do not add unknown keys. Keep concept IDs stable across revisions and downstream deliverables. `glossary` is optional, so existing version 1 spines remain valid.

### Concept grounding rules

- A non-deferred `core` or `prereq` concept must trace from `entryState` or from a concept with `sourceStatus: "assumed"` through non-deferred `requires` or `causes` edges.
- An unused `prereq` that feeds no core concept fails validation.
- A core or prereq concept cannot depend on a deferred concept.
- `deferred` concepts require a non-empty `deferReason`.
- `REFUTATION_POE` requires a genuine misconception; use `CONTRASTING_CASES`, `WORKED_TO_FADED`, or `DIRECT_GROUNDING` otherwise.

### Claim rules

- Computed claims need a non-empty `predicate` and unique `exportKey`.
- Non-computed claims keep `exportKey: null`.
- Claims with `kind` `computed` or `boundary` need a concrete `counterexample`.
- `epistemic` values other than `verified` need a `hedgeNote`.
- `source_fact` claims need at least one `sourceRef`.

### Symbol rules

`symbol`, `quantity`, `spokenForm`, and `onScreen` each form a 1:1 mapping within the spine. `spokenForm` must be safe for speech synthesis: no semicolon, slash token, LaTeX, XML/SSML, or bracketed tag.

### Glossary rules

Each glossary entry requires a `conceptId` from `spine.concepts` and a non-empty `preferred` string. Optional `aliases` is a list of non-empty strings. Optional `spoken` and `definition` are non-empty strings. Unknown keys fail validation.

Preferred names and aliases must be unique across entries, ignoring case. Blank names fail validation. An entry may use the same string for `spoken` and `preferred`. Intentional synonyms are legitimate and belong in `aliases`. A flagged alias prompts review.

An available `spoken` form guides narration. `symbols[].spokenForm` remains authoritative for notation.

Example for the binary-search spine:

```json
{
  "glossary": [
    {
      "conceptId": "K02",
      "preferred": "search interval",
      "aliases": ["search window"],
      "spoken": "active search interval",
      "definition": "The positions still under consideration."
    }
  ]
}
```

## Adaptive model oracle regimes

Declare `model_types` in `exports.json`: `continuous`, `piecewise`, `stochastic`, `discrete_table`, `state_machine`, `graph_structural`, or a combination. Run every applicable regime.

| Regime | Applies to | Required assertion |
|---|---|---|
| `R1_NOMINAL` | All `model_types` | Every worked case, UI preset, and exercise initial state derives from a legal origin or asserted invariant |
| `R2_BOUNDARY_EXTREMES` | Continuous, piecewise, stochastic, state machine, graph structural; optional for discrete table | Closed endpoints, open approaches, terminal or cyclic states, and empty graphs use 2-value boundary analysis |
| `R3_THRESHOLD_BRACKET` | Piecewise and state machine; optional for thresholded stochastic | For every threshold or guard `t`, test `t - eps`, `t`, and `t + eps` and check the declared tie rule |
| `R4_DEGENERATE` | All `model_types` when legal | Zero, empty, singleton, and tied inputs yield finite output or a documented sentinel |
| `R5_INVALID_REJECTION` | All executable models | Out-of-domain inputs, illegal transitions, and type mismatches raise `ValueError` or `TypeError` |
| `R6_METAMORPHIC_INVARIANT` | Continuous, piecewise, stochastic, state machine, graph structural; optional for discrete table | At least two domain-true invariants hold: conservation, monotonicity, invariance, safety, or reachability |
| `P1_CROSS_RUNTIME_PARITY` | Any lesson with a JavaScript widget | Inline `window.RhapsodeModel` matches every `exports.json.test_vectors` entry via exact match or PEP 485 `isclose(rel_tol=1e-9, abs_tol=1e-12)` |

Keep execution phases separate. Simulate forward from legal initial states. Audit every rule against sources with a fresh reviewer when available.

## `exports.json` contract

Match [exports.example.json](../assets/exports.example.json). Required fields:

- `version: 1`, `spineSlug` matching `spine.slug`, and `spineRevision` matching `spine.revision`.
- `modelSha256` — lowercase SHA-256 of `model.scriptPath` for executable models, or `null` for truth tables.
- `model_types` and `prng_seed` — integer seed when `stochastic` is present.
- `values` — every worked number, preset, and exercise state.
- `claims` — object keyed by `exportKey`; each record has `passed: true`, `counterexamplePassed: true`, non-empty `clause`, `operands`, `rendered`, `result`, and `tolerance`.
- `test_vectors` — `[{fn, inputs, expected, tol}]` whenever any JavaScript widget exists.

Use unrounded operands for claim predicates. Test at least one discriminating counterexample that flips the verdict. For stochastic models, isolate RNG state with `random.Random(seed)` and verify a small validation seed set or an analytic bound.

## Hash freshness and stale outputs

`--sync-hashes` enforces this order:

1. Read `exports.json`.
2. For executable models, compare `exports.modelSha256` with the current model script digest. A mismatch is stale. Stop and tell the author to regenerate exports.
3. Compare `exports.spineRevision` with `spine.revision`. A mismatch is stale. Stop.
4. Recompute `spine.model.exportsSha256`.
5. Update `manifest.json` `spine.sha256` and `spine.revision`.
6. Flag any modality whose recorded `spineSha256` or `spineRevision` differs as `stale: true`.

Never overwrite an old result's model digest with a new model's digest. Regenerate results first.

Mimesis runs Episteme validation before it records `spineRef`. Use `check_plan.py plan.json --stage plan --sync-hashes` while planning.

## Manifest fields for deliverables

Each modality records the spine it was verified against:

```json
"modalities": {
  "html": {
    "activeVersion": "v1",
    "spineRevision": 1,
    "spineSha256": "<sha256>",
    "stale": false
  }
}
```

After rebuilding and re-verifying a flagged deliverable, record the current revision and hash and set `stale: false`.
