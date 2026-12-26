# Listening pass: narration checks

Read this reference for any spoken passage: a plain presenter script, a Mimesis screenplay, or an Epos episode. Before drafting a new script or rewriting for a new audience, resolve the learner interview in section 2. Run the preservation gate first. Then run the listening checks in order. Treat sentence length and timing numbers as editorial limits, not learning laws.

## 1. Preservation gate

Compare the source line and the edit before accepting any change.

| Item | Keep unchanged |
|---|---|
| Numbers and units | Exact value, rounding, and unit |
| Qualifications | "only if", "at most", "worst case", "on average", "can", "may", "usually" |
| Quantifiers | "all", "each", "some", "at least", "no more than" |
| Negation | "not", "never", "cannot", "fails to" |
| Scope | The system, input, range, or case the claim covers |
| Cause and uncertainty | Causal link, correlation, and confidence level |
| Names and terms | Entity names, product names, and preferred terms |

**Check:** Read the old and new line side by side and tick every row. **Pass when** each row matches or the owner approved the change.

- Keep exact values in on-screen text and captions.
- Round in speech only when the rounded value still gives the same scope and conclusion.
- Do not drop a comparison to shorten a beat. Move it to its own tagged line with its scope.
- Never widen a bound. "Worst case" stays worst case, and "usually" stays usually.

## 2. Frame: goal, background, depth, gap

Keep the three controls separate. Each one changes a different decision. Add the listener's concrete starting point and gap as evidence for them.

| Control | What it names | Edit consequence |
|---|---|---|
| Learner goal | What the listener can explain or do after this script or episode, and how they will use it | Point every kept beat at it. Cut tangents that do not serve it. |
| Prior knowledge (`entry_profile`) | Starting background: `novice`, `practitioner`, or `advanced`, plus one concrete related thing the listener knows or finds fuzzy | Sets scaffolding. Novices need a concrete anchor before each new term or symbol, an explicit breaking point, and one comprehension check. Practitioners need brief refreshers only for blocking gaps. Advanced listeners need formal framing, fewer prompts, and productive inference gaps where the topic is not safety-critical. |
| Depth (`low`, `medium`, `high`) | Target rigor. Low: explain and apply straightforward cases. Medium: trace mechanisms, distinguish cases, and transfer. High: derive, implement, diagnose failures, and handle edges. | Sets what the listener does with the idea. It does not add or remove scaffolding. |

### Ask before drafting

Before a new script or a major audience rewrite, stop and ask in one short turn. Wait for the reply. Ask when the learner goal, listener background, or depth is missing from the prompt, prior turn, spine, Mimesis brief, or Epos manifest. Ask only what is still missing, 2 to 4 crisp questions at most:

1. What should the listener be able to explain or do after listening or watching?
2. What is their current background: beginner, practitioner, or advanced? Name one concrete related thing they already know or find fuzzy. If this is for other viewers, describe them.
3. What depth do you want: overview and apply, trace mechanisms, or derive and diagnose?

Never infer prior knowledge from topic difficulty alone. Reuse an answer already in the brief once, and never ask it twice.

Skip the questions when the brief already answers them. Also skip during narrow line or TTS polish that keeps the same audience. Skip when the user says to skip or draft now, or when interaction is unavailable. On a skip without answers, state two explicit provisional assumption lines that are easy to correct, then proceed.

### Deep understanding

Do not recite facts or summaries. Teach to the listener's goal and gap.

- Anchor each new idea in one concrete thing the listener already knows. Name the relation.
- Trace why the mechanism works in the order the cause runs. Show the moving part that produces the outcome.
- Name where the analogy or rule breaks. Say what replaces it there.
- Build a short fresh-case prediction or explanation pause before revealing the payoff. Let the listener attempt it, then model the answer or give feedback.
- Never claim comprehension without a listener check. A retell shows recall, not understanding. A prediction or explanation attempt shows whether the listener can use the idea.

**Check:** Name the goal, background, depth, and gap from the prompt, prior turn, spine, Mimesis brief, or Epos manifest. State any remaining inference. **Pass when** each edit traces to the right control and the interview answers are reused, not guessed.

