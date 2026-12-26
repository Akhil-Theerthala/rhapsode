# Route design and delivery work (Web Adapter)

Episteme owns the **verified spine**, sources, reference model, and exports. Rhapsode owns pedagogy, practice, HTML build, and web verification. Delegate visual craft, diagrams, prose registers, and non-HTML packaging to the installed skills below, passing medium-native **Web Adapter** constraints without duplicating each skill's internal rules. Visual skills guide presentation only; the author still runs [Verification](verification.md).

| Work to do | Installed skill |
|---|---|
| Page identity, layout, typography, color, responsive behavior, interaction states, and visual craft for an HTML lesson | `frontend-design` |
| Architecture diagrams, flowcharts, state machines, concept maps, trees, dependency graphs, timelines, and charts | `diagram-design` |
| Physical or mechanical interactive models where an isometric instrument explains the mechanism | `anatomy` |
| **Written web prose** in `guide`, `spec`, and `step` registers plus deterministic linting | `lexis` |
| Static visual art, poster, or printable handout | `canvas-design` |
| PDF, Word, slide-deck, or spreadsheet delivery | `pdf`, `docx`, `pptx`, `xlsx` |
| Complex multi-component React/Tailwind artifact when a single-file HTML lesson is not the right form | `web-artifacts-builder` |

Load each skill sequentially when its phase begins, and route non-HTML output to the matching format skill.

## Apply the Web Adapter brief

Give each skill only the slice of `.lesson/<slug>/spine/spine.json` and `lesson-plan.md` it needs, paired with these Web Adapter constraints:

- **`frontend-design`:** Pass the learner (`entry_profile`), subject, reading sequence, required constructive widget states, and delivery format. Specify Web Adapter floors: single-file offline-capable HTML, `45–75 ch` reading measure (`~66 ch` ideal), `16–18 px` body type (`>= 1.5` line-height), WCAG 2.2 AA contrast (`>= 4.5:1` text, `>= 3:1` non-text), tabular figures (`font-variant-numeric: tabular-nums`) on live readouts, keyboard-visible focus (`>= 2 px` / `>= 3:1`), non-empty `@media (prefers-reduced-motion: reduce)` rules, `data-widget="<id>"` containers with real interactive state/output (`role="status"` / `aria-live` or `<output>`) plus `<noscript>`/`data-fallback` static fallbacks, `<script id="rhapsode-model">` exposing `window.RhapsodeModel`, and static `<details>` disclosures. Let `frontend-design` choose palette, typography, layout system, and visual identity.
- **`diagram-design`:** Pass the concept IDs, exact states or relationships to compare, and mandatory symbol labels from `spine.json`. Request Web Adapter dials: inline SVG (`doc-inline` `960x600` or `doc-wide` `1280x720`), `balanced` (`<= 12` nodes) or `simplified` (`<= 7` nodes) detail, `0.8–1.2 px` strokes, direct labels over detached legends, `overflow-x: auto` + `tabindex="0"` wrapper with `@media print` release, and full `<title>`/`<desc>`/`aria-labelledby` accessibility, overriding palette tokens to match the lesson theme.
- **`anatomy`:** Pass the physical mechanism or analogy, moving parts, and the pure model equations from Stage 3. Keep the interactive `plateHtml`/`IsoFigure` card framing (title, hint, live readout, caption), pointer + keyboard controls, `prefers-reduced-motion` pause, and `320–390 px` mobile legibility.
- **`lexis`:** Pass which blocks take `guide` register (`data-register="guide"`) versus `spec` / `step` registers (`data-register="spec"` or `"step"`), plus the learner goal, `entry_profile`, `depth`, relevant terms, and factual constraints. Do not request the `spoken` register or load `akroasis` for HTML prose.
- **`canvas-design` / format skills:** Pass the verified visual idea, essential labels, and `exports.json` values needed for static output.

## Optional `spine.json::visualHandoff` for companion videos

Once `frontend-design`, `diagram-design`, and `anatomy` settle the lesson's palette, typography, and core visual metaphors, optionally ask **Episteme** to record semantic design intent under top-level `"visualHandoff"` in `.lesson/<slug>/spine/spine.json` so a downstream `mimesis` video keeps consistent metaphors and color roles while recalibrating luminance to `>= 7:1` and `>= 2.5 px` strokes for 16:9 YUV 4:2:0 video. Do not edit `spine.json` directly. The shape is:

```json
{
  "visualHandoff": {
    "theme": "dark",
    "palette": { "canvas": "#11161D", "ink": "#F4F1EA", "accent": "#F59E0B", "accent2": "#8A94A3" },
    "typography": { "display": "Plus Jakarta Sans", "body": "Inter", "mono": "IBM Plex Mono" },
    "symbolRoles": { "n": "ink", "lo": "accent2", "hi": "accent2", "mid": "accent" },
    "metaphors": [
      {
        "id": "window",
        "conceptIds": ["K02", "K03"],
        "kind": "diagram",
        "analogy": "Row of sixteen face-down sorted cards narrowed by an active bracket",
        "visualToken": "anchor-window",
        "preserveAcrossMedia": true
      }
    ]
  }
}
```

Store only semantic roles, font family names, symbol-to-role bindings (keys must exist in `spine.symbols`), and metaphor IDs (`conceptIds` must exist in `spine.concepts`)—keep CSS rules, pixel sizes, and layout coordinates inside the HTML build.

## Ownership boundaries

- Follow each installed skill for visual decisions instead of writing custom CSS, SVG, or layout rules here.
- Specify *which* conceptual states and comparisons a display must make visible; let the design skill design the visual form.
- Keep the lesson faithful to the **verified spine**: whenever a visual change alters what a figure or control shows, request the spine or export change from Episteme and update prose together.
- If a named skill is missing, state the gap. For a required skill such as `episteme` or `lexis`, stop and ask the user to install it. For an optional design skill, use a clean accessible fallback and mark the gap in the delivery note.
