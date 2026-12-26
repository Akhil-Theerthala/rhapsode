# Lint reference

`lint_style.py` checks local mechanics in Markdown and HTML without editing files. Hard diagnostics block under the house rules. Advisory notices prompt author review. Neither establishes factual accuracy, coherence, comprehension, or accessibility.

## Commands

Here `<lexis-dir>` is the installed skill directory, for example `~/.agents/skills/lexis`.

```bash
python3 <lexis-dir>/scripts/lint_style.py lesson.html --pedantic --summary
python3 <lexis-dir>/scripts/lint_style.py docs/ --register auto --pedantic --format json
python3 <lexis-dir>/scripts/lint_style.py --changed --spine .lesson/<slug>/spine/spine.json
python3 <lexis-dir>/scripts/lint_style.py docs/ --suggest
python3 <lexis-dir>/scripts/lint_style.py --explain tier1-slop
python3 <lexis-dir>/scripts/lint_style.py script-prose.md --register spoken --no-directives
python3 <lexis-dir>/scripts/lint_style.py --self-test
```

- `--pedantic` shows advisory notices. Without it, the run reports hard errors only. Advisories do not change a successful exit to failure.
- `--register auto|spec|step|guide|spoken` selects a mode. `auto` honors directives and defaults untagged prose to `guide`. An explicit register lints all prose in that one register and ignores inline switches.
- `--no-directives` ignores fences, frontmatter register data, and HTML register attributes. Use it with an explicit register for plain prose or existing narration inputs.
- `--format json` and `--json` return structured results. Existing fields stay compatible. Top-level fields are `files`, `errorCount`, and `advisoryCount`. Per-file fields are `path`, `errors`, and `advisories`. Issue fields are `line`, `register`, `severity`, `rule`, `message`, and optional `snippet`.
- `--stdin` or a `-` path reads stdin. Paths may be files, directories, or globs.
- `--self-test` runs the built-in regression suite and returns nonzero on failure.

Exit `0` means no hard errors. Exit `1` means at least one hard diagnostic remains. Exit `2` marks invalid arguments, missing inputs, or a usage failure.

## Focused options

### `--changed`

Check Markdown and HTML files reported by git as staged, unstaged, or untracked. Each matching file is checked as a whole so surrounding context is preserved. The option never edits files. Add `--spine PATH` when terminology or learner context matters.

### `--spine PATH`

Read a version 1 spine for learner context and terminology review. The spine may include an optional top-level `glossary` array:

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

`conceptId` and `preferred` are required. `aliases`, `spoken`, and `definition` are optional. Each entry requires a known concept ID, nonempty strings, and unambiguous preferred names and aliases. Existing spines without a glossary remain valid. Do not add a second glossary format.

Use the preferred term in prose. An alias hit produces an advisory so the author can check whether the change is intentional. Intentional synonyms are legitimate, and the advisory is not proof of an error. The `spoken` field guides narration when present, while `symbols[].spokenForm` stays authoritative for notation. In spoken text, use the spoken form when present.

`--spine` supplies learner context and terminology review only and never proves factual accuracy. Source claims, models, and learner settings belong to the spine owner, Episteme.

### `--suggest`

Offer non-mutating rewrite candidates for local mechanical cases. Each suggestion reports `span`, `rule`, `original`, `candidate`, `rationale`, `confidence`, and `preconditions`. The check withholds a rewrite when it could alter invariants, technical terms, or the claim's truth conditions. Read the rationale and preconditions, check meaning, then edit by hand where appropriate. The option never writes to user prose.

### `--summary`

Request a concise summary of the lint result to scan a large run or report. Read the individual diagnostics before fixing anything.

### `--explain RULE`

Explain one rule ID, its rationale, and its severity without editing files. Use the rule ID printed in a diagnostic. For example, `--explain tier1-slop` explains the house boilerplate rule.

## Inputs and directives

HTML prose takes `data-register="guide"`, `"spec"`, or `"step"` on containers or inline spans. `"spoken"` remains supported for narration compatibility. Legacy aliases remain accepted: `strict` maps to `spec`, `procedure` to `step`, and `narrative` to `guide`. Skip regions include `<script>`, `<style>`, `<svg>`, `<pre>`, `<math>`, and `data-lint="ignore"`.

Markdown prose takes fences such as `:::guide`, `:::spec`, `:::step`, and `:::spoken`. `:::checkpoint` marks `Q:` as `guide` and `A:` as `spec`. Legacy fences `:::script`, `:::worst`, `:::can-do`, and `:::strict` map to `spec`. Ordered list items use the strict step limit.

Code, math, URLs, quotations, interface labels, and glossary terms are masked or handled in context where applicable. Technical terms and allowed forms such as `I/O`, `TCP/IP`, and SI units stay valid. Masking is a heuristic, so verify that protected content was not misclassified.

## Severity classes

| Class | Examples | Author action |
|---|---|---|
| Hard structural error | Malformed, unknown, stray, or unclosed directives and unsupported spoken tags | Fix the markup or input before relying on the result |
| Hard house error | Strict text over 25 words in `spec`, over 20 words in `step`, or over six sentences in a `spec` paragraph. Strict punctuation, multiword boilerplate such as `delve into`, and spoken TTS or caption hazards | Fix the diagnostic or revise to meet the house convention |
| Advisory notice | Vague pronouns. Isolated style vocabulary such as `utilize`, `tapestry`, `vibrant`, `testament`, or `boast`. Contextual terms such as `landscape` or `leverage`. Guide length and punctuation, flagged glossary aliases, and HTML semantic checks | Review in context and keep or revise with a reason |
| Author judgment | Truth, source fit, order, coherence, comprehension, learner fit, analogy limits, productive gaps, and factual errors | Decide with sources, the reader's task, and the artifact owner |

Strict text keeps STE-lite length and punctuation limits as house rules. Hard errors also cover multiword boilerplate, structural faults, and spoken caption hazards. Vague pronouns and isolated vocabulary are advisory because a legitimate technical use can look identical to filler.

In `spoken`, semicolons, non-URL slashes, raw SSML, leaked display audio tags, and stiff written transitions remain hard. Em dashes remain available for spoken phrasing. The spoken checks stay compatible with the narration pipeline, but narration writing belongs to Akroasis.

## Compatibility and ownership

Preserve the script path, CLI flags, public Python functions, error codes, exit behavior, and existing JSON fields. Keep `--register spoken` and `--no-directives` working for existing scripts. The linter uses Python 3.9 or newer and the standard library, installs with the skill, and discovers peers through trusted locations. During migration, consumers still find legacy `clear-guide-writing` installations.

Hard diagnostics are deterministic checks of local conventions or structure, not a verdict on clarity, truth, or learning. When a diagnostic conflicts with a verified invariant, do not delete the invariant to satisfy the linter. Restructure the prose or escalate the conflict. Report factual and model issues to their owner, and report editorial disputes as judgment calls with the passage and rationale.
