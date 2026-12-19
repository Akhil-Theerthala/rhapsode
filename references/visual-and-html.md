# Visual craft, Distill-style navigable layout, companion skills, palettes, and SVG geometry

## 1. Standalone Distill.pub / Ciechanowski Navigable Layout (Decoupled From Personal Wizards)

Do NOT trap learners inside a locked single-step `Back`/`Continue` wizard where `display: none` hides earlier formulas, definitions, and prerequisite bridges. Complex math, research papers, and systems design require looking back at earlier symbols while tracing later derivations.

Build a **clean, scrollable, standalone interactive HTML article**:
- **Header + Depth Badge:** Concrete title, explicit depth tag (`Low depth` / `Medium depth` / `High depth`), and estimated reading time computed from total `.textContent`.
- **Sticky Section Table of Contents (`<nav aria-label="Lesson sections">`):** Horizontal sticky bar on top (or clean sidebar on wide screens collapsing to a top strip on mobile) with direct `#section-id` anchor links to every `<section id="...">` and subtle scroll progress indicator.
- **Fluid editorial column:** Centered reading column (`max-width: 760px–820px`, line length ~65–75ch) with clean hairline breaks, wide figure/simulator containers (`overflow-x: auto` for tables/SVGs), and optional `<details>` collapsible math/refresher notes inside sections.
- **Color-coded equation anatomy (Distill / 3Blue1Brown style):** Assign consistent semantic CSS colors (`--fb-accent`, `--fb-ok`, `--fb-warn`) to matching roles across prose, displayed formula spans, and inline `<svg>` figures (for example, QK in `--fb-accent`, OV in `--fb-ok`, collision/bug in `--fb-warn`).

## 2. Companion skill routing

Delegate visual, typographic, and diagram craft to specialized skills instead of defaulting to one generic card layout:

| Visual or delivery task | Companion skill | When and how to use it |
|---|---|---|
| Page identity, typography, palette, responsive layout | `frontend-design` | Select a discipline-authentic typographic voice and palette from Section 3 (or read `frontend-design` if available). Never clone one stock palette across unrelated subjects. |
| Causal flowcharts, architecture pipelines, CFG/dominator trees, dependency graphs | `diagram-design` | Orthogonal connectors where practical, `<defs><marker>` arrowheads matched to stroke tokens, <= 12 nodes per diagram, 1–2 focal accents, accessible `<title>` + `<desc>`. |
| Physical/mechanical instruments, gauges, interactive stateful machines | `anatomy` | When an isometric interactive physical model explains the mechanism better than a 2D schematic. |
| Static visual art poster or printable conceptual handout (`.png` / `.pdf`) | `canvas-design` | When the user requests a static poster, visual summary art, or printable PDF artifact. |
| Host-integrated HTML artifact or inline widget | `generative_ui` | Read host semantic tokens (`var(--background, var(--fb-bg))`, `var(--foreground, var(--fb-fg))`), declare `--fb-*` fallbacks on `body` only (never `:root`). |

## 3. Anti-Anchoring 6-Domain WCAG-Verified Palette & Typography Matrix

**Anti-anchoring rule:** Pick the row matching your lesson's discipline (or build an equally verified discipline palette). Every palette below is programmatically verified at **>= 6.7:1 WCAG AAA/AA contrast** across ALL light and dark pairs (`bg/fg`, `accent/on-accent`, `warn/on-warn`, `ok/on-ok`, and colored text on `bg`).

