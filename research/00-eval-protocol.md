# Preregistered evaluation protocol

This file freezes the test suite, organic prompts, deterministic checks, subjective rubric, and promotion rules before running the baseline (Gen 0) or writing Skill v1. Candidates never see this file.

## 1. Variants and generations

- **Gen 0 (Control — `studio/cohort-alpha/`):** Gemini Helium (`Gemini Helium (Medium)`) running BEFORE `SKILL.md` exists in the workspace.
- **Gen 1 (`studio/cohort-beta/`):** Gemini Helium (`Gemini Helium (Medium)`) using `SKILL.md` v1.
- **Gen 2 (`studio/cohort-gamma/`):** Gemini Helium (`Gemini Helium (Medium)`) using `SKILL.md` v2 (post Gen 1 critique + research + action plan).
- **Gen 3 (`studio/cohort-delta/`):** Gemini Helium (`Gemini Helium (Medium)`) using `SKILL.md` v3 (post Gen 2 critique + research + action plan).
- **Gen 4 (`studio/cohort-epsilon/`):** Gemini Helium (`Gemini Helium (Medium)`) using `SKILL.md` v4 (post Gen 3 critique + research + action plan + ablation trim), evaluated on all 5 core topics PLUS 1 unseen holdout topic (`holdout-materials`).

## 2. Frozen organic user prompts (zero eval/meta language)

Each candidate receives only the natural user request below, its target output path, and (for Gen 1–4) the instruction to read and follow `/Users/silver/Documents/Repos/lesson-making-skill/SKILL.md`.

1. **electronics** (`buck-converter.html`):
   > Create a standalone interactive HTML lesson that teaches how a buck converter steps down DC voltage from first principles, covering inductor energy storage, duty cycle math, flyback diode current recovery, and a fault-troubleshooting recovery procedure when output voltage sags or spikes.
2. **medicine** (`raas-blood-pressure.html`):
   > Create a standalone interactive HTML lesson that teaches how the renin-angiotensin-aldosterone system (RAAS) regulates arterial blood pressure from first principles, where ACE inhibitors interrupt that causal chain, and a clinical troubleshooting procedure for evaluating hypotension or hyperkalemia after starting an ACE inhibitor.
3. **psychology** (`signal-detection-theory.html`):
   > Create a standalone interactive HTML lesson that teaches Signal Detection Theory (separating perceptual sensitivity d-prime from decision criterion beta across hits, misses, false alarms, and correct rejections) from first principles, using a real diagnostic decision scenario and a procedure for recalibrating a decision threshold when error costs change.
4. **distributed-systems** (`raft-split-brain.html`):
   > Read `/Users/silver/Documents/Repos/lesson-making-skill/studio/sources/raft-lecture-raw.md` and turn it into a clean, self-contained standalone interactive HTML lesson teaching how Raft prevents split-brain writes using quorums, monotonic terms, and log matching, including the post-partition recovery procedure.
5. **finance** (`accrual-vs-cashflow.html`):
   > Read `/Users/silver/Documents/Repos/lesson-making-skill/studio/sources/cashflow-brief.md` and turn it into a standalone interactive HTML lesson for non-finance team leads explaining why a profitable company runs out of cash through accrual timing and the cash conversion cycle, including the cash-crunch recovery procedure.
6. **holdout-materials** *(Gen 4 unseen holdout only)* (`metal-fatigue.html`):
   > Create a standalone interactive HTML lesson that teaches metal fatigue and crack propagation under cyclic loads from first principles (stress concentration, crack initiation vs propagation, S-N curve and endurance limit), including an inspection and failure-prevention recovery procedure for cyclic-load brackets.

## 3. Deterministic checks (`scripts/validate_lesson.py`)

Every generated HTML file is scored automatically on 100 points across deterministic structural, visual, pedagogical, and dual-register rules, plus tag-independent metrics (AI slop count, external source leak count, SVG count, accessible SVG count, max paragraph words, STE sentence length compliance, distractor length balance, interactive feedback depth, external URL count, `:root` override count, font-size < 12px count).

## 4. Blinded subjective rubric (30 points total; 6 criteria x 0–5)

A blinded reviewer (`Gemini Carbon (High)` — distinct model family/tier from both the `Gemini Helium` author and `Gemini Neon` orchestrator) scores anonymized lesson pairs (swapping A/B order across two passes; order flips count as ties) on:

1. **First-Principles & Mechanism-First Clarity (0–5)**
2. **Information Sorting, Containment & Narrative Spine (0–5)**
3. **Detail Calibration & Worked Example Depth (0–5)**
4. **Dual-Register Language Discipline — ISO 24495-1 vs ASD-STE100 (0–5)**
5. **Visual & Interactive Craft (0–5)**
6. **Retention & Transfer Readiness (0–5)**

## 5. Promotion and stopping criteria

- Each generation must fix the top systemic failure modes found in the prior generation without regressing any existing passing dimension.
- Final skill (Gen 4) succeeds when:
  1. Mean deterministic score reaches >= 90/100 across all 5 core topics AND >= 88/100 on the unseen `holdout-materials` topic (with 0 critical failures: zero external URLs, zero `:root` overrides, zero source leaks, zero `< 12px` fonts).
  2. Blinded pairwise comparisons show Gen 4 winning over Gen 0 across 5/5 core topics and beating Gen 1 without verbosity inflation driving the win.
  3. Every Critique -> Critique-Resolution Research -> Action Plan cycle is documented with concrete evidence.
