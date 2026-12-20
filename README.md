# Rhapsode

**Skill version 0.1**

A concept-first lesson planning skill for computer science, machine learning, statistics, systems, and adjacent technical fields. It turns supplied notes, papers, slides, or transcripts into a reviewed lesson plan and directs installed design skills to build the final artifact.

The skill owns source analysis, the concept and symbol ledger, reference models, explanation design, practice, and verification. It routes page design, diagrams, writing rules, and other output formats to the installed skills listed in [references/design-routing.md](references/design-routing.md).

## Install

From the repository root:

```sh
./install.sh
```

This copies the skill files to `~/.config/opencode/skills/rhapsode`. Pass another directory to install elsewhere:

```sh
./install.sh /path/to/skills/rhapsode
```

The installed skill contains only:

- `SKILL.md`
- `references/`
- `assets/lesson-plan.md`

## Repository layout

```text
.
├── SKILL.md
├── assets/
│   └── lesson-plan.md
├── references/
│   ├── assessment.md
│   ├── depth.md
│   ├── design-routing.md
│   ├── pedagogy.md
│   └── verification.md
├── install.sh
└── development/
    ├── evals/
    ├── reports/
    ├── research/
    ├── scripts/
    ├── skill-history/
    ├── studio/
    └── decisions.tsv
```

The root files are the production skill. Everything under `development/` records how the skill was developed, including working snapshots, research, evaluations, generated lessons, and reports. Those snapshots are development history, not separate releases. The current release is version 0.1.

See [development/README.md](development/README.md) for the record of the development process.
