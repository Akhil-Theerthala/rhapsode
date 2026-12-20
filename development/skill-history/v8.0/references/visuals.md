# Build a readable interactive article

Use inline styles, scripts, and SVG. Keep the article usable offline with local system fonts. Start with the [HTML starter](../assets/lesson.html) for new pages. Its navigation, progress indicator, reading time, and checkpoint controls work with the supplied markup.

## Layout and color

Use at least four sections in a continuous article. Link every section from a sticky `<nav>` with plain labels. Keep the current link active on scroll. Limit prose to about 65–75 characters per line. Let wide tables and figures scroll inside their containers on narrow screens. Keep all text at least 12 pixels.

Adapt the typography and palette to the discipline. Use `frontend-design` for a custom page, `diagram-design` for complex flows, and `anatomy` for physical models when available. Keep companion assets inline.

Set `--fb-*` fallbacks on `body` with dark overrides in `prefers-color-scheme`. Preserve the host theme fallbacks in the starter. Pair each fill with its `--fb-on-*` text color. Check at least 4.5:1 contrast for every text and background pair in both modes.

Choose a row or verify a custom palette. Each group gives `bg`, `fg`, `accent`, `warn`, and `ok` in order. Use white text on the three light-mode fills. Use the dark background color for text on the dark-mode fills.

| Subject and type | Light | Dark |
|---|---|---|
| Machine learning: serif headings and monospace matrices | `#faf9fc #1c1926 #5b21b6 #9f1239 #155e75` | `#14121b #ece9f4 #c4b5fd #fda4af #67e8f9` |
| Mathematics: warm paper and book serif | `#fdfcf8 #181c24 #1e3a5f #991b1b #14532d` | `#11151c #e9edf2 #8ab4f8 #f58a8a #6ed695` |
| Databases: sans serif with monospace logs | `#f8f9fb #171b24 #312e81 #92400e #115e59` | `#111319 #e8ecf5 #a5b4fc #fbbf24 #5eead4` |
| Compilers: monospace headings and sans serif text | `#faf8f5 #1b1d22 #1d4e89 #9a3412 #166534` | `#12151a #e8edf4 #7cb2f4 #f59b6d #6fd896` |
| Physics: serif headings and monospace measurements | `#f9faf7 #1a201b #1b5e3c #9a3412 #1e40af` | `#111713 #e7efe9 #6ee7a8 #f69d71 #93c5fd` |
| Life sciences: humanist sans serif | `#f9fafb #182026 #881337 #9a3412 #166534` | `#12161b #e9eef2 #f48fb1 #f79b72 #72d89a` |

Use consistent colors for the same roles in prose, equations, and figures. Name each role in words so the explanation also works without color.

## Static SVG figures

Make the initial state readable before JavaScript runs. Give every SVG a `viewBox`, `role="img"`, and `aria-labelledby` pointing to unique `<title>` and `<desc>` IDs. Include at least two static `<text>` labels. Seed every path and polyline with nonempty `d` or `points`. Use Unicode and `<tspan>` for math.

For node diagrams, use at most 12 nodes. Draw these layers in order:

1. Draw the background and grid.
2. End edges at node boundaries. Match arrowhead markers to the stroke color.
3. Draw node shapes.
4. Place edge labels and their backdrops at least 8 pixels from node boxes.
5. Draw node text.

Keep text 8 pixels inside the view box and 10 pixels from other labels. Move a label and its backdrop together in a `<g transform="...">`.

## Interactive models

Expose all active parameters. Derive geometry, ticks, captions, and readouts from one state. Label quantities in domain units. For steppers, include the complete first state in the HTML and initialize the script at step one.

**Plots:** Prefer SVG below 5,000 points. Recalculate the range and tick labels for each change. Allow about 12% headroom above the active peak. Handle zero and negative ranges explicitly. Keep nonzero default peaks above 15% of the plot height.

**Canvas:** Scale the backing dimensions and drawing transform by `window.devicePixelRatio`. Keep CSS dimensions in screen pixels. Read theme colors from the computed body style. Add an accessible name and a static summary.
