# Rhapsode

Rhapsode is a skill for creating rigorous interactive lessons from papers, notes, transcripts, and partial source material. It plans the lesson around a verified concept model, then directs installed design skills to build the final presentation.

**Version 0.1**

## Why it is needed

Most lesson generation starts before the material is understood. Source notes assume missing background, vary in depth, and may not cover the requested subject. Generated explanations can also state conclusions that the underlying calculation or source does not support.

Rhapsode separates lesson truth from presentation. It audits source coverage, defines the concepts and their boundaries, produces executable examples and claims, and verifies the lesson before publication. Only then does it hand the plan to presentation skills.

## What it does

- Audits supplied material for what it teaches, assumes, omits, or contradicts.
- Builds a concept and symbol ledger with worked cases and boundaries.
- Creates an executable reference model for values, scenarios, and claims.
- Plans explanations, predictions, and practice around the concept map.
- Routes page design, diagrams, writing rules, and output formats to installed skills.
- Verifies math, claim coverage, rendered state, accessibility, and offline use.

It is designed for computer science, machine learning, statistics, systems, and adjacent technical fields.

## Install

```sh
./install.sh
```

This installs Rhapsode to `~/.agents/skills/rhapsode`. To choose another location:

```sh
./install.sh /path/to/skills/rhapsode
```

The installed skill contains `SKILL.md`, its references, and the lesson-plan template.

## Use

Install through the skills CLI with `npx skills add Akhil-Theerthala/rhapsode`, or point an agent at [`skills/rhapsode/SKILL.md`](skills/rhapsode/SKILL.md). Give it the topic, learner background, and any source material.

> Turn these lecture notes into an interactive lesson on this concept. I know basic probability, but I am not sure what background the notes assume or how deep the topic should go.

## Repository

The production skill lives in [`skills/rhapsode/`](skills/rhapsode/SKILL.md). Its development record — research, evaluation results, working snapshots, generated lessons, and historical tools — is in [`development/`](development/README.md).