| Discipline & Typography Voice | Light Mode Tokens (`body`) | Dark Mode Tokens (`@media (prefers-color-scheme: dark)`) |
|---|---|---|
| **ML / Interpretability / Circuits**<br>Editorial serif headings (`Georgia, "Iowan Old Style", serif`) + crisp sans body + mono matrix tags | `--fb-bg: #faf9fc; --fb-fg: #1c1926;`<br>`--fb-accent: #5b21b6; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9f1239; --fb-on-warn: #ffffff;`<br>`--fb-ok: #155e75; --fb-on-ok: #ffffff;` | `--fb-bg: #14121b; --fb-fg: #ece9f4;`<br>`--fb-accent: #c4b5fd; --fb-on-accent: #1d0c3b;`<br>`--fb-warn: #fda4af; --fb-on-warn: #2b0611;`<br>`--fb-ok: #67e8f9; --fb-on-ok: #071d24;` |
| **Pure Mathematics / Cryptography**<br>Warm paper + classic book serif headings + clean math sans/mono | `--fb-bg: #fdfcf8; --fb-fg: #181c24;`<br>`--fb-accent: #1e3a5f; --fb-on-accent: #ffffff;`<br>`--fb-warn: #991b1b; --fb-on-warn: #ffffff;`<br>`--fb-ok: #14532d; --fb-on-ok: #ffffff;` | `--fb-bg: #11151c; --fb-fg: #e9edf2;`<br>`--fb-accent: #8ab4f8; --fb-on-accent: #0b1526;`<br>`--fb-warn: #f58a8a; --fb-on-warn: #290707;`<br>`--fb-ok: #6ed695; --fb-on-ok: #071c0e;` |
| **Distributed Systems / Databases**<br>Clean technical sans + monospace SQL/transaction/log strips | `--fb-bg: #f8f9fb; --fb-fg: #171b24;`<br>`--fb-accent: #312e81; --fb-on-accent: #ffffff;`<br>`--fb-warn: #92400e; --fb-on-warn: #ffffff;`<br>`--fb-ok: #115e59; --fb-on-ok: #ffffff;` | `--fb-bg: #111319; --fb-fg: #e8ecf5;`<br>`--fb-accent: #a5b4fc; --fb-on-accent: #121036;`<br>`--fb-warn: #fbbf24; --fb-on-warn: #241402;`<br>`--fb-ok: #5eead4; --fb-on-ok: #071d1b;` |
| **Compilers / Systems Architecture**<br>Mono headers (`ui-monospace, Menlo, monospace`) + technical sans body | `--fb-bg: #faf8f5; --fb-fg: #1b1d22;`<br>`--fb-accent: #1d4e89; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9a3412; --fb-on-warn: #ffffff;`<br>`--fb-ok: #166534; --fb-on-ok: #ffffff;` | `--fb-bg: #12151a; --fb-fg: #e8edf4;`<br>`--fb-accent: #7cb2f4; --fb-on-accent: #091424;`<br>`--fb-warn: #f59b6d; --fb-on-warn: #240d04;`<br>`--fb-ok: #6fd896; --fb-on-ok: #081c10;` |
| **Natural Science / Materials / Physics**<br>Editorial serif headings + warm paper surface + mono specimen readouts | `--fb-bg: #f9faf7; --fb-fg: #1a201b;`<br>`--fb-accent: #1b5e3c; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9a3412; --fb-on-warn: #ffffff;`<br>`--fb-ok: #1e40af; --fb-on-ok: #ffffff;` | `--fb-bg: #111713; --fb-fg: #e7efe9;`<br>`--fb-accent: #6ee7a8; --fb-on-accent: #071f13;`<br>`--fb-warn: #f69d71; --fb-on-warn: #240d04;`<br>`--fb-ok: #93c5fd; --fb-on-ok: #0a1636;` |
| **Biology / Clinical / Life Sciences**<br>Calm humanist sans + crisp vitals/metrics strip | `--fb-bg: #f9fafb; --fb-fg: #182026;`<br>`--fb-accent: #881337; --fb-on-accent: #ffffff;`<br>`--fb-warn: #9a3412; --fb-on-warn: #ffffff;`<br>`--fb-ok: #166534; --fb-on-ok: #ffffff;` | `--fb-bg: #12161b; --fb-fg: #e9eef2;`<br>`--fb-accent: #f48fb1; --fb-on-accent: #260712;`<br>`--fb-warn: #f79b72; --fb-on-warn: #230c03;`<br>`--fb-ok: #72d89a; --fb-on-ok: #071b0f;` |

**Contrast rule:** Pair every filled accent with `var(--fb-on-accent)`, `var(--fb-on-warn)`, and `var(--fb-on-ok)` in CSS and SVG. Never hardcode `#ffffff` text on `var(--fb-accent)` or `var(--fb-warn)`, and refer to curves/paths by semantic role (`"the critical line"`), not a color name.

## 4. Static-First `<svg>` Geometry & PhET Linked-Simulation Fidelity

Every lesson MUST meet its static-first inline `<svg>` count (`>= 2` for `low`/`medium`, `>= 3` for `high`). Optional `<canvas>` widgets may supplement SVGs for high-density live plots (such as 25-zero zeta curves) if they read `getComputedStyle(document.body)` tokens dynamically for both light and dark mode.

1. **Static-first SVG completeness:** Every `<svg>` carries `viewBox`, `role="img"`, `aria-labelledby`, `<title>`, `<desc>` matching drawn elements, `<defs><marker>` arrowheads on directional edges, and `>= 2` static `<text font-size=">=12">` labels visible before JS runs.
2. **Coordinate continuity & single mapping function:** Snap connected edges to shared coordinates, stop arrows pointing to circular nodes at `endpoint - radius`, and compute static axis tick positions using the exact same `mapX()`/`mapY()` function that plots curves.
3. **Zero collisions & clean captions:** Keep static `<text>` `>= 8px` inside `viewBox` and `>= 10px` from sibling labels/lines (use `<rect fill="var(--fb-surface)" opacity="0.92">` halos when crossing dashed guides). On stacked bars, place narrow-bar labels above/below the row—never horizontally onto an adjacent bar. Never leak pixel coordinates (`x = 410 > 404`) into captions.
4. **PhET linked-representation fidelity:** Interactive controls MUST update *both* visual geometry and text readouts under one consistent mathematical/physical model, reproduce the lesson's anchor example, and omit dead/unreachable branches.

## 5. Standalone HTML Technical Contract

1. **Zero external dependencies:** Inline `<style>`, inline `<svg>`, and inline `<script>` only (no external URLs, CDN fonts, or images).
2. **Host-safe theming:** Private `--fb-*` and `--fb-on-*` variables on `body` only (never `:root`), `@media (prefers-color-scheme: dark)` overrides, and `var(--background, var(--fb-bg))` / `var(--foreground, var(--fb-fg))`.
3. **Typography & clean UI:** All text (including SVG `<text>`) `>= 12px`; zero tracked ALL-CAPS AI-template eyebrow pills or heavy SaaS drop shadows.
4. **Semantic attributes & clean JS:** `data-depth="low|medium|high"` on `<body>`, `data-block="prereq-bridge" data-bridge-unlocks="..."` on gap bridges, `data-block="worked-example"`, `data-register="plain"` / `data-register="ste"` (`data-ste-type="procedure|recovery|definition|warning|feedback"`), `data-quiz="mc|recall|prediction"`, `data-option="a|b|c|d"`, `data-correct`, `data-feedback`. Verify zero JS syntax errors (`node --check`).
