# Anti-anchoring HTML v4 skeleton and pre-validation checklist

## 1. Placeholder-token HTML skeleton (choose a domain palette from `visual-and-html.md`)

Replace EVERY `#PICK_DOMAIN_*` placeholder below with the WCAG-verified light and dark hex tokens matching your subject's row in [visual-and-html.md](visual-and-html.md) Section 2. Never leave placeholder tokens in the final file.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Domain-Specific Lesson Title</title>
  <style>
    body {
      /* Replace all tokens below with your subject's row in references/visual-and-html.md */
      --fb-bg: #PICK_DOMAIN_BG_LIGHT;
      --fb-surface: #ffffff;
      --fb-surface-alt: #f3f4f6;
      --fb-fg: #PICK_DOMAIN_FG_LIGHT;
      --fb-muted: #525b66;
      --fb-border: #d5dae0;
      --fb-accent: #PICK_DOMAIN_ACCENT_LIGHT;
      --fb-on-accent: #ffffff;
      --fb-warn: #PICK_DOMAIN_WARN_LIGHT;
      --fb-on-warn: #ffffff;
      --fb-ok: #PICK_DOMAIN_OK_LIGHT;
      --fb-on-ok: #ffffff;
      margin: 0;
      font-family: /* Choose domain-matched serif, humanist sans, or mono+sans pair */;
      font-size: 16px;
      line-height: 1.6;
      background: var(--background, var(--fb-bg));
      color: var(--foreground, var(--fb-fg));
    }
    @media (prefers-color-scheme: dark) {
      body {
        --fb-bg: #PICK_DOMAIN_BG_DARK;
        --fb-surface: #1a1f26;
        --fb-surface-alt: #222832;
        --fb-fg: #PICK_DOMAIN_FG_DARK;
        --fb-muted: #9aa6b4;
        --fb-border: #2f3844;
        --fb-accent: #PICK_DOMAIN_ACCENT_DARK;
        --fb-on-accent: #PICK_DOMAIN_ON_ACCENT_DARK; /* Dark ink >= 6.5:1 on bright accent */
        --fb-warn: #PICK_DOMAIN_WARN_DARK;
        --fb-on-warn: #PICK_DOMAIN_ON_WARN_DARK;
        --fb-ok: #PICK_DOMAIN_OK_DARK;
        --fb-on-ok: #PICK_DOMAIN_ON_OK_DARK;
      }
    }
    .step { display: none; }
    .step.active { display: block; }
    .nav-btn.primary {
      background: var(--fb-accent);
      color: var(--fb-on-accent);
      border: 1px solid var(--fb-accent);
    }
  </style>
