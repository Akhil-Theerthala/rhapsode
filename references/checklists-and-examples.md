# Anti-anchoring Distill-style navigable HTML v5 skeleton and Stage 7 checklist

## 1. Placeholder-token standalone HTML skeleton

Replace EVERY `#PICK_DOMAIN_*` placeholder below with the WCAG-verified light and dark hex tokens matching your discipline's row in [visual-and-html.md](visual-and-html.md) Section 3. Never leave placeholder tokens in the final file.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Concrete Domain Lesson Title</title>
  <style>
    body {
      /* Replace with your discipline row in references/visual-and-html.md */
      --fb-bg: #PICK_DOMAIN_BG_LIGHT;
      --fb-surface: #ffffff;
      --fb-surface-alt: #f3f4f6;
      --fb-fg: #PICK_DOMAIN_FG_LIGHT;
      --fb-muted: #4b5563;
      --fb-border: #d5dae0;
      --fb-accent: #PICK_DOMAIN_ACCENT_LIGHT;
      --fb-on-accent: #ffffff;
      --fb-warn: #PICK_DOMAIN_WARN_LIGHT;
      --fb-on-warn: #ffffff;
      --fb-ok: #PICK_DOMAIN_OK_LIGHT;
      --fb-on-ok: #ffffff;
      margin: 0;
      font-family: /* Choose discipline-matched serif/sans/mono pairing */;
      font-size: 16px;
      line-height: 1.65;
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
        --fb-on-accent: #PICK_DOMAIN_ON_ACCENT_DARK;
        --fb-warn: #PICK_DOMAIN_WARN_DARK;
        --fb-on-warn: #PICK_DOMAIN_ON_WARN_DARK;
        --fb-ok: #PICK_DOMAIN_OK_DARK;
        --fb-on-ok: #PICK_DOMAIN_ON_OK_DARK;
      }
    }
    html { scroll-behavior: smooth; }
    .toc-bar {
      position: sticky; top: 0; z-index: 20;
      background: var(--background, var(--fb-bg));
      border-bottom: 1px solid var(--fb-border);
      padding: 10px 18px;
      display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center;
    }
    .toc-bar a { color: var(--fb-muted); text-decoration: none; font-size: 14px; font-weight: 600; }
    .toc-bar a:hover, .toc-bar a.active { color: var(--fb-accent); }
    .lesson-article { max-width: 780px; margin: 0 auto; padding: 28px 20px 64px; }
    section { padding: 28px 0; border-top: 1px solid var(--fb-border); }
    section:first-of-type { border-top: none; padding-top: 0; }
    .bridge-card {
      background: var(--fb-surface);
      border-left: 4px solid var(--fb-ok);
      border-top: 1px solid var(--fb-border);
      border-right: 1px solid var(--fb-border);
      border-bottom: 1px solid var(--fb-border);
      padding: 14px 18px; margin: 18px 0;
    }
    .eq-token-accent { color: var(--fb-accent); font-weight: 700; }
    .eq-token-ok { color: var(--fb-ok); font-weight: 700; }
    .eq-token-warn { color: var(--fb-warn); font-weight: 700; }
  </style>
