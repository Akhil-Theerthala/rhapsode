# Writing HTML prose

Use this reference when drafting or reviewing reader-facing HTML, semantic structure, links, tables, images, or accessibility. Lexis owns prose and the semantic markup that carries it. Rhapsode owns lesson structure, widgets, build contracts, and browser checks. Design work owns visual identity.

## Mark prose blocks

Put `data-register="guide"`, `"spec"`, or `"step"` on each semantic container or inline span that carries reader prose. Use the block's function, not the page's topic. Legacy aliases `strict`, `procedure`, and `narrative` remain accepted.

Mark interface chrome, repeated control labels, and non-prose UI text with `data-lint="ignore"`. Keep that marker off reader-facing explanations, rules, steps, warnings, and answers.

The linter checks reader-facing prose and skips `<script>`, `<style>`, `<svg>`, `<pre>`, and `<math>` content. Inline code, math, and URLs are masked during checks. Prose table cells inherit their block's register. Headings and short labels are still checked for house boilerplate. None of this makes the linter an HTML or accessibility validator.

## Structure and reading order

- Use a valid document with `<html lang="...">`, a descriptive `<title>`, and a single page `<h1>` inside the main content.
- Nest `<h2>` through `<h6>` by section depth without skipping levels. Pick levels by meaning, not font size.
- Use landmarks such as `<header>`, `<nav>`, `<main>`, and `<footer>` when they fit. Associate sections with their headings or with `aria-labelledby`.
- Keep DOM order the same as the intended reading order. Do not use CSS to reorder content so that keyboard or screen-reader users meet a different sequence.
- Give each section a heading that names its subject. Split long blocks so a reader can skim headings first.
- Use `<ol>` for ordered steps and `<ul>` for parallel items. Do not turn an argument into a list to avoid showing its connections.
- Use a `<button>` for an action and an `<a href>` for navigation. Prefer native HTML controls and keep their accessible names specific.
- Make the prose understandable without seeing the layout. Name a section or control instead of saying "above", "below", "left", or "right".

## Links

Link text must describe the destination or action in context. Write a complete sentence that still makes sense with the link text removed.

Weak:

```html
<p data-register="guide">Click <a href="#shift">here</a> for the fix above.</p>
```

Better:

```html
<p data-register="guide">See <a href="#shift">Shift by the largest logit</a> for the derivation.</p>
```

Keep link text short enough to scan and specific enough to predict the target. Avoid "click here", "read more", and bare URLs used as prose. If a link downloads a file or opens a new context, state that in the link text or nearby prose. Do not wrap whole paragraphs in links.

## Tables

Use tables for relationships among rows and columns, not for page layout.

- Add a `<caption>` that states the table's subject or comparison.
- Use `<th scope="col">` for column headers and `<th scope="row">` for row headers.
- Keep header and data cells in the same row or column as the values they describe.
- Put units in the header or with every value, and keep decimal precision consistent with the source.
- Put text meaning in cells or labels. Do not encode it only with color, weight, or an icon.
- For a wide table, keep cells readable at narrow widths. A scrolling wrapper needs keyboard access and an accessible name.

## Images, diagrams, and math

Give each informative image an `alt` text that serves its purpose in the surrounding explanation. Describe the relevant content or function, not the file type. Use `alt=""` for decorative images. If the image contains text needed to understand the prose, repeat that text in the alt or adjacent text.

Wrap a figure in `<figure>` with a `<figcaption>` when a caption helps identify it. A complex diagram needs adjacent prose or a structured description that conveys the relationships, sequence, or comparison the lesson depends on. Keep labels in diagrams consistent with the prose. Never make color the only way to distinguish states or series.

State what a chart or plot shows: its axes, units, range, and main takeaway. Provide a data table or text summary when exact values or comparisons matter. For equations, use MathML or another accessible math representation and define each symbol before use. Pair formal notation with a readable explanation or worked step when the notation carries new meaning.

Use `<code>` inline and `<pre><code>` for code blocks. Keep code as selectable text, preserve indentation, and do not rely on an image of code as the only copy. If a code sample needs a language label, put visible text beside it.

## Warnings, steps, and disclosures

Put conditions before the action they guard. A warning should name the risky condition, the consequence, and the safe action in text, not through color or an icon alone.

Use an ordered list for order-dependent procedures and an unordered list for parallel checks or alternatives. Write one action per step where the procedure allows it. Keep prerequisites, blocking warnings, and safety conditions visible before the action. Reserve `<details>` for optional help, post-attempt feedback, or material a reader can choose to open. Do not hide essential inputs, conditions, or warnings inside hover-only tooltips, placeholder text, or collapsed sections.

## Example

```html
<main>
  <article>
    <h1>Stabilize softmax</h1>
    <p data-register="guide">
      In binary64 arithmetic, exponentiating a logit above about 709.783 overflows.
      Shifting first keeps every exponent at most zero.
    </p>

    <section aria-labelledby="shift">
      <h2 id="shift">Shift by the largest logit</h2>
      <ol data-register="step">
        <li>Confirm that every logit is finite.</li>
        <li>Subtract the largest logit from every entry.</li>
        <li>Exponentiate each entry, sum the results, and divide by that sum.</li>
      </ol>
      <p data-register="spec">
        For finite logits, the shift cancels in the ratio and leaves the exact softmax unchanged.
      </p>
    </section>

    <section aria-labelledby="comparison">
      <h2 id="comparison">Compare overflow behavior</h2>
      <table data-register="spec">
        <caption>Binary64 output for the input [800, 799]</caption>
        <thead>
          <tr><th scope="col">Method</th><th scope="col">Shifted logits</th><th scope="col">Output</th></tr>
        </thead>
        <tbody>
          <tr><th scope="row">Direct exponentiation</th><td>None</td><td><code>NaN</code></td></tr>
          <tr><th scope="row">Maximum shift</th><td>[0, -1]</td><td>About [0.731, 0.269]</td></tr>
        </tbody>
      </table>
    </section>
  </article>
</main>
```

## Review

Lint reader prose with `python3 <lexis-dir>/scripts/lint_style.py lesson.html --pedantic`. Semantic checks for heading order, vague link text, directional wording, and table headers are advisory. Review each advisory in context.

Then read the page from top to bottom and check what lint cannot judge:

- Every prose block carries the right `data-register`, and chrome is the only ignored material.
- Headings describe the content beneath them, and their outline matches the reading order.
- Each link predicts its target with its surrounding sentence.
- Tables have useful captions and headers that match their cells.
- Alt text and diagram descriptions convey the same point as the visible content.
- Conditions and warnings appear before the action, including without JavaScript or CSS.

Linter checks and semantic heuristics do not establish WCAG conformance. Browser, keyboard, contrast, zoom, and screen-reader verification belong to the host lesson's verification gates. For factual, model, or learner-setting errors, report the evidence to the owner instead of fixing them silently in HTML.

## Sources

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) defines success criteria for web content accessibility, including structure, alternatives, and adaptable presentation.
- [W3C COGA](https://www.w3.org/TR/coga-usable/) gives advisory guidance for clear content and predictable navigation, not a conformance specification.
- [Google developer style: accessibility](https://developers.google.com/style/accessibility) gives practical house guidance for headings, links, tables, alt text, and directional wording.
