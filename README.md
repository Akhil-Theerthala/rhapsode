# Rhapsode

Rhapsode creates rigorous interactive lessons from papers, notes, transcripts, and partial source material. It plans each lesson around a verified concept model, then routes presentation work to installed design skills.

Parable adds an iterative review loop. It generates a Rhapsode lesson, gets an independent critique against the lesson rubric, and sends accepted findings back for refinement until the lesson passes the quality gate or reaches the round limit.

**Rhapsode 0.1. Parable 0.1.**

## Why it is needed

Most lesson generation starts before the material is understood. Source notes assume missing background, vary in depth, and may not cover the requested subject. Generated explanations can also state conclusions that the underlying calculation or source does not support.

Rhapsode separates lesson truth from presentation. It audits source coverage, defines the concepts and their boundaries, produces executable examples and claims, and verifies the lesson before publication. Only then does it hand the plan to presentation skills.

A single draft can still miss a real defect. Parable adds scored critique and controlled revision. It preserves a version history, rejects false findings with evidence, and reports any threshold it did not meet.

## What it does

**Rhapsode** runs one complete pass:

- Audits supplied material for what it teaches, assumes, omits, or contradicts.
- Builds a concept and symbol ledger with worked cases and boundaries.
- Creates an executable reference model for values, scenarios, and claims.
- Plans explanations, predictions, and practice around the concept map.
- Routes page design, diagrams, writing rules, and output formats to installed skills.
- Verifies math, claim coverage, rendered state, accessibility, and offline use.

**Parable** runs the iterative pass:

- Generates one Rhapsode lesson, then critiques it against ten dimensions.
- Supports three review modes: self-critique, one advisor model, or a council of models.
- Refines the lesson for up to three rounds by default, stopping early when it passes.
- Passes a lesson when no hard fault remains, every dimension scores at least 3, and the mean is at least 4.0 out of 5.
- Keeps every version, reviewer report, and change decision in an iteration log.

Both skills are designed for computer science, machine learning, statistics, systems, and adjacent technical fields.

## Install

```sh
./install.sh
```

This installs both skills to `~/.agents/skills/rhapsode` and `~/.agents/skills/parable`. To choose another parent folder:

```sh
./install.sh /path/to/skills
```

You can also use the skills CLI:

```sh
npx skills add Akhil-Theerthala/rhapsode
```

To install one skill, add `--skill rhapsode` or `--skill parable`.

The installed skills contain each `SKILL.md`, its references, and its templates. The development record stays out of the installed copies.

## Use

Give the agent a topic, learner background, and source material.

For a single Rhapsode pass:

> Turn these lecture notes into an interactive lesson on this concept. I know basic probability, but I am not sure what background the notes assume or how deep the topic should go.

For the iterative review loop, name Parable and any reviewer models:

> Use Parable to turn these notes into an interactive lesson. Use `<advisor-model>` as the advisor and allow up to three refinement rounds.

> Use Parable with a council of `<model-a>` and `<model-b>`. Keep iterating until the lesson passes the rubric gate.

If you name no model, Parable uses self-critique. Name one model for advisor mode, or two or more models for council mode.

## Workspace layout

Both skills keep working files out of visible folders. Rhapsode stores plans, models, exports, drafts, and verification files in `.rhapsode/<slug>/`. Parable stores versions, reviews, and the iteration log in `.parable/<slug>/`. The only visible output folder is `lessons/`, which holds final lessons unless the user names another path.

## Repository

The production skills live in [`skills/rhapsode/`](skills/rhapsode/SKILL.md) and [`skills/parable/`](skills/parable/SKILL.md). The development record is in [`development/`](development/README.md).