- Do not add a novice analogy to fix a depth gap.
- Do not raise depth to fix missing scaffolding.
- Keep direct address, contractions, and answered questions for short and medium lessons. Reduce chatty framing for long lessons and advanced listeners.
- Give every concept that is new to the stated prior knowledge a concrete anchor before or when it appears.
- Match the prediction or explanation check to the stated gap, not to a generic quiz.

## 3. Listening without the screen

Cover the Visual action, On-screen text, and layout columns. Read only the Spoken column or passage aloud. Listen to existing audio without video when it exists.

**Check:** Can a listener name the subject, the action, and the point without seeing the frame? **Pass when** no line depends on "this", "that", "here", "above", or "the blue one" to make sense.

- Put every essential visual fact into the spoken words. On-screen labels alone do not serve a listener who cannot see.
- Ask a fresh reader with no history to retell the through-line and key takeaways from the spoken lines alone. Mimesis Stage 2 logs this retell in `record.md`.
- **Pass when** the retell matches the learner goal, keeps the scope, and invents no facts.
- A retell shows recall, not understanding. Add a fresh-case prediction or explanation attempt when the goal needs transfer.
- Do not rely on tone, color, or position words alone to carry a contrast. Speak the contrast.

## 4. Breath and sentence shape

Read each line aloud in one breath.

**Check:** If you run out of air or must inhale mid-clause, split the line or move the pause to a clause boundary. **Pass when** each line is comfortable in one breath and a listener can repeat the point after one hearing.

- Put one claim in each beat. Split a beat that carries two new ideas.
- Put one idea in each breath group. Split long subject stacks, stacked clauses, and long asides.
- Vary sentence length. Follow a long explanation with a short landing when the content earns it.
- When the 30-word spoken soft warning fires, decide by breath, not by word count.
- Lead each sentence with its subject and verb. Put known context first and the new term or value last.
- Keep subject and verb close. Do not bury the verb under a long opener.

## 5. Reference recovery

A listener cannot scan backward. Name the referent again after a pause, scene change, visual change, or competing noun.

**Check:** Inspect every bare "it", "they", "this", "that", "these", and "those" sentence opener. Inspect "the former", "the latter", "here", "above", and "below". Replace the pointer with the noun when more than one referent is active or the last mention is more than one sentence back.

```text
Before: The scheduler retries the job after a timeout. This can loop forever.
After:  The scheduler retries the job after a timeout. That retry can loop forever.

Before: It fails. The retry buffer overflows.
After:  The retry buffer fails. It overflows.
```

- Keep one term per concept. Use the glossary preferred term in display text and its spoken form in speech. Repeat the noun instead of rotating synonyms.
- Put old, known context first. Put the emphasized or new point last.
- Delete transitions that claim a relation the passage does not carry.
- Allow inference gaps only for advanced listeners. Never allow them in safety-critical instructions.
- Speak key terms, values, and contrasts. Do not leave them only on screen.

## 6. Symbols, acronyms, and pronunciation

List every symbol, formula, acronym, unit, and code identifier in the active passage before recording or synthesis.

**Check:** Does each item have one spoken form that works without the notation? **Pass when** the list is complete and each form is used every time.

- Read the authoritative form first: `symbols[].spokenForm` in the spine, a glossary `spoken` entry when present, or series `sharedConventions.notation` and `pronunciation`.
- Write a plain spoken form when none exists. Record it with the owner so later episodes reuse it.

| Display text | Spoken form or `ttsText` | Rule |
|---|---|---|
| `O(log n)` | "big O of log n" | Expand at first use, then reuse the wording |
| `10^6` | "ten to the sixth" | Expand powers and units into words |
| `array[i]` | "the item at index i" | Do not read brackets aloud |
| `[0, 1]` | "the interval from zero to one" | Prefer words to raw syntax |
| `mid` | "the middle index" | Follow the series notation convention |
| `CPU` | "C P U" or "processor" | Pick one treatment and keep it |

- Read grouping aloud for equations and fractions, for example "the fraction x plus one over n". Give intuition first and symbols second.
- Say what a code line achieves. Name only load-bearing identifiers and trace one concrete pass.
- Listen back to the term, its ending, and the next word. If TTS mispronounces it, change `ttsText` with a phonetic respelling or voice-supported inline pronunciation. Keep the visible symbol in display `text`.
- In Mimesis, digits in `ttsText` must already appear in display `text`. Write the number word or keep the digit consistently.
- For recurring terms, record the accepted pronunciation in the series convention or pronunciation dictionary.