</head>
<body data-depth="medium">
  <nav class="toc-bar" aria-label="Lesson sections">
    <a href="#problem">1. The problem</a>
    <a href="#prereq">2. Prerequisite bridge</a>
    <a href="#mechanism">3. Core mechanism</a>
    <a href="#practice">4. Protocol &amp; checks</a>
  </nav>

  <main class="lesson-article">
    <header>
      <div class="meta-row">
        <span>Depth: Medium</span>
        <span id="read-time">12 min read</span>
      </div>
      <h1>Point-stating headline that demystifies the core problem</h1>
    </header>

    <!-- SECTION 1: DEMYSTIFY THE PROBLEM STATEMENT BEFORE ANY FORMALISM -->
    <section id="problem">
      <div data-register="plain">
        <p>Explain what the actual problem is and why the naive approach breaks. Expand acronyms on first use.</p>
      </div>
      <div class="checkpoint" data-quiz="prediction">
        <p>Predict before reading Section 3: [unspoiled core-concept prediction].</p>
        <textarea id="pred-input" placeholder="Write one short sentence..."></textarea>
      </div>
    </section>

    <!-- SECTION 2: BOUNDED PREREQUISITE GAP BRIDGE (MEDIUM/HIGH DEPTH) -->
    <section id="prereq">
      <h2>Point-stating heading for the missing prerequisite bridge</h2>
      <div class="bridge-card" data-block="prereq-bridge" data-bridge-unlocks="Target Formula or Module Name" data-register="plain">
        <p><strong>Unlocks:</strong> [Exact symbol, equation, or architecture component in the target source].</p>
        <p>Explain only the exact upstream mechanism needed here on a small concrete example.</p>
      </div>
      <div data-register="ste" data-ste-type="definition">
        <p><strong>Formal term:</strong> Concise active-voice definition in <= 25 words.</p>
      </div>
    </section>

    <!-- SECTION 3: CORE MECHANISM, DESIGN RATIONALE, WORKED EXAMPLE & VERIFIED SVG -->
    <section id="mechanism">
      <h2>Point-stating causal heading explaining why this element exists</h2>
      <div class="poe-echo" data-prediction-echo="true" data-register="plain">
        <p><strong>Your prediction:</strong> <span id="pred-echo-text">You skipped the opening prediction.</span></p>
        <p><strong>Actual mechanism:</strong> Compare your prediction with the real cause below.</p>
      </div>
      <div data-register="plain">
        <p>Explain the real cause and state what breaks if this component is removed.</p>
      </div>
      <div data-block="worked-example" data-register="plain">
        <p>Trace exact numbers or nodes step by step, exercising the displayed equation.</p>
      </div>
      <figure>
        <svg viewBox="0 0 640 200" role="img" aria-labelledby="fig1-t fig1-d">
          <title id="fig1-t">Descriptive diagram title</title>
          <desc id="fig1-d">Describes only the exact components drawn in this figure.</desc>
          <defs>
            <marker id="arr-accent" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--fb-accent)"/>
            </marker>
          </defs>
          <rect x="24" y="60" width="160" height="64" rx="4" fill="var(--fb-surface)" stroke="var(--fb-border)"/>
          <text x="104" y="96" text-anchor="middle" font-size="14" fill="var(--fb-fg)">Input State</text>
          <line x1="184" y1="92" x2="258" y2="92" stroke="var(--fb-accent)" stroke-width="2" marker-end="url(#arr-accent)"/>
          <rect x="260" y="60" width="160" height="64" rx="4" fill="var(--fb-accent)"/>
          <text x="340" y="96" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fb-on-accent)">Transformed State</text>
        </svg>
      </figure>
      <!-- Haladyna-balanced 4-option MC: rotate keys across a, b, c, d across the lesson -->
      <div class="checkpoint" data-quiz="mc">
        <p>Apply the mechanism to a fresh transfer scenario:</p>
        <button type="button" data-option="a" data-correct="false" data-feedback="Incorrect. State the exact causal error in <= 25 words.">Balanced distractor A</button>
        <button type="button" data-option="b" data-correct="false" data-feedback="Incorrect. State the exact causal error in <= 25 words.">Balanced distractor B</button>
        <button type="button" data-option="c" data-correct="true" data-feedback="Correct. State why this satisfies the causal rule in <= 25 words.">Balanced correct answer C</button>
        <button type="button" data-option="d" data-correct="false" data-feedback="Incorrect. State the exact causal error in <= 25 words.">Balanced distractor D</button>
        <div class="feedback-box" data-register="ste" data-ste-type="feedback" aria-live="polite"></div>
      </div>
      <div class="checkpoint" data-quiz="recall">
        <p>In one or two sentences, explain why this component is required:</p>
        <textarea id="recall-1" placeholder="Type your explanation first..."></textarea>
        <button type="button" data-reveal="recall-1-ans">Reveal model answer</button>
        <div class="feedback-box" id="recall-1-ans" data-register="ste" data-ste-type="feedback">
          <p>Concise STE model answer using only taught mechanisms (<= 25 words/sentence).</p>
        </div>
      </div>
    </section>

    <!-- SECTION 4: DIAGNOSTIC / OPERATIONAL STE CHECKLIST (MEDIUM/HIGH DEPTH) -->
    <section id="practice">
      <h2>Verify or troubleshoot the mechanism with this four-step checklist</h2>
      <div data-register="ste" data-ste-type="warning">
        <p><strong>CAUTION:</strong> Before you change live configuration, record the failing trace. Blind edits hide root causes.</p>
      </div>
      <div data-register="ste" data-ste-type="procedure">
        <ol>
          <li>Capture the baseline input state and failure symptom.</li>
          <li>If the invariant check fails, isolate the offending component.</li>
          <li>Apply the targeted fix or retry policy.</li>
          <li>After recovery, verify that the invariant holds on a fresh run.</li>
        </ol>
      </div>
    </section>
  </main>

  <script>
    (function () {
      const main = document.querySelector('main');
      const words = main ? (main.textContent || '').trim().split(/\s+/).length : 0;
      const figs = document.querySelectorAll('svg, canvas').length;
      const rt = document.getElementById('read-time');
      if (rt) rt.textContent = Math.ceil(words / 180 + 0.75 * figs) + ' min read';

      const predInput = document.getElementById('pred-input');
      const predEcho = document.getElementById('pred-echo-text');
      if (predInput && predEcho) {
        const sync = () => {
          predEcho.textContent = predInput.value.trim() || 'You skipped the opening prediction.';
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

1. **Decoupled navigable layout & depth match:** Scrollable Distill-style layout with sticky `<nav>` TOC (`>= 3` `#section` links); `data-depth="low|medium|high"` matches the requested depth; `low` stays concise and intuitive; `high` includes explicit `data-block="prereq-bridge" data-bridge-unlocks="..."` bridges with zero off-target rabbit holes.
2. **Problem demystification & design rationale:** Section 1 states what the problem actually is and why naive solutions fail; every major formula/module explains what breaks if removed; zero source leaks (`"the brief states"`, `"the source packet"`).
3. **Domain palette & WCAG >= 4.5:1:** Selected discipline palette on `body` only (never `:root`, zero placeholders, zero hardcoded `#ffffff` on accent/warn fills), matching color-coded formula tokens to SVGs.
4. **Zero forward references & acronym expansion:** Every term, symbol, and domain acronym (`LLM`, `DETR`, `NLL`, `IoU`, `AUROC`, `ECE`, `MVCC`, `SSI`, `2PL`, `SSA`, `CFG`, `IR`, etc.) expanded on first visible use.
5. **Constructive alignment, Haladyna MC balance & overt retrieval:** 4 balanced options per MC rotating keys across `a/b/c/d` on fresh transfer scenarios; `<textarea>` on every recall prompt; unspoiled POE echo on the first resolution section.
6. **Synchronized SVG geometry & atomic finite-verb STE:** Static pre-JS SVG geometry, `<marker>` arrowheads, shared `mapX`/`mapY` ticks, zero collisions/clipping, zero pixel leaks in captions; every procedural `<li>` and `WARNING`/`CAUTION` sentence `<= 20` words, atomic single action, finite verb (`Before you ...`), human-executable actions only; one defined term per `<p>` (`<= 25w`/sentence).
