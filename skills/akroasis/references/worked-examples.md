# Worked examples

Load this reference when an edit needs a model. Each example shows the source, the edit, and the reason.

## 1. Plain script: reference, breath, and hype

Source passage:

```text
So here's the thing—it fails when the retry buffer fills up, and then, obviously, this means the producer blocks, which is crazy because it's just a bounded queue!
```

Edited passage:

```text
The retry buffer holds a fixed number of items. When that buffer fills, the producer blocks. The stall comes from the bounded queue itself.
```

| Change | Reason |
|---|---|
| Named "the retry buffer" as the subject | The source "it" has no clear referent |
| Split into three breath groups | Capacity, fill event, and cause each get one sentence |
| Replaced "this means" with a direct cause sentence | A listener cannot scan back to resolve "this" |
| Cut "So here's the thing", "obviously", "which is crazy", and the exclamation mark | Openers and hype add energy without content |
| Ended on "the bounded queue itself" | The stress position carries the cause |

Meaning check: the bounded capacity, the producer block on a full buffer, and the causal link all remain. The terms "retry buffer", "producer", and "bounded queue" stay.

## 2. Symbols, acronyms, and TTS text

Keep display text readable for caption readers. Put the spoken reading in `ttsText`.

| Display `text` | `ttsText` | Note |
|---|---|---|
| `Each check halves the interval: O(log n).` | `Each check halves the interval: big O of log n.` | Expanded wording, no digit added |
| `It handles 10^6 keys.` | `It handles ten to the sixth keys.` | No digit appears in `ttsText` that is absent from `text` |
| `The CPU waits on array[i].` | `The C P U waits on the item at index i.` | Acronym spelled once, brackets spoken as words |
| `Compare mid with the target.` | `Compare the middle index with the target.` | Series convention replaces bare `mid` |

Check sequence for a new term:

1. Ask Mimesis to synthesize or record two sentences that contain the term.
2. Listen for the term, its ending, and the next word.
3. If it is mispronounced, change `ttsText` with a phonetic respelling or voice-supported inline pronunciation.
4. Keep the visible symbol in display `text` and record the accepted form for the series.

## 3. Mimesis episode: one screenplay row

Context: binary search episode, practitioner prior knowledge, medium depth. The row names the growth rate after the visual shows the halving.

Before:

```markdown
| S02-L03 | So here's the wild part—it's O(log n), which is way better than O(n)! Watch the bracket. | build/energetic | Bracket shrinks 16 → 8 → 4 → 2 → 1 while the full sentence appears on screen. | Binary search is O(log n), which is way better than O(n)! | claim:C02 |
```

After:

```markdown
| S02-L03 | Each check cuts the active window in half. Starting from sixteen cards, four halvings leave one candidate. The number of checks grows logarithmically: O(log n). | explain/warm, slow on the final phrase | As "four halvings" lands, the bracket contracts 16 → 8 → 4 → 2 → 1. Hold the single remaining card for 1.5 s. | 4 halvings | claim:C02 |
```

| Problem in source | Fix in edit |
|---|---|
| "So here's the wild part" opens with hype | Cut the opener and lead with the subject and verb |
| "it's O(log n)" hides the referent | "The number of checks" names the subject |
| One run-on carries halving, notation, and a visual command | Three short sentences: halve, count, name the growth |
| The visual command comes after the claim | The cue word "four halvings" lands while the bracket contracts, then a 1.5 s hold |
| On-screen text repeats the whole sentence | On-screen label is two words, "4 halvings" |
| Display text carries a comparison without its scope | Move "beats a linear scan on sorted input" to its own tagged line with scope |

Abridged spoken-beat fields from `plan.json`:

```json
{
  "text": "Each check cuts the active window in half. Starting from sixteen cards, four halvings leave one candidate. The number of checks grows logarithmically: O(log n).",
  "ttsText": "[warmly] Each check cuts the active window in half. Starting from sixteen cards, four halvings leave one candidate. [pause] The number of checks grows logarithmically: big O of log n.",
  "delivery": "explain/warm, slow on the final phrase",
  "onScreen": "4 halvings",
  "role": "claim",
  "kind": "claim",
  "evidence": ["claim:C02"],
  "leadInMs": 150,
  "holdAfterMs": 1500
}
```

