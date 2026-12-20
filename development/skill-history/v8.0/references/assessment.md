# Check what the learner can do

Match the final check to the promised action. For a debugging lesson, give a new failing case and ask which step caused it. For a derivation, change an input and ask which result changes.

## Predict, observe, explain

Use one `data-quiz="prediction"` with a labeled `<textarea id="pred-input">`. Ask for a prediction using only familiar terms. Place the prompt immediately before the section that resolves it. Keep the answer out of intervening headings, figures, and navigation labels.

Echo the response verbatim as text inside `data-prediction-echo="true"`. Show the actual result and explain the cause. Give readers who skipped the prediction the same explanation.

## Multiple choice

Use `data-quiz="mc"`. Test material the learner has already seen. Change the numbers, inputs, or failure scenario. Give each distractor a plausible underlying mistake.

- Provide four buttons with `data-option` values `a` through `d`. Mark exactly one `data-correct="true"`.
- Keep the options parallel and similar in length. Aim for five to eight words each.
- Rotate correct positions evenly within the lesson. Use each position before repeating one. When producing a series, vary the starting position across lessons.
- Give each button a complete `data-feedback` explanation of at least eight words. Escape embedded quotes. Explain the cause of the result even for correct answers.

## Written recall

Use `data-quiz="recall"` with a labeled `<textarea>` before the reveal button. Ask the learner to reconstruct the mechanism or justify a decision. Place procedural recall after the procedure. Hide the one or two sentence model answer until the learner requests it. Use a unique answer ID for each reveal control.
