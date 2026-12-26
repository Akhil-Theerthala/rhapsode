---
name: epos
description: >-
  Plan and produce a connected playlist of Mimesis lesson videos. Use for
  multi-episode courses, ordered video series, shared notation and narrator
  conventions, series manifests, and playlist delivery.
---

# Epos

Epos plans and produces a connected playlist of Mimesis lesson videos. Route playlist and multi-episode requests here. Keep single-video requests with `mimesis`.

Epos owns series scope, episode order, concept assignments, shared conventions, and the playlist index. **Episteme** owns the shared verified spine. **Mimesis** produces each episode. **Parable** reviews each episode and the complete series. In commands below, `<epos-dir>` is this skill's installed directory, for example `~/.agents/skills/epos`.

## Workspace layout

- `.lesson/<series-slug>/spine/` — shared verified spine built by Episteme (`spine.json`, `exports.json`, `model.*`, `review.json`).
- `.lesson/<series-slug>/series.json` — series manifest matching [series.example.json](assets/series.example.json).
- `.lesson/<episode-slug>/video/` — each episode's Mimesis working folder with `plan.json`, `script.md`, `record.md`, `timeline.json`, captions, and verification.
- `.lesson/<series-slug>/parable/series/` — Parable series review evidence.
- `playlists/<series-slug>.md` — ordered playlist index for delivery.
- `videos/<episode-slug>.mp4` and `videos/<episode-slug>.srt` — episode delivery paths from the project root.

Resolve manifest paths from the project root. In each episode plan, set `spinePath: "../../<series-slug>/spine/spine.json"` and `seriesPath: "../../<series-slug>/series.json"`. Set `meta.slug` to the episode's `lessonSlug`.

If Episteme, Mimesis, or Parable is missing, stop and ask the user to install it:

```sh
npx skills add Akhil-Theerthala/rhapsode --skill episteme
npx skills add Akhil-Theerthala/rhapsode --skill mimesis
npx skills add Akhil-Theerthala/rhapsode --skill parable
```

Do not replace the missing skill with a shortened pass.

## 1. Define the series goal and shared spine

Load `episteme`. State the final learning goal, `entry_profile`, `depth`, and `reviewEffort` separately. Review effort never changes the learner profile or target depth.

Have Episteme verify one shared spine for the whole series. The spine holds the full concept set, prerequisites, claims, model, and exports. Each episode later receives only its assigned slice and prerequisites.

Default to **three or four episodes** based on topic depth. Use fewer or more only when the topic clearly needs it, and record the reason in `episodeCountRationale`.

**Ready when:** Episteme validates the shared spine and the final learning goal is stated for the whole playlist.

## 2. Split the series into episodes

Use [Series design](references/series-design.md). For every episode, define:

- One central question.
- One distinct learning outcome.
- One worked example that carries the episode's main idea.
- `primaryConceptIds`: the spine concepts this episode teaches first.
- `prerequisiteEpisodeSlugs` and `recallConceptIds` for knowledge from earlier episodes.

Assign each core spine concept to **one primary teaching episode**. Later episodes use earlier knowledge through short recall prompts and fresh applications, never a full retelling.

Set shared series conventions in the manifest:

- Notation and symbol pronunciations.
- Recurring examples and visual metaphors.
- Visual conventions and palette roles.
- Pronunciation rules.
- Narrator preferences such as voice ID, voice name, and delivery notes.

Mark each decision as applying to the entire series with `sharedConventions.appliesTo: "series"`. Record episode-only departures in that episode's `record.md`.

**Ready when:** every core concept has one primary episode, episode order follows prerequisites, later episodes use earlier concepts only through recall or fresh application, and shared conventions are recorded.

## 3. Write the series manifest and prepare all episode plans

Write `.lesson/<series-slug>/series.json` matching [series.example.json](assets/series.example.json). It records episode order, unique lesson slugs, concept assignments, shared spine revision and hash, output paths, completion status, and review paths. Validate it:

```bash
python3 <epos-dir>/scripts/check_series.py .lesson/<series-slug>/series.json --spine .lesson/<series-slug>/spine/spine.json
```

Prepare **every episode plan before generating narration or rendering**. For each episode, load `mimesis` and run only Stages 1–3 with that episode's assigned scope, prerequisites, central question, learning outcome, worked example, and shared conventions. Do not generate narration or render until all plans exist and pass `check_plan.py --stage plan`.

From each episode's run folder, run `python3 <mimesis-dir>/scripts/check_plan.py plan.json --stage plan --sync-hashes`. A plan that references a different spine revision is stale.

Once every plan exists, run `python3 <epos-dir>/scripts/check_series.py .lesson/<series-slug>/series.json --workspace-root .` from the project root. Using `--spine` alone checks assignments before plans exist.

**Ready when:** all episode plans pass `check_plan.py --stage plan`, every plan pins the current shared spine revision, and `check_series.py` passes.

## 4. Run the series review

First run Mimesis Stage 3.5 with `parable` on each episode. Include the novice comprehension check when applicable. Record each passing plan as `plan-reviewed`.

Then invoke `parable` for a **series review** before narration or rendering. Give Parable the series manifest, shared spine, all episode plans, and the episode scope assignments. Parable's `references/series-review.md` checks missing prerequisites, repetition, difficulty jumps, unresolved promises, and the final learning goal.

Resolve every `HARD_FAULT` and `MUST_FIX` finding in the owning episode plan or series manifest. Re-run affected episode checks and the series check.

**Ready when:** Parable records zero open `HARD_FAULT` or `MUST_FIX` series findings and every episode plan still passes.

## 5. Produce episodes through Mimesis

For plan-only requests, record plan completion in Mimesis Stage 6 and stop. Otherwise produce each episode through Mimesis up to the requested level. Render final videos only on explicit request.

- Preserve completed episodes when resuming work.
- Revisit only episodes affected by a change. Use the shared spine revision, concept assignment, and source hashes to identify affected episodes.
- After a spine change, update the series hash and revision. Mark older episodes `status: "stale"` until reverified. Keep the original episode revision until then.
- Update each episode's `completion` (`plan`, `preview`, or `final`) and `status` in the series manifest only when that output exists.
- Record only video and caption paths that the episode actually delivered.

**Ready when:** each episode meets its own Mimesis criteria and the series manifest records its real completion status and current spine revision.

## 6. Deliver the playlist index

After final renders, write `playlists/<series-slug>.md` from [playlist-index.example.md](assets/playlist-index.example.md) with:

- Series title and final learning goal.
- Episodes in order with title, lesson slug, and central question.
- Delivered video and caption paths for each episode.
- Completion and verification status for each episode.
- Outstanding review items and any stale or provisional episodes.
- Link to the series review and shared spine revision.

Update `series.json` `playlistIndex` and episode paths. From the project root, verify the plans, spine pins, and delivered files:

```bash
python3 <epos-dir>/scripts/check_series.py .lesson/<series-slug>/series.json --workspace-root .
```

**Done when:** each episode passes its Mimesis criteria, Parable's series review closes with zero open blocking findings, the complete playlist covers the agreed scope in order, and the playlist index lists real outputs and outstanding items.
