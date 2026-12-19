# Compact HTML skeleton and LLM anti-pattern checklist

## 1. Minimal compliant HTML structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Domain-Specific Lesson Title</title>
  <style>
    body {
      --fb-bg: #faf9f6;
      --fb-surface: #ffffff;
      --fb-fg: #1c1f24;
      --fb-muted: #555e6b;
      --fb-border: #d8dce2;
      --fb-accent: #0f5f5c;
      --fb-accent-soft: #e6f3f2;
      --fb-warn: #a63d17;
      --fb-warn-soft: #fdf0eb;
      margin: 0;
      font-family: Georgia, "Iowan Old Style", serif; /* Pick domain-fit font */
      font-size: 16px;
      line-height: 1.6;
      background: var(--background, var(--fb-bg));
      color: var(--foreground, var(--fb-fg));
    }
    @media (prefers-color-scheme: dark) {
      body {
        --fb-bg: #131619;
        --fb-surface: #1b2026;
        --fb-fg: #e8edf2;
        --fb-muted: #9da8b5;
        --fb-border: #2f3843;
        --fb-accent: #4cc2bc;
        --fb-accent-soft: #152d2c;
        --fb-warn: #f08a65;
        --fb-warn-soft: #331d15;
      }
    }
    /* Never put color fallbacks on :root. Keep all font-size >= 12px. */
  </style>
</head>
<body>
  <div class="lesson-shell">
    <header class="lesson-header">
      <div class="lesson-title">Concrete Lesson Title</div>
      <div class="lesson-meta">
        <span id="step-pos">Step 1 of 6</span>
        <span id="read-time">11 min</span>
      </div>
    </header>

    <section class="step active" data-step="1" data-step-type="intro">
      <h1>Point-stating problem headline</h1>
      <div data-register="plain">
        <p>Concrete opening scene with real numbers or failure symptom.</p>
        <p>By the end of this lesson, you can [observable capability]. Watch for [causal thread].</p>
      </div>
      <div class="checkpoint" data-quiz="prediction">
        <p>Predict before continuing: [one core-concept question].</p>
        <textarea placeholder="Write one sentence..."></textarea>
      </div>
    </section>

    <section class="step" data-step="2" data-step-type="content">
      <h2>Point-stating causal heading for idea one</h2>
      <div data-register="plain">
        <p>Explain real mechanism before naming the technical term.</p>
      </div>
      <div class="ste-box" data-register="ste" data-ste-type="definition">
        <p><strong>Term:</strong> Crisp active definition in 25 words or fewer.</p>
      </div>
      <div class="worked-example" data-block="worked-example" data-register="plain">
        <p>Concrete worked numbers showing why each step occurs.</p>
      </div>
      <figure class="svg-wrap">
        <svg viewBox="0 0 640 200" role="img" aria-labelledby="fig1-t fig1-d">
          <title id="fig1-t">Short descriptive title</title>
          <desc id="fig1-d">One sentence explaining the causal flow shown.</desc>
          <!-- Static SVG geometry using var(--fb-*) tokens and font-size >= 12 -->
          <rect x="24" y="60" width="160" height="64" rx="4" fill="var(--fb-surface)" stroke="var(--fb-border)"/>
          <text x="104" y="96" text-anchor="middle" font-size="14" fill="var(--fb-fg)">Cause</text>
          <line x1="184" y1="92" x2="260" y2="92" stroke="var(--fb-accent)" stroke-width="2"/>
          <rect x="260" y="60" width="160" height="64" rx="4" fill="var(--fb-accent-soft)" stroke="var(--fb-accent)"/>
          <text x="340" y="96" text-anchor="middle" font-size="14" fill="var(--fb-fg)">Effect</text>
        </svg>
      </figure>
      <div class="checkpoint" data-quiz="mc">
        <p>Applied diagnostic question?</p>
        <button type="button" data-option="a" data-correct="true" data-feedback="Correct. State the exact causal reason in 25 words or fewer.">Balanced option A</button>
        <button type="button" data-option="b" data-correct="false" data-feedback="Incorrect. State why this mechanism fails in 25 words or fewer.">Balanced option B</button>
        <button type="button" data-option="c" data-correct="false" data-feedback="Incorrect. State why this mechanism fails in 25 words or fewer.">Balanced option C</button>
        <div class="feedback-out" data-register="ste" data-ste-type="feedback" aria-live="polite"></div>
      </div>
    </section>

    <!-- Recovery step uses strict STE procedural rules (<= 20 words, imperative, condition first) -->
    <section class="step" data-step="5" data-step-type="content">
      <h2>Step-by-step recovery procedure when the system fails</h2>
      <div class="ste-warning" data-register="ste" data-ste-type="warning">
        <p><strong>WARNING:</strong> State the exact hazard command before risky work. State what injury or damage occurs.</p>
      </div>
      <div class="ste-procedure" data-register="ste" data-ste-type="recovery">
        <ol>
          <li>Measure the failing state before you change any setting.</li>
          <li>If the value crosses the threshold, apply the safe fallback immediately.</li>
          <li>Verify the recovery reading against the target range.</li>
        </ol>
      </div>
    </section>

    <section class="step" data-step="6" data-step-type="summary">
      <div class="done-mark" data-complete="true">Lesson complete</div>
      <h2>What you can now predict and fix</h2>
      <div data-register="plain">
        <ul>
          <li>Four to six concise capability takeaways.</li>
        </ul>
      </div>
    </section>

    <nav class="lesson-nav">
      <button type="button" id="btn-back">Back</button>
      <button type="button" id="btn-next">Continue</button>
    </nav>
  </div>
</body>
</html>
```

## 2. Recurring LLM failure modes to check before finishing

1. **Source leakage:** Never write "as Slide 4 shows", "the brief states", or "the lecturer mentioned" anywhere — including inside quiz feedback attributes!
2. **Procedural sentence bloat:** Smaller models jam 3 actions and an explanation into one 45-word numbered step. Split every step into 1 atomic imperative action of <= 20 words, with any condition first.
3. **Model-answer sprawl:** Free-recall model answers often balloon into one 40-word sentence. Split into 2 or 3 crisp STE sentences of <= 25 words each.
4. **Empty JS-only SVGs:** Always render the complete default state directly inside the HTML `<svg>` markup so the figure works statically even before JS runs.
5. **Option-length giveaways:** Keep all multiple-choice options within 5 words of each other so the learner cannot guess the longest option.
6. **Em dashes and slop words:** Replace every `—` with a period or comma, and cut filler adjectives (`crucial`, `pivotal`, `fascinating`, `delve`, `utilize`).