## 7. Pauses and visual sync

Point to the visual change, state the relation, then pause. Example: "Watch the right boundary move left. Only values that can still hold the target survive."

**Check:** Does each visual action start no later than the words that name it and settle before the next beat? **Pass when** every hold has a reason and the listener has time to look before the next claim.

- Put pauses at idea boundaries. Put the pause where the listener would think, not mid-phrase.
- Use `—` or `...` in `ttsText` for micro-pauses. Use a bracketed pause tag in `ttsText` only. Never put audio tags in display text or captions.
- In Mimesis, keep `leadInMs` and `holdAfterMs` at 80–250 ms between connected beats. Reserve 1200–3500 ms holds for prediction, explanation, and reveal beats. Check lines need `holdAfterMs` of at least 1200 ms.
- Name what changes and why it matters. Avoid screen layout talk such as "in the top left corner".
- Keep on-screen text to sparse labels and key terms. Do not repeat the spoken line on screen word for word.
- Do not let a critical contrast rely on tone alone. Speak it and let the visual show it.

## 8. Rhythm, repeated openings, and excitement

Read 5 to 10 consecutive lines aloud. Mark the stressed word in each sentence and aim for one main stress.

**Check:** List the first two words of each spoken line. **Pass when** no run of three or more lines shares one opener unless it is a deliberate callback.

- Cut openers that only announce a transition: "So", "Now", "Here's the thing", "Next up".
- Cut hype that adds no fact: "mind-blowing", "insane", "revolutionary", "game-changing", "you won't believe", "let's dive in".
- Remove exclamation marks from display text. Let the fact carry the surprise.
- Keep audio tags sparse in `ttsText`, at most one per tonal shift. Reset excitement after a payoff.
- In Mimesis, vary `delivery` across the guided palette. Never leave most narrated lines blank or repeat one delivery for six lines.
- Cut meta announcements such as "In this video we will cover". Keep orientation only when the listener needs it.
- **Pass when** a listener hears one presenter guiding an idea, not an announcer, and no line exists only to raise energy.

## 9. TTS text and captions

Keep the display surface and the speech surface distinct. Both surfaces must carry the same meaning, numbers, and scope.

| Surface | Who reads it | What belongs there |
|---|---|---|
| Display `text`, Spoken line, captions, SRT | Viewers and caption readers | Clean, complete, caption-safe words |
| `ttsText` | Speech engine | Audio tags, expanded symbols, powers, units, and pronunciation helpers |

**Check:** Read the display line alone, then read the `ttsText` line alone. **Pass when** both say the same thing and each is fit for its reader.

- Keep audio tags, raw SSML, slash tokens such as `foo/bar`, and semicolons out of display text. Write "a and b" or "from a to b" instead.
- Split captions at phrase boundaries, not mid-phrase. In Mimesis keep display words within 42 characters per caption line and two lines per cue.
- Avoid long unbreakable tokens such as URLs and long identifiers in spoken lines. Long tokens break caption wraps.
- When captions carry all sound in a silent video, every essential fact and contrast must be in the visible line.
- For narrated video, ship accurate sidecar captions and a transcript for access. Do not turn the frame into a copy of the script.

## 10. Close the pass

- Tick the preservation gate for every changed line.
- Confirm the controls and gap are named from evidence and matched by the edits.
- Confirm missing controls were asked in one short turn or skipped with provisional assumptions.
- Confirm the screen-off read, the fresh-context retell, and any fresh-case listener check pass.
- Confirm each new idea has an anchor, a why-trace, a breaking point, and a listener check with feedback.
- Confirm no line claims understanding without a listener response.
- Confirm each symbol, acronym, and term has one spoken form.
- Confirm each pause and hold has a reason and cue words land with visual changes.
- Confirm openers and delivery vary, with no hype left.
- Confirm display text is caption-safe and `ttsText` is speech-ready.
- Run the owning deterministic check. Fix every hard error before handoff.
