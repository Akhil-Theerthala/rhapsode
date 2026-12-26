# Paideia v0.4.0 implementation checklist

Issue numbers refer to [the v0.3.2 audit](issues.md). Each phase lists its acceptance criteria.

## Names and responsibilities

| Name | Action | Responsibility |
|---|---|---|
| **Paideia** | Adopt as the collection name | Group the educational skills under one project identity. |
| **Episteme** | Create `episteme` | Verify sources, concepts, prerequisites, claims, models, and exported results. |
| **Rhapsode** | Keep `rhapsode` | Create one interactive lesson from verified material. |
| **Mimesis** | Keep `mimesis` | Create one lesson video, either standalone or as an episode. |
| **Epos** | Create `epos` | Plan and produce a connected playlist of Mimesis videos. |
| **Parable** | Extend `parable` | Review individual lessons, video plans, and complete series. |
| **Lexis** | Rename `clear-guide-writing` to `lexis` | Guide and lint technical prose, instructions, and spoken scripts. |

**Lexis** means diction or choice of words and fits all three writing registers.

## 1. Fix the highest-risk issues

- [x] **Evidence freshness (#4, #5).** Regenerate exports after model changes. Reject stale results before updating hashes. Record the spine revision behind each deliverable and flag affected outputs after edits or rollbacks.
- [x] **Spine ownership (#3).** Give Rhapsode sole responsibility for factual changes until Episteme takes over. Route Parable corrections and rollbacks through the current owner.
- [x] **Learner settings (#1, #2).** Store `entry_profile` in the spine. Standardize on `novice`, `practitioner`, and `advanced`. Accept `course_baseline` as a legacy alias. Resolve target depth and review effort independently.
- [x] **Review decisions (#6).** Give Parable one acceptance rule. Resolve how a score of 3 affects each effort level. Block promotion while any confirmed `HARD_FAULT` or `MUST_FIX` remains open.
- [x] **Concept coverage (#8).** Link video insights to spine concept IDs. Account for each core concept through explicit coverage or a user-approved deferral.
- [x] **Video completion (#7, #14).** Define separate completion criteria for plans, previews, and final renders. Skip provider-specific checks when the project used no provider.
- [x] **Worked example (#19).** Correct the binary search example across the screenplay, plan, and HTML fixture. Distinguish four halvings from the possible fifth comparison.

**Done when:** Agents can identify the current evidence, intended learner, required coverage, and exact conditions for accepting each output.

## 2. Make handoffs predictable

- [x] **Files and paths (#9, #15, #17).** Choose one live HTML path and one project root for delivery. Synchronize the timeline, captions, and audio before each preview or render.
- [x] **Review responsibilities (#10, #12, #13).** Let Parable control review rounds when invoked. Require one comprehension check for every novice video. Define fallbacks for limited models and unavailable independent reviewers.
- [x] **Blind review (#11).** Exclude author reasoning, rejected alternatives, previous scores, and critique history from reviewer materials.
- [x] **Audio quality (#16).** Align loudness and range limits across Mimesis, Parable, and `qa_video.py`. Require isolated dialogue when background sound could conceal missing speech.
- [x] **Skill discovery (#18).** Fix the writing skill's YAML description before renaming it.
- [x] **Creative judgment (#20).** Separate mandatory accuracy and accessibility checks from pacing and composition defaults. Ask reviewers to explain how deviations affect learning.

**Done when:** Two agents following the same brief can locate the same files, apply the same review rules, and report the same delivery status.

## 3. Adopt Paideia and migrate the writing skill

- [x] Use **Paideia** in the README, project description, and release notes. Keep **Rhapsode** as the single-lesson skill.
- [x] Decide separately whether to rename the remote repository. Keep current installation URLs until the new location exists.
- [x] Rename the writing skill directory and frontmatter identifier to `lexis` together. Keep `scripts/lint_style.py` and its command options stable.
- [x] Update skill references, trusted linter discovery, installation messages, `install.sh`, `scripts/package_skill.py`, and `scripts/check_suite.py`.
- [x] During migration, look for `lexis` first and fall back to `clear-guide-writing` in trusted locations. Document the change for existing users.

**Done when:** New installations use the chosen names. Existing installations can still find the writing linter during migration.

## 4. Extract Episteme

- [x] Move [Rhapsode stages 1–3](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/SKILL.md#1-audit-material-depth-and-entry-profile) into Episteme. Include source review, prerequisite ordering, the reference model, exports, and spine validation.
- [x] Preserve `.lesson/<slug>/spine/`, existing concept IDs, and valid workspaces. Document how older spines acquire missing learner settings.
- [x] Update Rhapsode and Mimesis to request or reuse a verified spine. Let Parable request corrections through Episteme.
- [x] Define when source, scope, or learner changes require a new review. Record which checks passed and which remain open.
- [x] Register Episteme in the installer, package builder, and suite checks. Document what happens when a required skill is unavailable.

**Done when:** A user can prepare verified material once and use it for an interactive lesson or a video without building the other format.

## 5. Build Epos and extend Parable

- [x] Route playlist and multi-episode requests to **Epos**. Keep single-video requests with **Mimesis**.
- [x] Use Episteme to define the final learning goal and order the prerequisites. Default to three or four episodes based on topic depth.
- [x] Give each episode one central question, a distinct learning outcome, and a worked example. Explain any departure from the default episode count.
- [x] Create a series manifest with episode order, unique lesson slugs, concept assignments, shared spine revision, output paths, and completion status.
- [x] Assign each core concept one primary teaching episode. Let later episodes use earlier knowledge through short recall prompts and fresh applications.
- [x] Set shared notation, examples, visual conventions, pronunciation, and narrator preferences. Record which decisions apply to the entire series.
- [x] Prepare all episode plans before generating narration or rendering. Give Mimesis and Parable each episode's assigned scope and prerequisites.
- [x] Add a Parable series review for missing prerequisites, repetition, difficulty jumps, unresolved promises, and the final learning goal.
- [x] Produce each episode through Mimesis. Preserve completed episodes when resuming work. Revisit only episodes affected by a change.
- [x] Deliver an ordered playlist index with episode titles, video and caption paths, and outstanding review items.

**Done when:** Each episode meets its own Mimesis criteria, and the complete playlist covers the agreed scope in a coherent order.
