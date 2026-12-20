# Lesson Making Skill (`lesson-making`)

A standalone AI agent skill that guides models—including smaller, faster models such as `Gemini Helium (Medium)`—to design, generate, audit, and edit high-retention, low-cognitive-load interactive HTML lessons from first principles for complex technical, mathematical, research-paper, and software-design topics.

## Core Design Principles

1. **Problem Demystification & Design Rationale First:** Explain *what the actual problem is* and *why the naive solution fails* before showing formal notation. For every major equation term, architectural module, or algorithm step, state *"What breaks if you remove this piece?"*
2. **Three Explicit Depth Levels with Bounded Source-Centered Gap-Bridging:** Keep the user's source (paper, slides, transcript, brief) as the central narrative spine, using external research strictly to fill missing upstream prerequisites up to the requested depth (`low`, `medium`, or `high`) under a hard forward-unlock stop rule (`data-bridge-unlocks="..."`).
3. **Standalone Distill-Style Navigable HTML:** Generates a self-contained, scrollable interactive HTML lesson (zero external dependencies) with a sticky plain-word `<nav>` Table of Contents, wired scroll-spy + progress bar, WCAG-verified light and dark domain palettes (`>= 4.5:1`, scoped on `body` only), 5-layer static-first `<svg>` diagrams, dynamic Y-axis auto-scaling, and depth-calibrated micro-explorables booting at Step 1.
4. **Dual Language Registers:**
   - **ISO 24495-1:2023 (Plain language)** (`data-register="plain"`): problem frames, motivations, prerequisite intuitions, and causal narratives.
   - **ASD-STE100 (Simplified Technical English)** (`data-register="ste"`): atomic finite-verb operational/verification procedures (`<= 20` words/sentence, 1 action per `<li>`), pre-procedure hazards/cautions (`<= 20` words/sentence), complete finite-verb formal definitions (`<= 25` words/sentence), and checkpoint feedback.
5. **Retention & Executable Verification:** Unspoiled adjacent Predict-Observe-Explain (POE) prompts echoed verbatim, Haladyna-balanced 4-option transfer multiple-choice checks, backward-only overt `<textarea>` recall checks, Python-verified worked traces and boundary inputs, and deterministic validation via `scripts/validate_lesson.py`.

## Three-Depth Architecture

| Depth | Target Reader | Prerequisite Gap-Bridging Budget | Math, Labs & Scope |
|---|---|---|---|
| **`low`** | Weak math or background; wants core intuition and "why" to follow research discussions. | **0–1 hop (inline intuition only).** No separate prerequisite ramp. | Toy-number / visual intuition, zero derivations, 1 high-impact interactive widget, `>= 2` SVGs, `1,100–2,000` words (hard ceiling `2,600`). |
| **`medium`** *(default)* | Technical reader wanting a working mental model to hand-trace examples and debug/apply the system. | **1–2 hops (2–3 targeted `prereq-bridge` cards).** | Concrete worked trace -> general formulas + scope guards, 2 widgets (or 1 dual-view workbench), STE operational checklist, `1,800–3,200` words. |
| **`high`** | Wants deep first-principles mastery despite missing upstream foundations. | **2–3 hops (explicit Bounded Prerequisite Ramp).** | Subgoal-labeled derivations, concrete + symbolic traces, 2–3 micro-labs with ablation toggles, failure-boundary table, rigorous STE verifier checklist, `2,600–4,600` words. |

## Repository Structure

- [SKILL.md](SKILL.md) — Production Skill v7 workflow (109 lines, domain-general).
- [references/pedagogy-and-triage.md](references/pedagogy-and-triage.md) — Three-depth gap-bridging, subgoal labeling, constructive alignment, Haladyna checks, and executable SME parity audit.
- [references/language-registers.md](references/language-registers.md) — ISO 24495-1:2023 and ASD-STE100 rules, finite-verb definitions, Degani-Wiener state transitions, and BAD vs. GOOD rewrites.
- [references/visual-and-html.md](references/visual-and-html.md) — Distill-style navigable layout, companion skill routing (`frontend-design`, `diagram-design`, `anatomy`, `canvas-design`, `generative_ui`), 6-Domain WCAG Palette Matrix, micro-explorables, dynamic plot scaling, and 5-layer SVG painter's order.
- [references/checklists-and-examples.md](references/checklists-and-examples.md) — Anti-anchoring standalone HTML v7 skeleton and Stage 7 audit checklist.
- [scripts/validate_lesson.py](scripts/validate_lesson.py) — Deterministic Python validator (v7, standard library only) checking HTML/WCAG contrast, depth compliance, 5-layer SVG geometry, pre-seeded paths, acronym expansion order, Haladyna MC balance, overt recall, ISO plain language, and ASD-STE100 compliance.
- [reports/evolution-report.md](reports/evolution-report.md) — Full empirical record from v1 through v7 across Phase 1 (5 broad topics + holdout) and Phase 2 (5 hard multi-concept topics + H0 edit trials + unseen `zk-SNARKs` holdout + same-source `low` vs. `high` depth contrast).
- [skill-history/](skill-history/) — Archived snapshots `v1/` through `v7/`.
- [research/](research/) — Foundational research (`01`) and pre-action critique-resolution research logs (`02`–`07`).
- [decisions.tsv](decisions.tsv) — Append-only decision and evidence ledger across all iterations.

## Quick Start

### Use the Skill in an Agent Session
Point your agent to `SKILL.md` and specify the topic, any local source files (papers, slides, transcripts, notes), and the desired depth (`low`, `medium`, or `high`):

```text
Read SKILL.md and its references/*.md files, then create a standalone interactive HTML lesson at medium depth teaching <topic> from <optional source path>.
```

### Validate Any Generated or Edited Lesson
Run the deterministic validator (including its built-in regression test suite):

```bash
# Run validator self-test (positive + 15 regression checks)
python3 scripts/validate_lesson.py --self-test

# Validate a lesson at a specific depth (add --json for machine-readable output)
python3 scripts/validate_lesson.py --depth low path/to/lesson.html
python3 scripts/validate_lesson.py --depth medium path/to/lesson.html
python3 scripts/validate_lesson.py --depth high --json path/to/lesson.html
```

A passing lesson scores `>= 95.0/100` with `0` critical failures and clean inline JavaScript (`node --check`).