Notes:

- Display text and captions keep `O(log n)`. The engine hears "big O of log n" from `ttsText`.
- No digit in `ttsText` is absent from display `text`: both say "sixteen" and "four".
- A cue word such as "halvings" resolves against `ttsText`.
- The checker warns when most narrated lines lack delivery or six lines repeat one delivery. The line uses `explain/warm` and can move to `payoff/grounded` when the count lands.

## 4. Epos series: recall opening and continuity

Context: final goal "Predict why sorted order halves the active window and explain the comparison count." Prior knowledge is practitioner, depth is medium. Episode 1 teaches halving (K02). Episode 2 teaches the worst-case count (K03) and recalls K02.

Spine glossary entry for K02:

```json
{"conceptId": "K02", "preferred": "search interval", "aliases": ["search window"], "spoken": "active search interval"}
```

Before, episode 2 opening:

```text
So, quick recap: binary search checks the middle element and throws away half the search window every time, which is why it's O(log n). Now let's look at the worst case. We'll call the midpoint mid and check up to 5 elements for 16 cards.
```

After, episode 2 opening:

```text
The active search interval shrinks by half on every check. Start with sixteen sorted cards and search for the last card. The first check compares the middle index with the target. How many checks can this take in the worst case? Take a guess, then we will count every one.
```

| Problem in source | Fix in edit |
|---|---|
| Full retelling of episode 1 | One recall sentence uses the established spoken term, then applies it to a fresh case |
| "search window" is a flagged alias | Uses the glossary `spoken` form "active search interval" |
| "mid" and "midpoint" change notation | Uses the series spoken form "the middle index" |
| "which is why it's O(log n)" adds an unassigned claim | Leave growth-rate claims in episode 1, or route them through Episteme with scope |
| "So, quick recap" and "Now let's look at" | Cut the meta openers and open on the shared idea |
| No wait before the count | Ends with a prediction prompt that needs a `check/inviting` hold of 1200 to 3500 ms |
| "check up to 5 elements for 16 cards" | Keep the anchor "sixteen sorted cards" and the worst-case scope. Land the count of five comparisons after the prediction hold. |

Series conventions for Epos to record in `series.json`:

```json
"sharedConventions": {
  "notation": "Write mid for the middle index; speak it as 'the middle index'.",
  "recurringExamples": "The row of sixteen sorted cards stays the anchor across both episodes.",
  "visual": "Deep slate ground, off-white ink, one amber focal accent, and the active bracket metaphor.",
  "pronunciation": "Say 'logarithm' as LAW-guh-rih-thm.",
  "narrator": {
    "voiceId": null,
    "voiceName": null,
    "notes": "Same warm close-mic presenter across every episode; reset excitement after each payoff."
  },
  "appliesTo": "series"
}
```

Continuity result:

| Check | Result |
|---|---|
| Narrator | Same presenter. The prediction beat uses `check/inviting`. |
| Terms | "active search interval" comes from the glossary `spoken` entry. The alias is gone. |
| Notation | `mid` is spoken as "the middle index". |
| Anchor | Sixteen sorted cards return in a fresh application: searching for the last card. |
| Assistance fade | Episode 1 explains halving fully. Episode 2 recalls it in one sentence and asks a new worst-case question. |

The conventions live in Epos's `series.json`. The episode edit lives in episode 2's `script.md` and `plan.json`.

## 5. Quick fixes: openings, excitement, and pauses

| Before | After | Reason |
|---|---|---|
| "So, here's the thing" on lines 2, 4, and 6 | "The retry buffer holds eight items." | Names the subject and removes a repeated opener |
| "This is mind-blowing: four halvings!" | "Four halvings leave one card." | The fact carries the surprise |
| "Obviously, the producer blocks." | "When the buffer fills, the producer blocks." | Condition replaces filler |
| "It fails." after a 2 s pause | "The retry buffer fails." | Restores the referent after a pause |
| "You won't believe how fast this is." | "Four halvings narrow sixteen cards to one candidate." | Replaces hype with a checkable statement |
