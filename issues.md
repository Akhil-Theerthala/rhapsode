# Lesson skill audit for v0.3.2

> This historical audit links to the [v0.3.2 source](https://github.com/Akhil-Theerthala/rhapsode/tree/v0.3.2). See [next-steps.md](next-steps.md) and [CHANGELOG.md](CHANGELOG.md) for the v0.4.0 changes.

The highest risks are stale evidence, conflicting review decisions, and unclear completion criteria. The issue numbers match the audit of version 0.3.2.

## High priority

### 1. Skills cannot reliably share the learner profile

[Rhapsode](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/references/depth.md) and Parable use `practitioner`. [Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/SKILL.md#run-options) uses `course_baseline`. Both downstream skills expect to inherit `entry_profile`, but the [spine schema](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/scripts/validate_spine.py#L72-L76) rejects that field.

**Change:** Store `novice`, `practitioner`, or `advanced` in the spine. Accept `course_baseline` as an alias and give explicit user instructions priority.

### 2. Effort and depth can change the same decision

[Parable](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/effort.md) derives depth and review effort from one setting. [Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/references/script-and-story.md) also uses effort to set content depth. An agent can turn a request for stricter review into a harder lesson.

**Change:** Resolve learner background, target depth, and review effort separately. Apply defaults only when the user leaves a setting open.

### 3. Skills disagree about who can edit the spine

[Rhapsode](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/SKILL.md#workspace-layout) gives downstream skills read-only access. [Parable](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/SKILL.md#4-refine-with-regression-guard) instructs the author to edit the shared spine during refinement.

**Change:** Route factual and model changes through Rhapsode. Let Parable select the revision and request a rollback when necessary.

### 4. Hash synchronization can hide stale results

[Rhapsode's hash sync](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/scripts/validate_spine.py#L267-L292) can attach a changed model's digest to old results. [Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/scripts/check_plan.py#L1853-L1891) can accept exports that fail Rhapsode's counterexample check.

**Change:** Require the model to regenerate exports after a code change. Validate the spine and exports before Mimesis records their hashes.

### 5. A revision can leave another deliverable out of date

The [manifest](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/assets/manifest.example.json) records one shared spine hash. A [Parable rollback](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/protocol.md#L113-L117) can restore an older spine while the other deliverable still points to its latest version.

**Change:** Record the spine hash used for each deliverable. After an edit or rollback, flag mismatches and repeat the affected checks.

### 6. Parable can accept and reject the same scores

At medium effort, the [pass table](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/effort.md#L18-L20) permits `C3 = 3` if all other scores are 5. The [rubric](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/rubric.md#L19) requires revision whenever any score is 3.

**Change:** Define the final verdict in one place. State whether an open `MUST_FIX` always blocks acceptance, including at low and medium effort.

### 7. A preview has no valid completion state

[Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/SKILL.md#run-options) requires explicit permission to render. Its [delivery criteria](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/SKILL.md#6-verify-and-deliver) require an encoded MP4 even when the user requested only a preview.

**Change:** Define separate completion criteria for a plan, a Studio preview, and a rendered video. Record only the outputs that exist.

### 8. Video coverage can omit a core concept

The [coverage record](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/assets/narrative-record.md#L30-L36) asks agents to mirror spine concepts. The [plan checker](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/scripts/check_plan.py#L1937-L1966) checks the insights an agent lists. An omitted concept can escape both the chapter map and automated checks.

**Change:** Link each video insight to spine concept IDs. Require coverage or an authorized deferral for every core concept.

## Workflow and review issues

### 9. Rhapsode and Parable expect different HTML files

[Rhapsode](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/SKILL.md#workspace-layout) writes `html/v<N>/draft.html`. [Parable](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/protocol.md#L37-L40) and the manifest expect `html/lesson.html`. A reviewer can open an older copy or find no file.

**Change:** Choose one live HTML path. Specify when the author promotes a draft and where Parable stores immutable copies.

### 10. Two review protocols control the same video stage

[Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/references/critique-and-verification.md#L27-L34) stops after two review rounds. [Parable](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/effort.md#L15-L21) allows longer refinement runs. Agents can stop early or repeat reviews.

**Change:** Use the Mimesis limit for standalone reviews. When Parable runs the review, apply its budget and retain Mimesis's checks before narration.

### 11. Blind reviewers can see the author's reasoning

[Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/references/critique-and-verification.md#L11-L16) sends reviewers the full [narrative record](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/assets/narrative-record.md). That file includes rejected alternatives, creative reasoning, and earlier critique resolutions.

**Change:** Send reviewers the sources, agreed scope, learner profile, current candidate, and relevant verification evidence. Exclude prior judgments and author rationale.

### 12. Novice review depends on which skill runs it

[Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/references/critique-and-verification.md#L14) requires a novice check at every effort level for novice viewers. [Parable](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/reviewer-brief.md#L54-L59) activates its novice reviewer only at high and ultra effort.

**Change:** Require one comprehension check for every novice video. Specify when Parable's novice review satisfies that requirement.

### 13. The reviewer assignment rules can be impossible to follow

With three available models, [Parable's ultra rules](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/protocol.md#L43-L54) call for three distinct reviewers and a separate model held out for confirmation. The fallback table covers only one or two models.

**Change:** Count eligible models after reserving the author and confirmer. Specify the fallback when independent reviewers or fresh contexts are unavailable.

### 14. Silent videos encounter a credential requirement

[Stage 6](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/SKILL.md#6-verify-and-deliver) includes a provider key scan for every run. [The scan](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/scripts/narrate.py#L2944-L2959) requires an environment file even when the video used no provider.

**Change:** Run provider-specific checks only when the project used that provider. Mark inapplicable checks explicitly.

### 15. Remotion can render outdated timing and captions

The [starter](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/assets/remotion-starter/Root.tsx#L3-L4) imports copies of `timeline.json` and `captions.json`. [Asset sync](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/scripts/qa_video.py#L286-L301) refreshes audio and the delivered SRT but leaves both JSON copies unchanged.

**Change:** Refresh both JSON files during asset sync. Check that Remotion reads the current files before preview and render.

### 16. Audio checks can pass outside the documented limits

[Mimesis](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/references/critique-and-verification.md#L48-L65) requires −16 to −14 LUFS and a loudness range of at most 10 LU. [The checker](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/scripts/qa_video.py#L998-L1030) accepts −18 LUFS and ignores the range. The standard verification command also omits the isolated dialogue track, so background sound can mask missing speech.

**Change:** Align the limits in Mimesis, Parable, and the checker. Require an isolated dialogue track when background audio could mask missing lines.

### 17. Render, verification, and caption paths disagree

The [starter render command](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/assets/remotion-starter/README.md#L33-L38) writes under `.lesson/videos/`. [Stage 6](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/SKILL.md#6-verify-and-deliver) looks under the video workspace. [Caption sync](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/scripts/qa_video.py#L216-L224) writes to the project root's `videos/` directory.

**Change:** Resolve all delivery paths from the project root. Use the same destination for rendering, verification, and manifest updates.

### 18. Some skill loaders can reject Clear Guide Writing

The [skill description](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/clear-guide-writing/SKILL.md#L3) contains an unquoted colon followed by a space. Standard YAML parsers can reject it even though the repository's frontmatter check accepts it.

**Change:** Use the same folded YAML description format as the other skills.

## Additional findings from the audit

### 19. The binary search example confuses halvings with comparisons

The [spine](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/rhapsode/assets/spine.example.json#L183-L191) counts four halvings to leave one candidate among sixteen cards. The [screenplay](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/mimesis/assets/script.example.md#L19) calls that four flips. With a lower midpoint, finding the last card can require comparing positions 8, 12, 14, 15, and 16.

**Change:** Distinguish narrowing the search to one candidate from checking that candidate. Update the example plan, screenplay, and [HTML fixture](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/scripts/check_suite.py#L719-L721) together.

### 20. Reviewers can mistake creative defaults for mandatory rules

The [video rubric](https://github.com/Akhil-Theerthala/rhapsode/blob/v0.3.2/skills/parable/references/rubric.md#L77-L83) treats timing and composition targets as pass criteria. A reviewer could reject a deliberate pause that gives viewers time to inspect a derivation.

**Change:** Distinguish mandatory accuracy and accessibility checks from creative defaults. Ask reviewers to explain how a departure affects learning.
