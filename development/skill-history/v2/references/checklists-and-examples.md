# Compact HTML v2 skeleton and anti-pattern checklist

## 1. Compliant HTML skeleton (paired contrast tokens, arrowheads, closed POE loop)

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
      --fb-on-accent: #ffffff;
      --fb-accent-soft: #e6f3f2;
      --fb-warn: #a63d17;
      --fb-on-warn: #ffffff;
      --fb-warn-soft: #fdf0eb;
      --fb-ok: #1b6b3a;
      --fb-on-ok: #ffffff;
      --fb-ok-soft: #e7f5ec;
      margin: 0;
      font-family: Georgia, "Iowan Old Style", serif; /* Match typography to domain */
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
        --fb-on-accent: #0b1616;
        --fb-accent-soft: #152d2c;
        --fb-warn: #f08a65;
        --fb-on-warn: #1f0d07;
        --fb-warn-soft: #331d15;
        --fb-ok: #68c98b;
        --fb-on-ok: #0b1a10;
        --fb-ok-soft: #152f20;
      }
    }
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
        <span id="read-time">11 min</span>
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
        <p>Explain real mechanism before naming the technical term.</p>
      </div>
      <div class="poe-echo" data-prediction-echo="true" data-register="plain">
        <p><strong>Your Step 1 prediction:</strong> <span id="pred-echo-text">You skipped the Step 1 prediction.</span></p>
        <p><strong>Actual mechanism:</strong> Compare your guess to the real physical cause shown above.</p>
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
          <line x1="184" y1="92" x2="256" y2="92" stroke="var(--fb-accent)" stroke-width="2" marker-end="url(#arr-accent)"/>
          <rect x="260" y="60" width="160" height="64" rx="4" fill="var(--fb-accent)" stroke="var(--fb-accent)"/>
          <text x="340" y="96" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fb-on-accent)">Effect</text>
        </svg>
      </figure>
    </section>

    <!-- RECOVERY STEP: CONDITION-FIRST WARNING + URGENCY-FIRST <= 7-STEP PROCEDURE -->
    <section class="step" data-step="5" data-step-type="content">
      <h2>Run this three-step recovery procedure when the system fails</h2>
      <div class="ste-warning" data-register="ste" data-ste-type="warning">
        <p><strong>CAUTION:</strong> Before resistance tests, discharge the capacitor below 1 V. Stored charge can damage your meter.</p>
      </div>
      <div class="ste-procedure" data-register="ste" data-ste-type="recovery">
        <ol>
          <li>Before you change any setting, measure the failing state.</li>
          <li>If the value crosses the threshold, apply the safe fallback immediately.</li>
          <li>After repair, verify the reading stays inside the target range.</li>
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
    // Sync Step 1 prediction into the later POE echo element
    const predInput = document.getElementById('pred-input');
    const predEcho = document.getElementById('pred-echo-text');
    if (predInput && predEcho) {
      predInput.addEventListener('input', () => {
        const val = predInput.value.trim();
        predEcho.textContent = val || 'You skipped the Step 1 prediction.';
      });
    }
  </script>
</body>
</html>
```

## 2. Pre-validation defect checklist

1. **Zero forward references & acronym check:** Every term, symbol, component, and slider variable appears *only after* its introducing step. Every domain acronym is expanded on first use.
2. **Dark-mode contrast check:** Zero hardcoded `#ffffff` text on `var(--fb-accent)` or `var(--fb-warn)` fills in CSS or SVG; every filled accent uses `var(--fb-on-accent)`.
3. **Arrowheads & real geometry:** Every directional flow/loop/RPC SVG defines `<defs><marker>` arrowheads matched to stroke tokens. No HTML 2x2 tables redrawn as SVG; no rectangles substituting for coils or physical parts.
4. **Closed POE prediction loop:** Step 1 prediction is echoed verbatim inside `[data-prediction-echo="true"]` on the resolution step.
5. **Urgency-first & condition-first STE:** Hazard warnings put `Before/When/If/Unless` FIRST. Emergency stabilization precedes repeat confirmation. Conditional branches carry explicit `If` guards. Headings match exact `<ol>` step counts (`<= 7` steps per ungrouped phase).
6. **SME & simulator integrity:** Every formula sign, definition, and fault mapping is accurate; default simulator readouts never give away adjacent quiz answers; slider maxima stay inside SVG viewBox bounds.
