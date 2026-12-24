# Rhapsode

Rhapsode creates rigorous interactive lessons from papers, notes, transcripts, and partial source material. It plans each lesson around a verified concept model, then routes presentation work to installed design skills.

Parable adds an iterative review loop. It generates a Rhapsode lesson, gets an independent critique against the lesson rubric, and sends accepted findings back for refinement until the lesson passes the quality gate or reaches the round limit.

**Rhapsode 0.1.3. Parable 0.1.3.**

## Why it is needed

Most lesson generation starts before the material is understood. Source notes assume missing background, vary in depth, and may not cover the requested subject. Generated explanations can also state conclusions that the underlying calculation or source does not support.

Rhapsode separates lesson truth from presentation. It audits source coverage, defines the concepts and their boundaries, produces executable examples and claims, and verifies the lesson before publication. Only then does it hand the plan to presentation skills.

A single draft can still miss a real defect. Parable adds scored critique and controlled revision. It preserves a version history, rejects false findings with evidence, and reports any threshold it did not meet.

## What it does

**Rhapsode** runs one complete pass:

- Audits supplied material for what it teaches, assumes, omits, or contradicts.
- Builds a concept and symbol ledger with worked cases and boundaries.
- Creates an executable reference model for values, scenarios, and claims.
- Plans explanations, predictions, and practice around the concept map, with one teaching home per point and the overall frame before any case study.
- Minimises reader load at every depth: restatement and filler recaps are removed, and deeper lessons add new explanatory work.
- Routes page design, diagrams, writing rules, and output formats to installed skills.
- Verifies math, claim coverage, rendered state, accessibility, and offline use.

**Parable** runs the iterative pass:

- Generates one Rhapsode lesson at `low`, `medium`, `high`, or `ultra` effort, then critiques it against ten dimensions.
- `low` builds an exam checkpoint from assessed essentials. `medium` is the default understanding pass. `high` builds a mastery pass in 5 to 10 iterations. `ultra` builds from zero background to expert with a 48 out of 50 confirmation gate.
- Supports three review strategies: self-critique, one advisor model, or a council of models.
- Refines the lesson within the effort's budget and pass gate, stopping early when it passes.
- Writes a checkpoint so the learner can continue later at higher effort or depth.
- Keeps every version, reviewer report, and change decision in an iteration log.

Full effort definitions are in [`skills/parable/references/effort.md`](skills/parable/references/effort.md).

Both skills are designed for computer science, machine learning, statistics, systems, and adjacent technical fields.

## Dependencies

Rhapsode routes writing and presentation work to installed skills. The default HTML lesson path needs `clear-guide-writing`, `frontend-design`, `diagram-design`, and `anatomy`.

| Skill | Used for | Source |
|---|---|---|
| `clear-guide-writing` | Writing rules, strict blocks, and prose linter for every lesson | Bundled in `skills/clear-guide-writing/` |
| `frontend-design` | HTML layout, typography, interaction states, and visual identity | [`anthropics/skills`](https://github.com/anthropics/skills) |
| `diagram-design` | Explanatory diagrams, charts, state machines, and concept maps | [`cathrynlavery/diagram-design`](https://github.com/cathrynlavery/diagram-design) |
| `anatomy` | Physical or mechanical interactive models | [`wheresryan22/anatomy`](https://github.com/wheresryan22/anatomy) |
| `canvas-design` | Posters, static art, and printable handouts | [`anthropics/skills`](https://github.com/anthropics/skills) |
| `pdf` | PDF output and manipulation | [`anthropics/skills`](https://github.com/anthropics/skills) |
| `docx` | Word document output | [`anthropics/skills`](https://github.com/anthropics/skills) |
| `pptx` | Slide-deck output | [`anthropics/skills`](https://github.com/anthropics/skills) |
| `xlsx` | Spreadsheet output | [`anthropics/skills`](https://github.com/anthropics/skills) |
| `web-artifacts-builder` | Complex React or Tailwind HTML lessons | [`anthropics/skills`](https://github.com/anthropics/skills) |

## Install

```sh
./install.sh
```

This installs both skills to `~/.agents/skills/rhapsode` and `~/.agents/skills/parable`. To choose another parent folder:

```sh
./install.sh /path/to/skills
```

To install both skills and every dependency skill in the table:

```sh
./install.sh --with-dependencies
```

To install only the dependency skills:

```sh
./install.sh --dependencies-only
```

Dependency installation copies missing skills into the same skills directory and skips skills already present in common agent skill folders. The installer uses `git` to fetch public dependencies.

You can also use the skills CLI:

```sh
npx skills add Akhil-Theerthala/rhapsode
```

To install one skill, add `--skill rhapsode`, `--skill parable`, or `--skill clear-guide-writing`. The repository bundles `clear-guide-writing` as a dependency.

To install the public dependency skills manually with the skills CLI:

```sh
npx skills add anthropics/skills --skill frontend-design --skill canvas-design --skill pdf --skill docx --skill pptx --skill xlsx --skill web-artifacts-builder
npx skills add cathrynlavery/diagram-design --skill diagram-design
npx skills add wheresryan22/anatomy --skill anatomy
```

The installed skills contain each `SKILL.md`, its references, and its templates. The development record stays out of the installed copies.

## Use

Give the agent a topic, learner background, and source material.

For a single Rhapsode pass:

> Turn these lecture notes into an interactive lesson on this concept. I know basic probability, but I am not sure what background the notes assume or how deep the topic should go.

For the iterative review loop, name Parable and any reviewer models:

> Use Parable to turn these notes into an interactive lesson. Use `<advisor-model>` as the advisor and allow up to three refinement rounds.

> Use Parable with a council of `<model-a>` and `<model-b>`. Keep iterating until the lesson passes the rubric gate.

Name an effort to override the default `medium`:

> Use Parable at low effort to turn these notes into an exam checkpoint for next week.

> Use Parable at ultra effort to teach this topic from zero background.

If you name no model, Parable asks for reviewer models and waits. Every advisor, council, and confirmation reviewer model must come from you. If you name a model without a reasoning effort, Parable uses `medium` when the host supports reasoning-effort variants. Parable states the effort, reviewer models, and reasoning effort when it starts. If the host cannot provide the effort's council, Parable discloses the limit and asks before using a weaker setup.

To continue a finished lesson later:

> Continue this lesson at medium effort.

## Workspace layout

Both skills keep working files out of visible folders. Rhapsode stores plans, models, exports, drafts, and verification files in `.rhapsode/<slug>/`. Parable stores versions, reviews, and the iteration log in `.parable/<slug>/`. The only visible output folder is `lessons/`, which holds final lessons unless the user names another path.

## Repository

The production skills live in [`skills/rhapsode/`](skills/rhapsode/SKILL.md) and [`skills/parable/`](skills/parable/SKILL.md). The bundled writing dependency lives in [`skills/clear-guide-writing/`](skills/clear-guide-writing/SKILL.md). The development record is in [`development/`](development/README.md).
