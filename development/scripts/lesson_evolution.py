#!/usr/bin/env python3
"""Build a rendered paragraph-level viewer for lesson content across versions."""

from __future__ import annotations

import argparse
import difflib
import html
import json
import re
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path


BLOCK_TAGS = {"h1", "h2", "h3", "h4", "p", "li", "figcaption", "caption", "dt", "dd", "blockquote", "pre", "tr", "summary"}
SKIP_TAGS = {"script", "style", "svg", "nav", "head", "noscript"}


@dataclass
class Block:
    tag: str
    section: str
    text: str


class LessonParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[Block] = []
        self.in_main = 0
        self.skip = 0
        self.block_stack: list[dict] = []
        self.section = "Header"
        self.in_head = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self.skip += 1
            return
        if tag == "main":
            self.in_main += 1
            return
        if not self.in_main or self.skip:
            return
        if tag == "section" and self.block_stack:
            # A new section has a heading even when that heading is absent.
            return
        if tag == "tr":
            self.block_stack.append({"tag": "tr", "cells": [], "cell": None})
            return
        if self.block_stack and self.block_stack[-1]["tag"] == "tr":
            if tag in ("th", "td"):
                self.block_stack[-1]["cell"] = []
            return
        if tag in BLOCK_TAGS:
            if self.block_stack:
                return
            self.block_stack.append({"tag": tag, "text": []})

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            if self.skip:
                self.skip -= 1
            return
        if tag == "main":
            if self.in_main:
                self.in_main -= 1
            return
        if not self.in_main or self.skip or not self.block_stack:
            return
        top = self.block_stack[-1]
        if top["tag"] == "tr":
            if tag in ("td", "th") and top["cell"] is not None:
                cell = re.sub(r"\s+", " ", "".join(top["cell"])).strip()
                top["cells"].append(cell)
                top["cell"] = None
            elif tag == "tr":
                self.finish_translation_row()
            return
        if tag == top["tag"]:
            self.finish_block()
            if tag == "h2":
                self.section = self.blocks[-1].text

    def handle_data(self, data: str) -> None:
        if not self.in_main or self.skip or not self.block_stack:
            return
        top = self.block_stack[-1]
        if top["tag"] == "tr":
            if top["cell"] is not None:
                top["cell"].append(data)
            return
        top["text"].append(data)

    def finish_translation_row(self) -> None:
        top = self.block_stack.pop()
        text = " | ".join(
            re.sub(r"\s+", " ", cell).strip() for cell in top["cells"]
        ).strip(" |")
        if text:
            self.blocks.append(Block("tr", self.section, text))

    def finish_block(self) -> None:
        top = self.block_stack.pop()
        text = re.sub(r"\s+", " ", "".join(top["text"])).strip()
        if text:
            self.blocks.append(Block(top["tag"], self.section, text))


def extract(path: Path) -> list[Block]:
    parser = LessonParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.blocks


def norm(block: Block) -> str:
    return re.sub(r"\s+", " ", block.text).strip().lower()


def similarity(a: Block, b: Block) -> float:
    aw = set(re.findall(r"[a-z0-9]+", a.text.lower()))
    bw = set(re.findall(r"[a-z0-9]+", b.text.lower()))
    if not aw or not bw:
        return 0.0
    word = len(aw & bw) / len(aw | bw)
    chars = difflib.SequenceMatcher(None, a.text.lower()[:700], b.text.lower()[:700], autojunk=False).ratio()
    same_tag = 0.08 if a.tag == b.tag else 0.0
    return round(0.58 * word + 0.42 * chars + same_tag, 4)


