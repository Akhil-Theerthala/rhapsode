# Visual craft, companion skill routing, domain palettes, SVG geometry, and linked HTML fidelity

## 1. Companion skill routing

Delegate visual, typographic, and diagram craft to specialized skills instead of defaulting to one generic card layout:

| Visual or delivery task | Companion skill | When and how to use it |
|---|---|---|
| Page identity, typography, palette, responsive layout | `frontend-design` | Select a discipline-authentic typographic voice and palette from Section 2 (or read `frontend-design` if available). Never clone one stock palette across unrelated subjects. |
| Causal flowcharts, feedback loops, state machines, architectures | `diagram-design` | Orthogonal connectors only, `<defs><marker>` arrowheads matched to stroke tokens, <= 9 nodes per diagram, 1 to 2 focal accents, 4px spacing grid, accessible `<title>` + `<desc>`. |
| Physical/mechanical instruments, gauges, interactive stateful machines | `anatomy` | When an isometric interactive physical model explains the mechanism better than a 2D schematic. |
| Static visual art poster or printable conceptual handout (`.png` / `.pdf`) | `canvas-design` | When the user requests a static poster, visual summary art, or printable PDF artifact. |
| Antigravity inline widget (<= 450px) or host-integrated HTML artifact | `generative_ui` | Read host semantic tokens (`var(--background, var(--fb-bg))`, `var(--foreground, var(--fb-fg))`), declare `--fb-*` fallbacks on `body` only (never `:root`). |

## 2. Anti-Anchoring 6-Domain WCAG-Verified Palette & Typography Matrix

**Anti-anchoring rule:** Pick the row matching your lesson's discipline (or build an equally verified discipline palette). Do NOT default to one stock palette across unrelated subjects. Every palette below is programmatically verified at **>= 6.7:1 WCAG AAA/AA contrast** across ALL light and dark pairs (`bg/fg`, `accent/on-accent`, `warn/on-warn`, `ok/on-ok`, and colored text on `bg`).

| Discipline & Typography Voice | Light Mode Tokens (`body`) | Dark Mode Tokens (`@media (prefers-color-scheme: dark)`) |
|---|---|---|
| **Electronics / Hardware**<br>Mono headers (`ui-monospace, Menlo, monospace`) + technical sans body | `--fb-bg: #faf8f5; --fb-fg: #1b1d22;`<br>`--fb-accent: #1d4e89; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9a3412; --fb-on-warn: #ffffff;`<br>`--fb-ok: #166534; --fb-on-ok: #ffffff;` | `--fb-bg: #12151a; --fb-fg: #e8edf4;`<br>`--fb-accent: #7cb2f4; --fb-on-accent: #091424;`<br>`--fb-warn: #f59b6d; --fb-on-warn: #240d04;`<br>`--fb-ok: #6fd896; --fb-on-ok: #081c10;` |
| **Medicine / Life Sciences**<br>Calm clinical humanist sans (`-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`) + crisp vitals strip | `--fb-bg: #f9fafb; --fb-fg: #182026;`<br>`--fb-accent: #881337; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9a3412; --fb-on-warn: #ffffff;`<br>`--fb-ok: #166534; --fb-on-ok: #ffffff;` | `--fb-bg: #12161b; --fb-fg: #e9eef2;`<br>`--fb-accent: #f48fb1; --fb-on-accent: #260712;`<br>`--fb-warn: #f79b72; --fb-on-warn: #230c03;`<br>`--fb-ok: #72d89a; --fb-on-ok: #071b0f;` |
| **Finance / Economics**<br>Editorial serif headings (`Georgia, "Iowan Old Style", serif`) + tabular-nums ledger rules | `--fb-bg: #fdfcf8; --fb-fg: #181c24;`<br>`--fb-accent: #1e3a5f; --fb-on-accent: #ffffff;`<br>`--fb-warn: #991b1b; --fb-on-warn: #ffffff;`<br>`--fb-ok: #14532d; --fb-on-ok: #ffffff;` | `--fb-bg: #11151c; --fb-fg: #e9edf2;`<br>`--fb-accent: #8ab4f8; --fb-on-accent: #0b1526;`<br>`--fb-warn: #f58a8a; --fb-on-warn: #290707;`<br>`--fb-ok: #6ed695; --fb-on-ok: #071c0e;` |
| **Distributed Systems / CS**<br>Clean technical sans + monospace protocol/log strips | `--fb-bg: #f8f9fb; --fb-fg: #171b24;`<br>`--fb-accent: #312e81; --fb-on-accent: #ffffff;`<br>`--fb-warn: #92400e; --fb-on-warn: #ffffff;`<br>`--fb-ok: #115e59; --fb-on-ok: #ffffff;` | `--fb-bg: #111319; --fb-fg: #e8ecf5;`<br>`--fb-accent: #a5b4fc; --fb-on-accent: #121036;`<br>`--fb-warn: #fbbf24; --fb-on-warn: #241402;`<br>`--fb-ok: #5eead4; --fb-on-ok: #071d1b;` |
| **Psychology / Statistics**<br>Academic humanist sans + crisp figure/data margins | `--fb-bg: #faf9fc; --fb-fg: #1c1926;`<br>`--fb-accent: #5b21b6; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9f1239; --fb-on-warn: #ffffff;`<br>`--fb-ok: #155e75; --fb-on-ok: #ffffff;` | `--fb-bg: #14121b; --fb-fg: #ece9f4;`<br>`--fb-accent: #c4b5fd; --fb-on-accent: #1d0c3b;`<br>`--fb-warn: #fda4af; --fb-on-warn: #2b0611;`<br>`--fb-ok: #67e8f9; --fb-on-ok: #071d24;` |
| **Materials / Physics / Earth**<br>Editorial serif headings + warm paper surface + mono specimen readouts | `--fb-bg: #f9faf7; --fb-fg: #1a201b;`<br>`--fb-accent: #1b5e3c; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9a3412; --fb-on-warn: #ffffff;`<br>`--fb-ok: #1e40af; --fb-on-ok: #ffffff;` | `--fb-bg: #111713; --fb-fg: #e7efe9;`<br>`--fb-accent: #6ee7a8; --fb-on-accent: #071f13;`<br>`--fb-warn: #f69d71; --fb-on-warn: #240d04;`<br>`--fb-ok: #93c5fd; --fb-on-ok: #0a1636;` |

