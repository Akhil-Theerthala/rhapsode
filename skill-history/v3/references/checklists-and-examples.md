# Anti-anchoring HTML v3 skeleton and pre-validation checklist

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

    <!-- RESOLUTION STEP: ECHOES STEP 1 PREDICTION BESIDE REAL MECHANISM -->
    <section class="step" data-step="3" data-step-type="content">
      <h2>Point-stating causal heading</h2>
      <div data-register="plain">
        <p>Explain the real cause before naming the technical term or equation.</p>
      </div>
      <div class="poe-echo" data-prediction-echo="true" data-register="plain">
        <p><strong>Your Step 1 prediction:</strong> <span id="pred-echo-text">You skipped the Step 1 prediction.</span></p>
        <p><strong>Actual mechanism:</strong> Compare your prediction with the physical cause shown above.</p>
      </div>
      <figure class="svg-wrap">
        <svg viewBox="0 0 640 200" role="img" aria-labelledby="fig1-t fig1-d">
          <title id="fig1-t">Short descriptive title</title>
          <desc id="fig1-d">One sentence explaining the causal flow shown.</desc>
          <defs>
            <marker id="arr-accent" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--fb-accent)"/>
            </marker>
          </defs>
          <rect x="24" y="60" width="160" height="64" rx="4" fill="var(--fb-surface)" stroke="var(--fb-border)"/>
          <text x="104" y="96" text-anchor="middle" font-size="14" fill="var(--fb-fg)">Cause</text>
          <line x1="184" y1="92" x2="258" y2="92" stroke="var(--fb-accent)" stroke-width="2" marker-end="url(#arr-accent)"/>
          <rect x="260" y="60" width="160" height="64" rx="4" fill="var(--fb-accent)" stroke="var(--fb-accent)"/>
          <text x="340" y="96" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fb-on-accent)">Effect</text>
        </svg>
      </figure>
    </section>

    <!-- RECOVERY STEP: CONDITION-FIRST WARNING + ATOMIC <= 7-STEP PROCEDURE -->
    <section class="step" data-step="5" data-step-type="content">
      <h2>Run this four-step recovery procedure when the system fails</h2>
      <div class="ste-warning" data-register="ste" data-ste-type="warning">
        <p><strong>CAUTION:</strong> Before resistance tests, discharge the capacitor below 1 V. Stored charge damages your meter.</p>
      </div>
      <div class="ste-procedure" data-register="ste" data-ste-type="recovery">
        <ol>
          <li>Before you change any setting, measure the failing state.</li>
          <li>If the reading crosses the limit, isolate the protected rail.</li>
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
      // Compute reading time from .textContent across ALL steps (never document.body.innerText!)
      const totalWords = steps.reduce((acc, el) => acc + (el.textContent || '').trim().split(/\s+/).length, 0);
      const figs = document.querySelectorAll('svg').length;
      const mcs = document.querySelectorAll('[data-quiz="mc"]').length;
      const recalls = document.querySelectorAll('[data-quiz="recall"]').length;
      const rt = document.getElementById('read-time');
      if (rt) rt.textContent = Math.ceil(totalWords / 160 + 0.75 * figs + 0.75 * mcs + 1.5 * recalls) + ' min';

      // Sync Step 1 prediction verbatim into the later POE echo element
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

1. **Domain-distinct palette & WCAG >= 4.5:1:** Selected the discipline-matched palette and typography from `visual-and-html.md` (zero placeholder tokens left, zero `#ffffff` text on `var(--fb-accent)`/`--fb-warn` fills, zero mismatched color names in captions).
2. **Zero forward references & acronym expansion:** Every term, symbol, component, table column, and slider variable appears *only after* its introducing step; every domain acronym (`RAAS`, `AC`, `DC`, `IV`, `ROC`, `P&L`, `SD`, `CT`, etc.) is expanded on first visible use.
3. **Constructive alignment & inline tables:** Every MC option, distractor explanation, and recall model answer uses only mechanisms taught in earlier steps. Any lookup table referenced by a procedure (e.g., `z`-table) is provided inline.
4. **SVG micro-geometry & linked simulator fidelity:** Zero open wire gaps, zero arrowheads covered by `<circle>` nodes, zero clipped or overlapping static `<text>`, monotonic causal timelines (`x_effect >= x_cause`), bar labels fit (`barWidth >= chars*8 + 16`), simulator updates BOTH geometry and text on every control change, reproduces the anchor case, has zero dead branches, and uses `.step` `.textContent` (never `.innerText`).
5. **Atomic, urgency-first, condition-first STE:** Every `<li>` inside `procedure`/`recovery` has **exactly 1 sentence and 1 atomic imperative action (`<= 20` words)**—zero compound `and`/`or` commands, zero trailing conditions, explicit `If` guards on branches, and exact heading-to-`<li>` count parity (`<= 7` per phase).
6. **Formula scope & SME physics/clinical accuracy:** Every simplified formula states its exact parameter/domain guard (`σ = 1.0`, `CCM`, `ΔAP = 0`), physical equilibrium loops are exact, clinical steps guard contraindications, and multi-term protocol edge cases are faithfully traced.
