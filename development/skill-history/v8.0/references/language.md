# Write in two registers

Tag each block with one `data-register` value. Apply ISO 24495-1 plain language to the explanation and selected ASD-STE100 rules to technical text.

## Plain language

Use `data-register="plain"` for the problem, motivations, prerequisite explanations, worked stories, and scope notes.

Lead with the point. Use familiar verbs and one name for each idea. Keep paragraphs to two to four sentences and at most 90 words. Use short sentences, periods, and commas. Omit filler, stock analogies, em dashes, and mechanical transition labels.

## Simplified technical English

Use `data-register="ste"` with a `data-ste-type` from the table. Write active sentences with explicit subjects. Use a base verb for commands. Keep noun clusters to three nouns or fewer.

| Type | Words per sentence | Form |
|---|---:|---|
| `definition` | 25 maximum | Define one term per paragraph. Use a complete sentence with a finite main verb. |
| `feedback` | 25 maximum | Explain the consequence or error. Apply the same rules to button feedback and model answers. |
| `procedure` or `recovery` | 20 maximum | Put one imperative action in one sentence per `<li>`. |
| `warning` | 20 maximum | State the precaution and the specific consequence in separate sentences. |

**Definition:** An invariant states a condition that holds before and after every valid change.

**Feedback:** The second measurement counts the same event twice. The total therefore exceeds the number of events.

## When giving a procedure

Put the condition first and name the actor: “Before you restart the service, save the log.” Use direct commands. Split alternatives into separate conditional steps. Use at most seven items per ordered list. For longer procedures, give each phase its own block. Match the heading count to the list.

Place a warning block immediately before the procedure. Use `WARNING` for injury, `CAUTION` for loss or an incorrect result, and `NOTE` for facts only. Name a real risk or mistake relevant to the example.

**CAUTION:** Before you reset the counter, record its value. A reset erases the baseline.

Include protective actions in the numbered steps, even when the warning mentions them. Put protection before diagnosis. Give only actions a person can perform. Record each input before a later step uses it.

1. Record the counter increase over ten seconds.
2. Reset the counter.
3. Run the test for ten seconds.
4. Compare the new count with the baseline for the same interval.
