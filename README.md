# Rhapsode

Rhapsode builds one verified lesson. Parable critiques and refines it. Mimesis turns a verified lesson into one narrated video built with Remotion.

**v0.2.0**

## What we set out to do

- Ground lessons in a verified concept model.
- Keep reader load low and depth matched.
- Add a review loop with full history.

## What we expected

- Accurate lessons with passing checks.
- Defects fixed without losing verified content.
- Low effort stays terse. Higher depth adds new work.

## What we are getting

- Source audit, concept ledger, reference model, claim exports.
- One teaching home per point. Overall frame before case studies.
- Model, claim, browser, accessibility, and offline checks.
- Parable loop at four efforts, explicit reviewer models, full logs.

Scoring and the golden-reference suite are deferred.

## Rhapsode, Parable, and Mimesis

| | Rhapsode | Parable | Mimesis |
|---|---|---|---|
| Job | Build one verified lesson | Critique and refine a lesson | Turn verified content into one narrated lesson video |
| Run | One pass | Iterative loop | Six gated stages, content scope from Parable effort |
| Gate | Verification gates | Rubric gate | Plan, content, and rendered-output gates |
| Output | Lesson and checks | Versioned lesson and review log | Video, screenplay, scene plan, and verification record |

## Install

```sh
./install.sh --with-dependencies
```

Mimesis also requires the Remotion skill:

```sh
npx skills add remotion-dev/skills --skill remotion-best-practices
```

[`rhapsode`](skills/rhapsode/SKILL.md) · [`parable`](skills/parable/SKILL.md) · [`mimesis`](skills/mimesis/SKILL.md)
