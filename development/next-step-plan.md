# Next step development plan

## Concept research agent

Add a literature review or research agent whose sole job is to collect lesson material for the requested concept before Rhapsode plans the lesson.

The current Rhapsode skill audits supplied material and fills a blocking gap from reliable sources. Rhapsode does not proactively inspect current available resources for the concept before it sets scope and depth. The research agent closes that gap. The research agent returns a source packet to Rhapsode and does not write lesson prose or design.

### Responsibilities

- Accept the concept, learner context, intended use, and any supplied sources.
- Search current primary sources, papers, documentation, reference texts, and lectures.
- Record what each source teaches, assumes, omits, or contradicts.
- Mark each source's reliability, publication date, and access path.
- Recommend a bounded scope and depth for the requested goal.
- List concepts that remain unsupported and gaps that no source settles.
- Never invent citations or present a summary as primary evidence.

### Output and paths

- Write the source packet under `.rhapsode/<slug>/research/` as `sources.md` with copied or linked source notes.
- Return a short packet index to Rhapsode with paths, coverage, contradictions, and gaps.
- Add no visible folder. Final lessons stay in `lessons/`.

### Integration constraints

- Keep the existing Rhapsode six stages and Parable review loop intact.
- Keep the current lesson generation quality and design routing unchanged.
- Let Rhapsode request the research agent in Stage 1 when supplied material is insufficient or the topic needs current sources.
- Verify every cited source and record every failed search.
- Keep lessons offline and independent of external files.

### Acceptance checks

- One test lesson uses the research agent for a sparse request with supplied notes.
- Every added source appears in the source packet and the lesson plan.
- Supplied material and added sources stay separate.
- Remaining gaps appear in the lesson plan and the final delivery note.