**Contrast rule:** Always pair filled accents with `var(--fb-on-accent)`, `var(--fb-on-warn)`, and `var(--fb-on-ok)` in CSS and SVG. Never hardcode `#ffffff` text on `var(--fb-accent)` or `var(--fb-warn)`, and refer to curves by semantic role (`"the Signal curve"`), not a color name.

## 3. Domain-authentic SVG schematics & 5 Micro-Geometry Invariants

Draw real domain geometry—coiled inductor arcs, parallel capacitor plates, stress-concentration notches, fracture surfaces, vessel lumens, cell membranes, smooth Gaussian/S-N curves, waterfall bridges, or aligned log strips—never boxes of text or 2x2 HTML tables redrawn as SVG.

Enforce five deterministic geometry invariants on every `<svg>`:

1. **Wire, vessel & pin endpoint continuity:** Every connected segment must share exact `(x, y)` coordinates with the next terminal, wall, or junction dot (`r="3"`). Verify `<desc>` lists only components actually drawn in the SVG.
2. **Arrowhead tip clearance (`endpoint - radius`):** Every flow, loop, branch, or RPC connector MUST define `<defs><marker>` arrowheads matched to stroke tokens. Terminate arrows pointing to a circular node of radius `r` at the circle perimeter (`endpoint - r`), never inside the circle.
3. **Single coordinate transform for ticks & curves:** Whenever an SVG plots quantitative axes, compute static `<text>` axis tick `x`/`y` coordinates with the **exact same `mapX()` / `mapY()` linear equation** used to draw curves and points—never hand-space tick positions independently.
4. **Zero text-line collisions & stacked-bar occlusion:**
   - Keep static `<text>` inside `viewBox` with `>= 8 px` edge padding and `>= 10 px` clearance from sibling labels and lines; put a `<rect fill="var(--fb-surface)" opacity="0.92">` halo behind any label crossing a dashed guide line.
   - Inside **single bars**, center inverted (`--fb-on-*`) text only when `barWidth >= label.length * 8 + 16`; otherwise place the label outside in `--fb-fg`. Inside **stacked horizontal bars on the same row**, NEVER shift a narrow left bar's label horizontally right onto the adjacent bar—place it *above* or *below* the row!
5. **Monotonic causal time axes & clean learner captions:** On timelines/sequence diagrams, start every effect bar at `x_effect >= x_cause` (arrival of triggering message). **Never leak raw SVG pixel coordinates** (like `x = 410 > 404`) into `<figcaption>` or visible prose.

## 4. PhET Linked-Representation Fidelity (Interactive Simulators)

1. **Synchronize SVG geometry with text on every control state:** Clicking a button or moving a slider MUST update BOTH visual shapes (containers, cut walls, arrows, cracks, curve paths) AND numeric/text readouts.
2. **Anchor simulator math to the lesson's worked case & keep one consistent physical model:** Verify the controls reproduce the lesson's flagship case numbers exactly, and never mix an ideal `0 V` assumption on one readout with a non-ideal drop on an adjacent node of the same diagram.
3. **Delete dead or contradictory branches:** Every badge or regime shown in the simulator MUST be reachable within the slider limits and use accurate math in that regime.
4. **Full-lesson reading time from `.textContent`:** Because inactive `.step` panels use `display: none`, compute reading time by summing `.textContent` across `document.querySelectorAll('.step')` (never `document.body.innerText`).

## 5. Standalone HTML technical contract

1. **Zero external dependencies:** Inline `<style>`, inline `<svg>`, and inline `<script>` only (no external URLs, CDN fonts, or external images).
2. **Host-safe theming:** Private `--fb-*` and `--fb-on-*` variables on `body` only (never `:root`), `@media (prefers-color-scheme: dark)` overrides, and `var(--background, var(--fb-bg))` / `var(--foreground, var(--fb-fg))`.
3. **Typography & clean UI:** All text (including SVG `<text>`) `>= 12px`; container `max-width: 720px–760px`; wrap wide tables/SVGs in `overflow-x: auto`. Reject AI-template clichés (tracked ALL-CAPS eyebrow pills, `A · B · C` middle-dot headers, `←`/`→` button arrows, heavy drop-shadow SaaS cards).
4. **One step at a time:** `<section class="step" data-step="1..N" data-step-type="intro|content|summary">` (use `data-sim-step` on simulator buttons, never `data-step`), visible `Step X of Y`, reading minutes, `Back` and `Continue` buttons, `data-complete="true"` on Summary, and call `showStep(0)` on load.
5. **Closed POE prediction loop & overt recall:** Capture Step 1 `id="pred-input"` in JS and echo it verbatim inside `<div data-prediction-echo="true">` on the **first** resolution step. Put a `<textarea>` commit box inside every `[data-quiz="recall"]` above its reveal button.
6. **Semantic attributes & clean JS:** `data-register="plain"`, `data-register="ste"` with `data-ste-type="procedure|recovery|definition|warning|feedback"`, `data-block="worked-example"`, `data-quiz="mc|recall|prediction"`, `data-option="a|b|c|d"`, `data-correct`, `data-feedback`. Verify zero JS syntax errors (`node --check`).
