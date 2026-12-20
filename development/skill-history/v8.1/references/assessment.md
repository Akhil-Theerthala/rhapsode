# Check what the learner can do

Match the final check to the concept map and the promised action. For a debugging lesson, give a new failing case and ask which concept explains it. For a comparison, ask the learner to choose between two new cases. For a derivation, change an input and ask which result changes.

## Predict, observe, explain

Use one `data-quiz="prediction"` with a labeled `<textarea id="pred-input">`. Ask for a prediction using only familiar terms. Place the prompt immediately before the section that resolves it, and keep the answer out of intervening headings, figures, and navigation labels.

Do not let the answer sit visible beside the prompt on a common desktop or mobile viewport. Gate the explanation in a closed native `<details>` element or give the learner a visible way to compare a committed prediction later. Echo the response verbatim as text inside `data-prediction-echo="true"`. Show the actual result and explain the cause.

## Multiple choice

Use `data-quiz="mc"`. Test material the learner has already seen. Change the numbers, inputs, or case. Give each distractor a plausible underlying misconception.

- Provide four buttons with `data-option` values `a` through `d`. Mark exactly one `data-correct="true"`.
- Keep the options parallel and similar in length. Aim for five to eight words each.
- Rotate correct positions evenly within the lesson. Use each position before repeating one. When producing a series, vary the starting position across lessons.
- Give each button a complete `data-feedback` explanation of at least eight words. Escape embedded quotes. Explain the cause of the result even for correct answers.

Check every question stem against the exact conditions in the lesson. Include the qualifier that makes the answer unique. Avoid reusing the worked example with one name changed. Cover the main concepts and distinctions, not only the easiest ones. Give every distractor a plausible misconception and remove obvious filler. Do not repeat the same concept across two checks unless the second applies it in a meaningful new way.

## Written recall

Use `data-quiz="recall"` with a labeled `<textarea>` before a native `<details>` disclosure. Ask the learner to reconstruct the mechanism, explain the concept, or justify a decision. Place procedural recall after the procedure.

Answer every part of the prompt. List all valid answers when the question admits alternatives. Model answers should explain the cause in one or two sentences. Keep an answer from giving away an adjacent multiple-choice question. Native `<details>` keeps answers available without JavaScript.

## Coverage audit

List each essential concept and distinction from the concept map against at least one teaching block and one check. Leave optional material untested. Replace a check that only asks for a phrase from the page. Ask the learner to use the concept on a fresh case instead. After a disclosed answer, the learner should still have a meaningful check to complete.
