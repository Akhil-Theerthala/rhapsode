# Visual craft, companion skill routing, and standalone HTML contract

## 1. Companion skill routing

Delegate visual and layout decisions to specialized skills instead of falling back to generic templates:

| Visual or delivery task | Companion skill | When and how to use it |
|---|---|---|
| Page identity, typography, palette, responsive layout | `frontend-design` | Choose one domain-authentic palette and typographic pairing per subject (e.g., clinical crisp slate+teal for medicine, bench-instrument warm ink+copper for electronics, ledger-paper navy+ochre for finance). Reject generic AI defaults. |
| Causal flowcharts, feedback loops, state transitions, architectures, data flows | `diagram-design` | Use orthogonal connectors only (no slanted diagonals between boxes), <= 9 nodes per diagram, 1 to 2 focal accent colors, labels directly on elements, accessible `<title>` and `<desc>`. |
| Physical mechanisms, gauges, switches, interactive mechanical/electronic instruments | `anatomy` | When a tangible physical object *is* the mechanism and the user wants a rich interactive isometric build. |
| Static visual art poster or printable conceptual handout (`.png` / `.pdf`) | `canvas-design` | Only when the user asks for a static visual poster, cheat-sheet artwork, or printable PDF artifact. |
| Antigravity inline widget (<= 450px) or side-pane HTML artifact | `generative_ui` | Follow host semantic tokens (`var(--background, var(--fb-bg))`, `var(--foreground, var(--fb-fg))`), never declare color fallbacks on `:root`, keep inline widgets compact without nested scroll boxes. |

## 2. Reject AI-template HTML defaults (from `frontend-design`)

Do NOT ship the generic AI lesson card template across every topic:

- **Avoid** tracked-out ALL-CAPS eyebrow pills (`STEP 2 · FOUNDATIONS`) above every heading.
- **Avoid** middle-dot metadata strings (`A · B · C`) and `← Back` / `Continue →` arrow suffixes on buttons. Use plain action labels (`Back`, `Continue`, `Finish`).
- **Avoid** wrapping every paragraph and widget in identical `rounded-xl` cards with soft drop shadows. Use clean borders, hairline dividers, purposeful typography, and distinct visual styling for **Plain narrative** vs. **STE specification / procedure** blocks (for example, a crisp left-ruled spec sheet or structured ledger border for STE blocks).
- **Avoid** hardcoded light-only hex colors inside inline `<svg>` elements (`fill="#18202c"`, `fill="#e8f0fe"`). Always reference CSS custom properties (`var(--fb-fg)`, `var(--fb-surface)`, `var(--fb-accent)`, `var(--fb-accent-soft)`) so light and dark modes stay legible.

## 3. Standalone HTML technical contract (verified by `scripts/validate_lesson.py`)

Every standalone `.html` lesson MUST satisfy every item below:

1. **Zero external dependencies:** Inline `<style>`, inline `<svg>`, and inline `<script>` only. Zero external URLs, Google Fonts links, CDN scripts, or external images. (The SVG XML namespace `http://www.w3.org/2000/svg` is allowed.)
2. **Host-safe light and dark theming:**
   - Define private `--fb-*` fallback variables on `body` (NEVER on `:root`!).
   - Override `--fb-*` inside `@media (prefers-color-scheme: dark) { body { ... } }`.
   - Read host tokens with fallbacks: `background: var(--background, var(--fb-bg)); color: var(--foreground, var(--fb-fg));`.
3. **Readable type and fluid layout:**
   - Keep ALL text — body, captions, tables, badges, and SVG `<text>` — at **`12px` or larger** (body 16px, line-height 1.55 to 1.65).
   - Fluid reading column `max-width: 720px` (or up to `760px`), centered, mobile-safe at 360px.
   - Wrap wide SVGs and tables in `overflow-x: auto`.
4. **One step at a time:**
   - Mark each step container with `data-step="1"`, `data-step="2"`, ..., and `data-step-type="intro|content|summary"`.
   - Show visible step position (`Step X of Y`), formula-based reading time estimate (`ceil(words / 160 + 0.75 * figures + 0.75 * mc + 1.5 * recall)`), progress bar, and `Back` / `Continue` buttons.
   - Include a completion indicator (`data-complete="true"`) on the Summary step.
5. **Static-first accessible SVGs:**
   - Every diagram `<svg>` MUST include `viewBox`, `role="img"`, `aria-labelledby="<id>-title <id>-desc"`, `<title id="<id>-title">`, and `<desc id="<id>-desc">`.
   - Every `<svg>` MUST contain real static geometry and at least 2 `<text>` labels (`font-size >= 12`) in the initial HTML markup — never ship an empty `<svg><g id="layer"></g></svg>` that renders blank if JavaScript does not run! Interactive sliders may update or enhance the static initial SVG.
   - Keep each diagram within <= 9 core nodes and <= 24 primitive shapes. Use orthogonal right-angle connectors (`<line>` / `<polyline>` / `<path>` with horizontal and vertical segments) for box/flow diagrams.
6. **Explicit semantic markup for dual registers and checks:**
   - Narrative prose: `data-register="plain"`
   - Worked examples: `data-block="worked-example"` (narrative framing in `plain`, exact definitions/rules in `ste`)
   - Procedures and recovery scripts: `data-register="ste" data-ste-type="procedure"` or `data-ste-type="recovery"` using `<ol><li>...</li></ol>`
   - Formal definitions: `data-register="ste" data-ste-type="definition"`
   - Warnings / cautions: `data-register="ste" data-ste-type="warning"`
   - Multiple-choice checks: container `data-quiz="mc"`, options `data-option="a"` + `data-correct="true|false"` + `data-feedback="..."` (written in STE, <= 25 words/sentence), feedback box `data-register="ste" data-ste-type="feedback"`.
   - Recall / prediction checks: container `data-quiz="recall"` or `data-quiz="prediction"` with `<textarea>` and revealable model answer wrapped in `data-register="ste" data-ste-type="feedback"`.