def align_old_new(old: list[Block], new: list[Block]) -> list[tuple[Block, Block] | tuple[Block, None] | tuple[None, Block]]:
    n, m = len(old), len(new)
    scores = [[0.0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            scores[i][j] = similarity(old[i], new[j])

    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            best = max(dp[i + 1][j], dp[i][j + 1])
            if scores[i][j] >= 0.31:
                best = max(best, scores[i][j] + dp[i + 1][j + 1])
            dp[i][j] = best

    result = []
    i = j = 0
    while i < n and j < m:
        if scores[i][j] >= 0.31 and abs(dp[i][j] - (scores[i][j] + dp[i + 1][j + 1])) < 1e-9:
            result.append((old[i], new[j]))
            i += 1
            j += 1
        elif dp[i][j] == dp[i + 1][j]:
            result.append((old[i], None))
            i += 1
        else:
            result.append((None, new[j]))
            j += 1
    while i < n:
        result.append((old[i], None))
        i += 1
    while j < m:
        result.append((None, new[j]))
        j += 1
    return result


def token_diff(a: str, b: str, side: str) -> tuple[str, str]:
    def tokens(text: str) -> list[str]:
        return re.findall(r"\S+\s*", text)
    at, bt = tokens(a), tokens(b)
    sm = difflib.SequenceMatcher(None, at, bt, autojunk=False)
    old, new = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            old.extend(html.escape(x) for x in at[i1:i2])
            new.extend(html.escape(x) for x in bt[j1:j2])
        elif tag == "delete":
            old.append('<del>' + ''.join(html.escape(x) for x in at[i1:i2]) + '</del>')
        elif tag == "insert":
            new.append('<ins>' + ''.join(html.escape(x) for x in bt[j1:j2]) + '</ins>')
        else:
            old.append('<del>' + ''.join(html.escape(x) for x in at[i1:i2]) + '</del>')
            new.append('<ins>' + ''.join(html.escape(x) for x in bt[j1:j2]) + '</ins>')
    return ("".join(old).strip(), "".join(new).strip()) if side == "both" else ("", "")


def build_pair(old_blocks: list[Block], new_blocks: list[Block]) -> dict:
    entries = []
    counts = {"changed": 0, "added": 0, "removed": 0, "unchanged": 0}
    for a, b in align_old_new(old_blocks, new_blocks):
        if a is not None and b is not None:
            if norm(a) == norm(b):
                counts["unchanged"] += 1
                entries.append({
                    "type": "unchanged", "section": b.section, "tag": b.tag,
                    "oldHtml": html.escape(a.text), "newHtml": html.escape(b.text),
                })
            else:
                counts["changed"] += 1
                old_html, new_html = token_diff(a.text, b.text, "both")
                entries.append({
                    "type": "changed", "section": b.section, "tag": b.tag,
                    "oldHtml": old_html, "newHtml": new_html,
                    "oldText": a.text, "newText": b.text,
                })
        elif a is not None:
            counts["removed"] += 1
            entries.append({
                "type": "removed", "section": a.section, "tag": a.tag,
                "oldHtml": html.escape(a.text), "newHtml": "",
                "oldText": a.text,
            })
        else:
            counts["added"] += 1
            entries.append({
                "type": "added", "section": b.section, "tag": b.tag,
                "oldHtml": "", "newHtml": html.escape(b.text),
                "newText": b.text,
            })
    return {"counts": counts, "entries": entries}


VIEWER_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lesson content evolution</title>
<style>
:root { color-scheme: light dark; font-family: ui-sans-serif, system-ui, sans-serif; }
body { margin: 0; line-height: 1.55; background: #f5f4f0; color: #20201d; }
@media (prefers-color-scheme: dark) { body { background: #171815; color: #efede4; } }
header { padding: 1.6rem clamp(1rem, 4vw, 3rem) 1rem; background: #26273a; color: white; }
h1 { margin: 0 0 .35rem; font-size: clamp(1.55rem, 3vw, 2.2rem); }
header p { margin: .2rem 0; max-width: 75ch; color: #d9daea; }
.controls { padding: 1rem clamp(1rem, 4vw, 3rem); display: flex; flex-wrap: wrap; gap: .8rem 1.2rem; align-items: end; position: sticky; top: 0; z-index: 5; background: #f5f4f0; border-bottom: 1px solid #c9c8c0; }
@media (prefers-color-scheme: dark) { .controls { background: #171815; border-color: #3a3b34; } }
.control { display: flex; flex-direction: column; gap: .18rem; font-size: .78rem; text-transform: uppercase; letter-spacing: .04em; }
select, label.toggle { font: inherit; font-size: .95rem; padding: .42rem .65rem; border-radius: .4rem; border: 1px solid #8a8980; background: #fff; color: #20201d; }
@media (prefers-color-scheme: dark) { select { background: #24251f; color: #efede4; border-color: #838377; } label.toggle { background: #24251f; color: #efede4; border-color: #838377; } }
label.toggle { text-transform: none; letter-spacing: 0; display: flex; align-items: center; gap: .35rem; cursor: pointer; }
.stats { margin-left: auto; color: #615f56; font-size: .9rem; }
@media (prefers-color-scheme: dark) { .stats { color: #b8b6ab; } }
main { padding: 1.2rem clamp(1rem, 4vw, 3rem) 4rem; }
.notes { background: #fff; border-left: .3rem solid #6567a8; padding: .8rem 1rem; margin-bottom: 1.1rem; max-width: 95ch; }
@media (prefers-color-scheme: dark) { .notes { background: #22231d; border-color: #a9aaf5; } }
.notes p { margin: .15rem 0; }
.change { background: #fff; border: 1px solid #d4d2c7; border-radius: .5rem; margin: 0 0 .85rem; overflow: hidden; }
@media (prefers-color-scheme: dark) { .change { background: #22231d; border-color: #414237; } }
.change > summary { cursor: pointer; padding: .65rem .85rem; font-weight: 650; list-style-position: inside; }
.change[data-type="added"] > summary { border-left: .3rem solid #26734d; }
.change[data-type="changed"] > summary { border-left: .3rem solid #5f5cb5; }
.change[data-type="removed"] > summary { border-left: .3rem solid #a13a3a; }
.change[data-type="unchanged"] { opacity: .7; }
.tag { display: inline-block; padding: .05rem .45rem; margin-right: .45rem; border-radius: 99px; font-size: .75rem; text-transform: uppercase; letter-spacing: .04em; background: #dedee9; color: #242550; }
[data-type="added"] .tag { background: #d8f0df; color: #124d30; }
[data-type="removed"] .tag { background: #f6dada; color: #682020; }
[data-type="changed"] .tag { background: #e1dff5; color: #302e75; }
@media (prefers-color-scheme: dark) { .tag { background: #35364a; color: #dddfff; } [data-type="added"] .tag { background: #193b29; color: #b9f0d0; } [data-type="removed"] .tag { background: #462020; color: #ffc8c8; } [data-type="changed"] .tag { background: #35336a; color: #e1dfff; } }
.section { font-weight: 400; color: #6d6a60; font-size: .88rem; margin-left: .5rem; }
@media (prefers-color-scheme: dark) { .section { color: #b8b6ab; } }
.compare { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
.col { padding: .75rem .9rem; min-width: 0; overflow-wrap: anywhere; }
.col + .col { border-left: 1px solid #d9d7cc; }
@media (prefers-color-scheme: dark) { .col + .col { border-color: #414237; } }
.col h3 { margin: 0 0 .35rem; font-size: .76rem; text-transform: uppercase; letter-spacing: .04em; color: #69675d; font-weight: 650; }
@media (prefers-color-scheme: dark) { .col h3 { color: #b8b6ab; } }
.col p, .col div, .col li { margin: 0; }
.col pre { margin: 0; white-space: pre-wrap; font-family: ui-monospace, monospace; font-size: .88rem; }
del { background: #f9d1d1; color: #671b1b; text-decoration: line-through; padding: 0 .08em; }
ins { background: #ccf0d7; color: #0d4c2a; text-decoration: none; padding: 0 .08em; }
@media (prefers-color-scheme: dark) { del { background: #5c2525; color: #ffd0d0; } ins { background: #1d4a32; color: #c2f3d7; } }
.empty { color: #88867d; font-style: italic; }
.links { display: flex; gap: .7rem; flex-wrap: wrap; margin-top: .7rem; font-size: .88rem; }
.links a { color: inherit; }
.flags { display: flex; gap: .5rem; flex-wrap: wrap; align-items: center; }
@media (max-width: 760px) { .compare { grid-template-columns: 1fr; } .col + .col { border-left: 0; border-top: 1px solid #d9d7cc; } }
</style>
</head>
<body>
<header>
  <h1>Lesson content evolution</h1>
  <p>Compare the rendered teaching text between two versions. Green marks added wording, red marks removed wording, and unchanged blocks stay hidden by default.</p>
  <p class="links" id="render-links"></p>
</header>
<section class="controls" aria-label="Comparison controls">
  <label class="control">Task <select id="task"></select></label>
  <label class="control">From <select id="from"></select></label>
  <label class="control">To <select id="to"></select></label>
  <label class="toggle"><input type="checkbox" id="all"> Show unchanged blocks</label>
  <span class="stats" id="stats"></span>
</section>
<main id="content"></main>
<script>
const DATA = __DATA__;
const taskSelect = document.querySelector('#task');
const fromSelect = document.querySelector('#from');
const toSelect = document.querySelector('#to');
const allBox = document.querySelector('#all');
for (const task of DATA.tasks) taskSelect.add(new Option(task.title, task.id));
function selectedTask() { return DATA.tasks.find(t => t.id === taskSelect.value); }
function versions(task) { return task.versions.map(v => v.label); }
function resetOptions(task) {
  const labels = versions(task);
  fromSelect.replaceChildren(...labels.map(x => new Option(x, x)));
  toSelect.replaceChildren(...labels.map(x => new Option(x, x)));
  fromSelect.value = labels[Math.max(0, labels.length - 2)];
  toSelect.value = labels[labels.length - 1];
  document.querySelector('#render-links').replaceChildren();
  for (const v of task.versions) {
    const a = document.createElement('a');
    a.href = v.lessonUrl; a.target = '_blank'; a.rel = 'noopener';
    a.textContent = `Open ${v.label} lesson in a new tab`;
    document.querySelector('#render-links').append(a);
  }
}
function pairFor(task, a, b) { return task.pairs.find(p => p.from === a && p.to === b) || null; }
function render() {
  const task = selectedTask();
  const pair = pairFor(task, fromSelect.value, toSelect.value);
  const box = document.querySelector('#content');
  if (!pair) {
    box.innerHTML = '<div class="notes"><p>Choose two different versions to inspect paragraph-level changes.</p></div>';
    document.querySelector('#stats').textContent = '';
    return;
  }
  const notes = pair.notes && pair.notes.length ? `<div class="notes"><p><strong>What changed between these versions</strong></p>${pair.notes.map(n => `<p>${escapeHtml(n)}</p>`).join('')}</div>` : '';
  const shown = pair.entries.filter(e => e.type !== 'unchanged' || allBox.checked);
  document.querySelector('#stats').textContent = `${pair.counts.changed} changed · ${pair.counts.added} added · ${pair.counts.removed} removed · ${pair.counts.unchanged} unchanged`;
  box.innerHTML = notes + (shown.length ? shown.map(e => card(e, pair)).join('') : '<div class="notes"><p>No differences in the extracted teaching blocks between these versions.</p></div>');
}
function escapeHtml(s) { return s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function card(e, pair) {
  const label = e.type === 'updated' ? 'changed' : e.type;
  const col = (title, val) => `<div class="col"><h3>${title}</h3>${val || '<p class="empty">No matching block</p>'}</div>`;
  return `<details class="change" data-type="${e.type}" ${e.type === 'unchanged' ? '' : 'open'}>
    <summary><span class="tag">${label}</span><span>${escapeHtml(e.tag)}</span><span class="section">${escapeHtml(e.section || '')}</span></summary>
    <div class="compare">${col(pair.from, e.oldHtml)}${col(pair.to, e.newHtml)}</div>
  </details>`;
}
taskSelect.addEventListener('change', () => { resetOptions(selectedTask()); render(); });
fromSelect.addEventListener('change', render);
toSelect.addEventListener('change', render);
allBox.addEventListener('change', render);
resetOptions(selectedTask());
render();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="JSON manifest of tasks and lesson versions")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    tasks = []
    for task in manifest["tasks"]:
        extracted = []
        versions = []
        for version in task["versions"]:
            path = Path(version["lesson"])
            blocks = extract(path)
            extracted.append(blocks)
            versions.append({**version, "lessonUrl": version.get("url", path.resolve().as_uri())})
        pairs = []
        for i in range(len(versions) - 1):
            pair = build_pair(extracted[i], extracted[i + 1])
            pair.update({
                "from": versions[i]["label"], "to": versions[i + 1]["label"],
                "notes": versions[i + 1].get("changeNotes", []),
            })
            pairs.append(pair)
        tasks.append({"id": task["id"], "title": task["title"], "versions": versions, "pairs": pairs})
    data = {"tasks": tasks}
    output = VIEWER_TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")
    print(f"Wrote {args.output} ({args.output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
