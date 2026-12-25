# Rhapsode, Parable, and Mimesis

Rhapsode builds one verified lesson. Parable critiques and refines it. Mimesis turns one verified content scope into a captioned or narrated video lesson built with Remotion.

**v0.3.0**

## What we set out to do

- Ground lessons and videos in verified content and explicit source coverage.
- Keep reader and viewer load low and depth matched to the requested scope.
- Add a review loop with full history for lessons.
- Make video planning, continuity, narration, and delivery checks reproducible.

## What we expect

- Accurate lessons and videos with passing checks.
- Defects fixed without losing verified content or core insights.
- Effort changes content scope only. Production quality stays constant.
- No video length limit. Runtime follows content coverage.

## What we are getting

- Source audit, concept ledger, reference model, and claim exports.
- One teaching home per point and an overall frame before case studies.
- Model, claim, browser, accessibility, and offline checks for lessons.
- Parable review at four efforts with explicit reviewer models and full logs.
- Mimesis coverage matrices, chapters with checks, derived timelines, safe ElevenLabs narration, captions, and rendered-output verification.

Scoring and the golden-reference suite are deferred.

## Rhapsode, Parable, and Mimesis

| | Rhapsode | Parable | Mimesis |
|---|---|---|---|
| Job | Build one verified lesson | Critique and refine a lesson | Turn verified content into one lesson video |
| Run | One pass | Iterative loop | Six gated stages, content scope from Parable effort |
| Gate | Verification gates | Rubric gate | Plan, content, and rendered-output gates |
| Output | Lesson and checks | Versioned lesson and review log | Video, screenplay, scene plan, timeline, captions, and verification record |

## Install

```sh
./install.sh --with-dependencies
```

Mimesis also requires the Remotion skill:

```sh
npx skills add remotion-dev/skills --skill remotion-best-practices
```

[`rhapsode`](skills/rhapsode/SKILL.md) · [`parable`](skills/parable/SKILL.md) · [`mimesis`](skills/mimesis/SKILL.md)
