# Lesson making v8.0 comparison

Version 8.0 reduces the main instructions from 1,920 words to 706. The comparison includes the HTML starter because v7 embedded its starter in a Markdown reference.

| Material | v7 words | v8.0 words | v7 tokens | v8.0 tokens |
|---|---:|---:|---:|---:|
| Main skill, including the description | 1,920 | 706 | 3,413 | 962 |
| Main skill, references, and starter | 7,240 | 3,609 | 14,785 | 6,240 |

The counts use whitespace for words and `tiktoken` with `o200k_base` for tokens. Each file counts once. The totals exclude the unchanged Python validator. Actual usage depends on the references an agent reads and the work each lesson requires.

## Comparison method

Each version received the same three [prompts](../evals/) in separate sessions. Each session produced one HTML file. The [v7 snapshot](../skill-history/v7/SKILL.md) matched the production files before the revision.

| Prompt | Depth | Independent check |
|---|---|---|
| [Wheel motion](../evals/wheel-motion/prompt.md) | Low | Three quarters of a turn clockwise lands at the same position as one quarter counterclockwise. |
| [Burst limit](../evals/burst-limit/prompt.md) | Default | The second burst starts with 2.5 tokens and leaves 0.5 after two admissions and one rejection. |
| [Prefix sums](../evals/prefix-sums/prompt.md) | High | The prefix sum increases from 25 to 28. The query visits 7, 6, 4. The update visits 5, 6, 8. |

The comparison uses the same [v7 validator](../scripts/validate_lesson.py) for both versions. Each prompt also has four checks in its `graders` folder, including validation at the expected depth. The working files and generated review page are in `../lesson-making-workspace/iteration-1/`.

## Package and starter

The extracted package passed the skill metadata check. All local links resolved. The validator passed its self-test and scored all seven existing v7 lessons at 100. The v8.0 validator remains byte-identical to v7.

Chromium opened the starter offline in a 375-pixel light viewport and a 1,280-pixel dark viewport. Navigation, progress, prediction echo, all four answer buttons, and the recall toggle worked in both. Neither viewport showed horizontal page overflow.

## Trial results

Each completed lesson scored **100 out of 100** on the shared validator, declared the requested depth, and met all four checks for its prompt. Results include files written before an authoring session ended with a provider usage error.

| Prompt | v7 validator | v8.0 validator | v7 HTML tokens | v8.0 HTML tokens | v8.0 browser checks |
|---|---:|---:|---:|---:|---|
| Wheel motion | 100 | 100 | 10,582 | 9,366 | Five presets; quiz and echo controls |
| Burst limit | 100 | 100 | 14,008 | 12,862 | 401 wait values; 153 fault and delay combinations |
| Prefix sums | Not run | 100 | Not run | 18,336 | 8 bit values; 8 read endpoints; 1,008 edit combinations; Python program |

HTML token counts use `o200k_base` and include markup, styles, and scripts. Token counts measure output length, not generation cost.

All five available files opened offline at 390-pixel dark and 1,280-pixel light viewports. Each viewport had no page errors or horizontal overflow, and every navigation target resolved. Prediction text was echoed as literal text. Every multiple-choice button produced its own feedback. Every recall control revealed its answer.

The independent browser checks exercised these specific model behaviors:

- **Wheel motion:** Presets showed stationary, backward, ambiguous, and forward motion. All eight answer buttons on each version provided feedback.
- **Burst limit:** The v8.0 bucket model matched the expected balance and caption for every hundredth-second setting. Its replay matched the service and two fault rules for every delay. The v7 wait model matched all 81 slider positions.
- **Prefix sums:** Every read step matched the corresponding block sum. Every update matched a separate list model, including zero starts and mismatches. The included Python program printed 25 then 28 and passed its assertions.

## Limits of this comparison

Five lesson files were available instead of six. The v7 Fenwick session and both independent review sessions hit provider usage limits. The two interrupted v8.0 sessions produced complete files, which I checked after the interruption. I did not treat missing sessions as failures.

There are only two complete pairs. Both versions pass the available tests, so this experiment does not establish better lesson quality or lower generation cost. The results confirm that v8.0 can produce the requested lessons with much less instruction material. Run the missing baseline and independent reviews before making a stronger quality claim.
