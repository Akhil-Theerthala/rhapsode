# Visual craft, companion skill routing, dark-mode contrast, and standalone HTML contract

## 1. Companion skill routing

Delegate visual and layout craft to specialized skills instead of defaulting to a single generic card template:

| Visual or delivery task | Companion skill | When and how to use it |
|---|---|---|
| Page identity, typography, palette, responsive layout | `frontend-design` | Choose a domain-authentic typographic voice and palette per subject: editorial serif + crisp ledger rules for finance; clean technical mono headers + warm bench-paper grid for electronics; calm clinical humanist sans + high-legibility vitals strips for medicine; structured terminal-clean grid for distributed systems. |
| Causal flowcharts, feedback loops, state machines, architectures | `diagram-design` | Orthogonal connectors only (no diagonal lines between boxes), `<defs><marker>` arrowheads matched to stroke tokens, <= 9 nodes per diagram, 1 to 2 focal accents, 4px spacing grid, accessible `<title>` + `<desc>`. |
| Physical/mechanical instruments, gauges, interactive stateful machines | `anatomy` | When an isometric interactive physical model explains the mechanism better than a 2D schematic. |
| Static visual art poster or printable conceptual handout (`.png` / `.pdf`) | `canvas-design` | When the user specifically requests a static poster, visual summary art, or printable PDF artifact. |
| Antigravity inline widget (<= 450px) or host-integrated HTML artifact | `generative_ui` | Read host semantic tokens (`var(--background, var(--fb-bg))`, `var(--foreground, var(--fb-fg))`), declare `--fb-*` fallbacks on `body` only (never `:root`). |

## 2. WCAG 2.2 dark-mode contrast contract (Zero White-on-Bright-Accent Bugs)

In dark mode, accent colors (`--fb-accent`, `--fb-warn`, `--fb-ok`, `--fb-teal`) lighten so they remain readable against dark backgrounds. If any button, badge, or SVG box hardcodes `color: #ffffff` or `fill="#ffffff"` on top of `var(--fb-accent)`, dark-mode contrast collapses to ~2:1 and fails WCAG 1.4.3.

**Mandatory token pairing on `body`:**

```css
body {
  --fb-accent: #0f5f5c;
  --fb-on-accent: #ffffff;   /* High contrast (>7:1) on deep light-mode accent */
  --fb-warn: #a63d17;
  --fb-on-warn: #ffffff;
  --fb-ok: #1b6b3a;
  --fb-on-ok: #ffffff;
}
@media (prefers-color-scheme: dark) {
  body {
    --fb-accent: #4cc2bc;
    --fb-on-accent: #0b1616; /* Dark ink (>9:1) on bright dark-mode accent! */
    --fb-warn: #f08a65;
    --fb-on-warn: #1f0d07;
    --fb-ok: #68c98b;
    --fb-on-ok: #0b1a10;
  }
}
```

Use `color: var(--fb-on-accent)` on primary buttons/selected pills and `fill="var(--fb-on-accent)"` on SVG text inside solid accent shapes. Never hardcode `#ffffff` or `#fff` on accent/warn/ok fills.

## 3. Domain-authentic SVG schematics and directional arrowheads

1. **Draw real domain geometry, not boxes of text:**
   - Electronics: draw a coiled inductor path (`M... a9,9 0 0,1 18,0 ...`), capacitor parallel plates, diode triangle+bar, and switch blade — never a `<rect>` labeled `Inductor`.
   - Physiology/Biology: draw lumen/vessel constrictions, cell membranes with embedded channel gates, and organ cascades — never 6 identical text boxes.
   - Psychology/Statistics: draw smooth Gaussian curves, shaded tails, ROC plots — never redraw a 2x2 HTML table as an SVG! Use a real `<table>` for matrices.
   - Finance/Systems: draw proportional waterfall bars, timelines, or aligned log-index strips where geometry encodes quantity or order.
2. **Mandatory directional `<marker>` arrowheads:** Every flow, current loop, causal branch, or RPC exchange SVG MUST define `<defs><marker id="arr-..." ...>` whose `<path>` fill matches the connector's CSS variable (`fill="var(--fb-accent)"`), and apply `marker-end="url(#arr-...)"` so direction is unambiguous.
3. **Static-first completeness & slider axis integrity:**
   - Every `<svg>` MUST carry `viewBox`, `role="img"`, `aria-labelledby`, `<title>`, `<desc>`, static paths/shapes, and at least 2 static `<text>` labels (`font-size >= 12`) in the initial HTML markup.
   - Ensure static pre-JS coordinates match initial JS state exactly (no jump on load, no offset shaded regions).
   - Ensure interactive SVG scales cover the full maximum range of every slider without clipping or overflowing labels.

## 4. Reject AI-template HTML defaults

- **Avoid** tracked-out ALL-CAPS eyebrow pills (`STEP 2 · FOUNDATIONS`) above headings.
- **Avoid** middle-dot metadata strings (`A · B · C`) and `←` / `→` arrows in `Back` / `Continue` buttons.
- **Avoid** generic drop-shadow SaaS cards everywhere; use clean 1px hairline borders, domain-matched typography, and clear visual contrast between ISO Plain narrative sections and ruled ASD-STE100 specification/procedure blocks.

## 5. Standalone HTML technical contract

1. **Zero external dependencies:** Inline `<style>`, inline `<svg>`, and inline `<script>` only (no external URLs, CDN fonts, or external images).
2. **Host-safe theming:** Private `--fb-*` and `--fb-on-*` variables on `body` only (never `:root`), `@media (prefers-color-scheme: dark)` overrides, and `var(--background, var(--fb-bg))` / `var(--foreground, var(--fb-fg))`.
3. **Typography & responsiveness:** All text (including SVG `<text>`) `>= 12px`; fluid container `max-width: 720px` (to `760px`); wrap wide tables and SVGs in `overflow-x: auto`.
4. **One step at a time:** `data-step="1..N"`, `data-step-type="intro|content|summary"`, visible `Step X of Y`, formula-based reading minutes, `Back` and `Continue` buttons, completion mark (`data-complete="true"`) on Summary.
5. **Closed POE prediction loop:** Step 1 `data-quiz="prediction"` input (`id="pred-input"`) MUST be captured in JS and rendered verbatim into a `<div data-prediction-echo="true">` comparison block on the step that reveals the answer.
6. **Semantic register & check attributes:** `data-register="plain"`, `data-register="ste"` with `data-ste-type="procedure|recovery|definition|warning|feedback"`, `data-block="worked-example"`, `data-quiz="mc|recall|prediction"`, `data-option`, `data-correct`, `data-feedback`.
7. **Zero JS syntax errors:** Verify inline script executes cleanly (validator runs `node --check` automatically).