</head>
<body>
  <div class="lesson-shell">
    <header class="lesson-header">
      <div class="lesson-title">Concrete Lesson Title</div>
      <div class="lesson-meta">
        <span id="step-pos">Step 1 of 6</span>
        <span id="read-time">12 min</span>
      </div>
    </header>

    <!-- STEP 1: INTRO WITH WIRED POE PREDICTION -->
    <section class="step active" data-step="1" data-step-type="intro">
      <h1>Point-stating problem headline</h1>
      <div data-register="plain">
        <p>Concrete opening scene with real numbers or symptoms. Expand acronyms on first use.</p>
        <p>By the end of this lesson, you can [observable capability]. Watch for [causal thread].</p>
      </div>
      <div class="checkpoint" data-quiz="prediction">
        <p>Predict before continuing: [core-concept question].</p>
        <textarea id="pred-input" placeholder="Write one sentence..."></textarea>
      </div>
    </section>

    <!-- FIRST RESOLUTION STEP: ECHOES STEP 1 PREDICTION BEFORE SPOILING IT -->
    <section class="step" data-step="2" data-step-type="content">
      <h2>Point-stating causal heading</h2>
      <div data-register="plain">
        <p>Explain the real cause before naming the technical term or equation.</p>
      </div>
      <div class="poe-echo" data-prediction-echo="true" data-register="plain">
        <p><strong>Your Step 1 prediction:</strong> <span id="pred-echo-text">You skipped the Step 1 prediction.</span></p>
        <p><strong>Actual mechanism:</strong> Compare your prediction with the physical cause shown above.</p>
      </div>
      <!-- Rotate correct keys across a, b, c, d across the lesson; 4 balanced options per MC -->
      <div class="checkpoint" data-quiz="mc">
        <p>Apply the mechanism to a fresh numerical scenario:</p>
        <button type="button" data-option="a" data-correct="false" data-feedback="Incorrect. Explain the exact causal reason this fails in <= 25 words.">Balanced distractor A</button>
        <button type="button" data-option="b" data-correct="false" data-feedback="Incorrect. Explain the exact causal reason this fails in <= 25 words.">Balanced distractor B</button>
        <button type="button" data-option="c" data-correct="true" data-feedback="Correct. Explain why this option satisfies the causal rule in <= 25 words.">Balanced correct answer C</button>
        <button type="button" data-option="d" data-correct="false" data-feedback="Incorrect. Explain the exact causal reason this fails in <= 25 words.">Balanced distractor D</button>
        <div class="feedback-box" data-register="ste" data-ste-type="feedback" aria-live="polite"></div>
      </div>
      <!-- Every recall prompt requires an overt <textarea> commit box above the reveal button -->
      <div class="checkpoint" data-quiz="recall">
        <p>In one or two sentences, explain the causal mechanism without rereading:</p>
        <textarea id="recall-1" placeholder="Type your explanation first..."></textarea>
        <button type="button" data-reveal="recall-1-ans">Reveal model answer</button>
        <div class="feedback-box" id="recall-1-ans" data-register="ste" data-ste-type="feedback">
          <p>Concise STE model answer using only taught mechanisms (<= 25 words per sentence).</p>
        </div>
      </div>
    </section>

    <!-- RECOVERY STEP: FINITE-VERB WARNING + CLOSED HUMAN STATE-TRANSITION PROCEDURE -->
    <section class="step" data-step="5" data-step-type="content">
      <h2>Run this four-step recovery procedure when the system fails</h2>
      <div class="ste-warning" data-register="ste" data-ste-type="warning">
        <p><strong>CAUTION:</strong> Before you test component resistance, turn input power off. Stored energy damages your meter.</p>
      </div>
      <div class="ste-procedure" data-register="ste" data-ste-type="recovery">
        <ol>
          <li>Before you change any setting, measure the failing state.</li>
          <li>If the reading crosses the limit, isolate the energy source.</li>
          <li>Replace the damaged component.</li>
          <li>After repair, verify the reading stays inside the target band.</li>
        </ol>
      </div>
    </section>

    <section class="step" data-step="6" data-step-type="summary">
      <div class="done-mark" data-complete="true">Lesson complete</div>
      <h2>What you can now predict and fix</h2>
      <div data-register="plain"><ul><li>Four to six concise capability takeaways.</li></ul></div>
    </section>

    <nav class="lesson-nav">
      <button type="button" id="btn-back">Back</button>
      <button type="button" class="nav-btn primary" id="btn-next">Continue</button>
    </nav>
  </div>
  <script>
    (function () {
      const steps = Array.from(document.querySelectorAll('.step'));
      // Compute full-lesson reading time by summing .textContent across all .step elements
      const totalWords = steps.reduce((acc, el) => acc + (el.textContent || '').trim().split(/\s+/).length, 0);
      const figs = document.querySelectorAll('svg').length;
      const mcs = document.querySelectorAll('[data-quiz="mc"]').length;
      const recalls = document.querySelectorAll('[data-quiz="recall"]').length;
      const rt = document.getElementById('read-time');
      if (rt) rt.textContent = Math.ceil(totalWords / 160 + 0.75 * figs + 0.75 * mcs + 1.5 * recalls) + ' min';

      // Sync Step 1 prediction verbatim into the first resolution step's POE echo box
      const predInput = document.getElementById('pred-input');
      const predEcho = document.getElementById('pred-echo-text');
      if (predInput && predEcho) {
        const sync = () => {
          const val = predInput.value.trim();
          predEcho.textContent = val || 'You skipped the Step 1 prediction.';
        };
        predInput.addEventListener('input', sync);
        sync();
      }
    })();
  </script>
</body>
</html>
```

## 2. Pre-validation defect checklist (Stage 7 audit)

1. **Domain-distinct palette & WCAG >= 4.5:1:** Selected the discipline-matched palette and typography from `visual-and-html.md` (zero placeholders, zero `#ffffff` text on accent/warn fills, semantic curve labels).
2. **Zero forward references & acronym expansion:** Title concept introduced in Steps 1–2; every term, symbol, table column, and simulator banner appears *only after* its introducing step; every domain acronym (`AC`, `DC`, `IV`, `SBP`, `DBP`, `QRS`, `ROC`, `P&L`, etc.) is expanded on first visible use.
3. **Constructive alignment, Haladyna MC balance & overt retrieval:** Every MC has **4 balanced options**, rotates keys across `a/b/c/d`, and uses **fresh transfer numbers**. Every recall prompt includes `<textarea>`. `[data-prediction-echo="true"]` sits on the **first** resolution step. Any referenced lookup table is provided inline.
4. **Synchronized SVG geometry & PhET simulator fidelity:** Zero gaps, zero circle-covered arrowheads, zero text clipping/collisions, axis ticks share the curve's `mapX`/`mapY` function, stacked-bar narrow labels sit above/below the row, `<desc>` matches drawn parts, zero pixel coordinates in captions, controls update BOTH geometry and text, and read time sums `.step` `.textContent`.
5. **Atomic, finite-verb, human-actor STE:** Every procedural `<li>` and `WARNING`/`CAUTION` sentence is `<= 20` words, single atomic action, finite verb (`Before you ...`, never `Before ...ing`), with explicit numbered safety state transitions and input measurements, human actions only, and exact heading-to-`<li>` count parity (`<= 7` per phase). One defined term per `<p>` (`<= 25w`/sentence).
6. **SME physics, math, clinical & protocol accuracy:** Explicit scope/parameter guards under every simplified formula; every displayed equation worked numerically at least once; single consistent model assumption across diagram readouts; complete proof comparison rules; valid table columns and safety contraindications.
