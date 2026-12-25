# Scene Planning, Visual Continuity, and Transition Design for Narrated Technical Lessons in Remotion

Labels used in these notes, checked on 24 December 2026:

- `[DOC]` means a technical fact verified in official Remotion documentation on that date.
- `[EVIDENCE]` means an empirical study, scholarly source, or primary practitioner source.
- `[JUDGMENT]` means a design recommendation synthesized here. It is not directly tested.

Scope: narrated technical lesson videos (CS, Math, and adjacent fields) built in Remotion, where the goal is one continuous visual explanation instead of a slideshow over audio.

## How should a lesson script be broken into scenes, beats, and shots, and what do beat boards, storyboards, previz, and animatics contribute?

### Takeaway

Treat the script as a chain of beats, where each beat makes one idea and one visible change. Group beats into scenes that share one visual world, list camera framings as shots inside those scenes, and test the chain first as a timed animatic and then as a greybox Remotion previz. Each planning artifact answers one question: a beat board answers what the idea looks like, a storyboard answers what is in frame, an animatic answers when it lands, and previz answers whether motion and timing work in the real medium.

### Cited Findings

- A story beat is a unit that moves a story forward or marks a turning point. Beat boards are a sequence of illustrations that capture key moments and overall look and feel. They are a visual outline, not the final edit or pacing. — [Beat Boards and Storyboards, Martin Rose, ECUAD](https://palette.ecuad.ca/mrose/content/writing-development/beat-boards-storyboards/)
- A beat board is "not necessarily exactly how the film will be edited or paced". A beat board can later be edited into a beat-board animatic. — [A+C Animation Studios glossary](https://aplusc.tv/blog/resource/glossary-of-animation-terms/)
- A storyboard is a comic-strip-like sequence that covers shots, camera angles, camera moves, special effects, transitions, and sound notes. An animatic is a series of still images timed to sound, dialogue, and music to define pacing. — [A+C Animation Studios glossary](https://aplusc.tv/blog/resource/glossary-of-animation-terms/)
- In animation production, the animatic cut combines storyboard panels with scratch dialogue, sound effects, and temp music to find the structure. Previz then moves the approved cut into the real environment with layout, props, and color. Editors describe the storyboard and animatic stage as where the film is "locked down editorially". — [Avid, "The Film Editor's Role in Creating an Animated Film"](https://www.avid.com/resource-center/the-film-editors-role-in-creating-an-animated-film)
- The storyboard convention is one drawing per beat change. Animatic timing shows whether the piece lands with an audience. Previz is meant to be "fast, not precious" so the team can throw things out. — [Artella, "Pre-Production Step 2: Previs" by Bobby Beck](https://www.artella.com/index.php/2016/04/07/pre-production-step-2-previs-by-bobby-beck-the/)
- Previz is a rough, low-detail version of scenes made before final production to plan camera, staging, and movement. An animatic is a storyboard timed to sound, also called a story reel or leica reel. — [Animation Terms glossary, Animation Alerts](https://www.animationalerts.com/animation-terms/)
- Previz and animatics differ in what they answer. A storyboard answers what is in frame. An animatic answers how long each shot holds and whether the cut lands. Previz answers where the camera can go and how fast things move. — [Screenweaver, "Previs vs Storyboard vs Animatic"](https://www.screenweaver.ai/blog/previs-vs-storyboard-vs-animatic)
- Viewers parse ongoing activity into meaningful events. Cuts placed at activity breakpoints produced more detailed recall for those sections than cuts at non-breakpoints. Cuts alone did not change segmentation behavior much. — [Schwan, Garsoffky, and Hesse (2000), "Do film cuts facilitate the perceptual and cognitive organization of activity sequences?"](https://doi.org/10.3758/bf03213801)
- Objects that are present when a perceptual event boundary occurs are better recognized later, which suggests event boundaries structure memory content and trigger memory updating. — [Swallow, Zacks, and Abrams, "Event boundaries in perception affect memory encoding and updating"](https://pmc.ncbi.nlm.nih.gov/articles/PMC2819197/)
- Event segmentation theory holds that working memory updates its "event model" at boundaries. Boundaries that align with meaningful changes support later recall. Boundaries that conflict with them can hurt memory. — [Zacks and Sargent, "Event Perception: A Mind/Brain Perspective"](https://pmc.ncbi.nlm.nih.gov/articles/PMC2852534/)
- Across 6.9 million edX video sessions, shorter videos were more engaging. The median engagement time was at most 6 minutes regardless of video length. Videos of 12 minutes or more held a median of about 3.2 minutes. — [Guo, Kim, and Rubin (2014), "How Video Production Affects Student Engagement"](https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf)
- Khan-style tablet-drawing tutorials engaged students 1.5 to 2 times longer than slides or code screencasts. Tutorials were watched for only 2 to 3 minutes on average regardless of total length, and they were rewatched more. The authors recommend visual signposts to support skimming and rewatching. — [Guo, Kim, and Rubin (2014)](https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf)
- Videos made with pre-production planning had higher engagement and more follow-up problem attempts, 55 percent versus 41 percent, than unprepared classroom recordings. edX producers believed pre-production had the largest impact on engagement. The study is retrospective and measures engagement proxies, not learning. — [Guo, Kim, and Rubin (2014)](https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf)
- A meta-analysis of 56 investigations found that meaningful segmenting improves retention and transfer with small to medium effects, reduces cognitive load, and also works when the segmentation is system-paced. Learners with high prior knowledge benefited more in retention. — [Rey et al. (2019), "A Meta-analysis of the Segmenting Effect"](https://link.springer.com/article/10.1007/s10648-018-9456-4)
- Cuts that segment a dynamic visualization must not break a logical unit. Mid-sentence breaks in narration were ineffective even though they interrupted the animation. — [Sweller et al. (2021), "Five Strategies for Optimizing Instructional Materials"](https://pmc.ncbi.nlm.nih.gov/articles/PMC7940870/)

### Inferences

`[JUDGMENT]` Working definitions for technical lessons:

| Unit | Definition | Owns | Rule of thumb |
|---|---|---|---|
| Beat | One idea, claim, operation, or turn the learner must process | One speech span, one visual state change, one landing cue | Usually one sentence or clause. Never split mid-clause. |
| Scene | One visual world and one question being pursued | A shared anchor layout and 1 to 5 beats | Change the scene only when the world, the question, or the view of the anchor changes. |
| Shot | One camera framing inside a scene | Camera position, scale, and layout | Change shots freely without declaring a transition. Camera motion is a shot change with no cut. |
| Slide | A full-frame replacement that equals one shot | Nothing shared with what came before | This is the anti-pattern that produces a slideshow over audio. |

`[JUDGMENT]` Five-pass pipeline from script to previz:

1. **Beat extraction.** Split the script at clause boundaries. Give each beat a type: hook, claim, definition, example, contrast, step, check, or recap. A beat may not span two spoken sentences that make different points.
2. **Visual assignment.** Each beat must name three things. Name the anchor that carries the idea. Name the state change from beat start to beat end. Name the invariant that persists into the next beat. If a beat has no state change, it must have a text or highlight change. No beat may be narration over an unchanged frame unless it is a deliberate recap hold.
3. **Scene grouping.** Merge consecutive beats that live on the same anchor layout. Split the scene when the view of the anchor needs a transition. Split it too when a new question starts. Write one sentence for each resulting boundary: what relation does this boundary assert?
4. **Shot list.** For each beat, state the camera framing and where the anchor sits on screen. Record anchor positions at every scene boundary, because the transition design depends on them.
5. **Previz.** Build the animatic and greybox as a real Remotion composition driven by the real manifest and the real narration. In a code-driven medium, a previz should be the actual timeline with stand-in geometry, not a drawing of it.

`[JUDGMENT]` **Concrete previz artifact 1: Beat board table.** One row per beat, reviewed before any drawing or coding. Columns: beat id, scene id, type, exact script span, anchor ids, start state, end state, invariant carried forward, landing phrase, hold after speech, exit transition and its meaning.

Illustrative rows for a lesson on binary search:

| Beat | Type | Script phrase | Anchor | State change | Lands on | Hold | Exit |
|---|---|---|---|---|---|---|---|
| b1 | hook | "Sixteen numbers. How many guesses?" | `array` | 16 boxes appear, one hidden target marker `probe` pulses | "guesses" | 30 frames | Camera push to the array |
| b2 | claim | "Each guess can throw away half." | `array`, `interval` | Amber bracket closes around all 16 cells | "half" | 30 frames | Match cut: same array, rescaled |
| b3 | step | "Test the middle." | `array`, `probe` | Probe token moves from margin to cell 8 | "middle" | 24 frames | Hard cut, camera unchanged |
| b4 | step | "Too small. Keep the right half." | `array`, `interval` | Left half dims, right half expands into the same outer frame | "right half" | 45 frames | Hard cut |

`[JUDGMENT]` **Concrete previz artifact 2: Storyboard keyframes per shot.** For each shot, sketch only the start, the midpoint of motion, and the landed state. Label the anchor with its id and color token, mark the beat's landing phrase under the landed frame, and draw an arrow for camera motion. For abstract material, the "sketch" can be three exported stills from the greybox.

`[JUDGMENT]` **Concrete previz artifact 3: Animatic and greybox.** An animatic is the manifest-driven sequence with still frames and final audio. A greybox previz adds real animation curves with flat placeholder shapes and text. Both must run on the final narration timing, because timing errors are the main thing these artifacts exist to catch.

`[JUDGMENT]` Implications for lesson structure. Keep each video under about 6 minutes and split longer lessons at concept boundaries, which matches the engagement data and the segmenting evidence. Use visual chapter signposts because tutorial viewers skim and rewatch. Put scene boundaries on beat boundaries, not at fixed time intervals, because boundaries aligned with meaningful changes support memory.

### Gaps

- No controlled study was found that isolates beat boards, storyboards, animatics, or previz as causes of better learning in educational video. The evidence is practitioner testimony from film and animation production plus engagement data from MOOCs.
- Guo et al. (2014) is retrospective and correlational. Engagement time and problem attempts are proxies, and the authors warn against drawing learning conclusions from them.
- No source gives a numeric rule for beats per scene or optimal scene length. Those choices remain design judgment.

## What creates a felt sense of continuity across scenes, and which techniques are strongest for abstract CS and Math material?

### Takeaway

Continuity comes from one persistent visual object that keeps its identity while the camera, state, or representation changes around it. For abstract CS and Math, the strongest devices are a persistent anchor object, continuous camera motion inside one world, and action continuity across cuts. Shared-element match cuts, typography systems, sound bridges, rhythm, and callbacks support that spine. Full-frame decorative changes weaken it.

### Cited Findings

- An event model is a working-memory representation of "what is happening now". The stability of event models is "a source of perceptual constancy", so an ongoing event stays one entity across occlusion or distraction. When prediction error rises, the model updates, and that update is perceived as an event boundary. — [Zacks and Sargent, "Event Perception: A Mind/Brain Perspective"](https://pmc.ncbi.nlm.nih.gov/articles/PMC2852534/)
- In a study of a commercial film, discontinuities in action had the biggest impact on viewers' behavioral event segmentation. Discontinuities in space and time had minor effects. Continuity editing helps comprehension bridge breaks in low-level visual continuity across cuts. — [Magliano and Zacks (2011), "The Impact of Continuity Editing in Narrative Film on Event Segmentation"](https://pmc.ncbi.nlm.nih.gov/articles/PMC3208769/)
- Continuity editing keeps screen direction, position, and temporal relations consistent from shot to shot so viewers assume continuous space and time. A graphic match joins two shots with a strong similarity of compositional elements such as color or shape. A match on action splices two views of the same action at the same moment so it appears uninterrupted. — [Yale Film Analysis, "Part 4: Editing"](https://web.archive.org/web/20110723024728/http:/classes.yale.edu/film-analysis/htmfiles/editing.htm)
- The term "graphic match" was coined by David Bordwell and Kristin Thompson in 1975 for Ozu's cut from a red sweater to a red lamp in the same frame position. Graphic matches precise enough to be noticed "tend to jolt us a little out of our smooth concentration on the story action" and often serve a narrative or metaphorical function. Examples include the bone-to-spaceship cut in 2001. — [David Bordwell, "Graphic content ahead" (2011)](https://www.davidbordwell.net/blog/2011/05/25/graphic-content-ahead/)
- Continuity principles include matches on appearance, position, action, and eyeline. "Not all continuity devices involve matches of these kinds", and ordinary scene continuity is mostly invisible because the viewer follows the action. — [David Bordwell, "Graphic content ahead" (2011)](https://www.davidbordwell.net/blog/2011/05/25/graphic-content-ahead/)
- In an eye-tracking study, edits were constructed according to continuity rules. Within-scene cuts and match-on-action cuts were missed far more often, 25.1 percent and 32.4 percent, than between-scene cuts, 9.4 percent. The overall miss rate was 15.8 percent. The study had only 7 participants and 117 valid cuts. — [Smith and Henderson (2008), "Edit Blindness"](https://www.mdpi.com/1995-8692/2/2/11)
- Signaling cues that highlight essential material improve learning. A meta-analysis of 29 experimental studies with 2,726 participants found d = 0.38. — [Alpizar, Adesope, and Wong (2020), "A meta-analysis of signaling principle in multimedia learning environments"](https://link.springer.com/article/10.1007/s11423-020-09748-7)
- Mayer's review gives median effect sizes of d = 0.46 for signaling, d = 1.30 for temporal contiguity, d = 0.70 for coherence (removing extraneous material), and d = 0.87 for the redundancy principle (learning better without on-screen text that duplicates narration). — [Mayer (2017), "Using multimedia for e-learning"](https://onlinelibrary.wiley.com/doi/10.1111/jcal.12197)
- A meta-meta-analysis of 29 reviews covering 1,189 studies and 78,177 participants found significant positive effects for 11 design principles. The largest benefits were for second-language captioning, temporal and spatial contiguity, and signaling. Evidence was robust for modality, animation, coherence, segmentation, and personalization. Good design mattered more for complex materials and for system-paced settings such as lectures. — [Noetel et al. (2022), "Multimedia Design for Learning: An Overview of Reviews With Meta-Meta-Analysis"](https://journals.sagepub.com/doi/10.3102/00346543211052329)
- Animation helps when it shows microsteps, manner of change, temporal sequence, or causal flow. Animated graphics fail when they are too fast or complex to perceive. The authors propose a Congruence Principle, where the graphic's structure matches the concept, and an Apprehension Principle, where the graphic is readily and accurately perceived. Annotation with arrows or highlighting helps. — [Tversky, Morrison, and Bétrancourt (2002), "Animation: can it facilitate?"](https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf)
- Grant Sanderson builds one core visual infrastructure per video, for example the Fourier transform visual. "Everything is a variant of that core visual type." He says this gives stylistic consistency and lets him "connect ideas through visual similarity": "This thing that we're looking at now visually looks like this thing we were looking at 10 minutes ago, and through that the viewer's brain can hopefully see a connection more readily than if it was more stylistically inconsistent." He also says he is "not entirely sold that the movement matters that much for the intuitions". — [David Perell interview with Grant Sanderson (2020)](https://perell.com/podcast/grant-sanderson-math-for-the-masses/)
- A taxonomy of dynamic visualization in animated mathematics videos documents roles such as connecting objects, covariation, and identifying isomorphic objects. 3Blue1Brown moves one object onto another, copies and moves a symbol into an expression, traces a graph while a process runs, and morphs one shape into another. Sanderson calls moving one object to the other "the simplest possible way of really highlighting the logical connection between those". He warns that intermediate steps of a morph can imply a process that does not exist: "the information of a function doesn't require steps in between." — [ten Voorde, Piroi, and Bos (2025), "A taxonomy of didactic roles of dynamic visualization in animated mathematics videos"](https://doi.org/10.1093/teamat/hrae007)
- In a study of 150 Hollywood films from 1935 to 2005, shot lengths became more clustered in similar-length packets, approaching a 1/f pattern. The authors link this to "visual momentum", the impetus to gather visual information. They caution that viewer ratings did not correlate with the pattern and that the pattern appears emergent, not intentional. — [Cutting, DeLong, and Nothelfer (2010), "Attention and the Evolution of Hollywood Film"](https://jordandelong.com/pubs/2010/AttentionEvolution.pdf)
- Staging means presenting an idea "so that it is completely and unmistakably clear", with one action visible at a time. Anticipation prepares the audience for the action. Timing defines how well an idea reads. — [Thomas and Johnston (1981), "The Illusion of Life", full text via Internet Archive](https://archive.org/stream/TheIllusionOfLifeDisneyAnimation/The%20Illusion%20of%20Life%20Disney%20Animation_djvu.txt)
- Sanderson's concrete-instance principle: a visual must choose one actual vector, one actual number, or one actual shape. Showing concrete cases first lets the formula later articulate a pattern the viewer already senses. — [Lex Fridman podcast 64 with Grant Sanderson](https://www.youtube.com/watch?v=U_lKUK2MCsg)

### Inferences

`[JUDGMENT]` The continuity stack for abstract technical material, ordered by strength:

| Rank | Device | What carries continuity | Why it works | Remotion mechanism | Failure mode |
|---|---|---|---|---|---|
| 1 | Persistent anchor | One object id stays on screen across scenes: array, tree, graph, number line, state diagram | Continuity of the event model does not depend on scenery. For abstract topics the anchor is the world | One layout component reading anchor state from the manifest, shared across scenes | Anchor jumps position, changes color, or vanishes without a reason |
| 2 | Continuous camera motion | Same world, one take, camera pans or zooms to the new focus | No cut at all. Attention moves with the camera | Camera transform keyed to beat cues with `interpolate()` and `spring()` inside one scene | Camera moves during reading. Motion sickness or lost place |
| 3 | Object and state continuity | Identity and role of each object. Color means role, not decoration | Viewers track objects by feature. State changes become comparable | Anchor registry with stable color tokens and labels | Color reused for unrelated meanings. Label synonyms for one concept |
| 4 | Action continuity (match on action) | A transformation starts in scene A and finishes in scene B | Action discontinuity drives segmentation more than space or time changes | Adjacent sequences sharing the same moving object and progress curve | Cut lands between two finished states, so the viewer must infer the link |
| 5 | Shared-element match cut | One element appears on both sides, or moves to its new role | Graphic similarity links two representations while a cut changes the viewpoint | `none()` presentation plus `useTransitionProgress()`, or one carrier layer over both scenes | Two near-identical elements confuse instead of match |
| 6 | Type and label system | Same terms, equation style, annotation role, and caption system | Signaling and coherence. Terms stay recognizable as labels | Theme tokens in manifest. Type-led cue on the word | On-screen sentences duplicate narration and split attention |
| 7 | Sound bridge | Continuous narration or music across picture cuts. J and L cuts | Every edit is a picture edit and a sound edit | `<Audio>` clips with deliberate overlap, continuous music bed | Generic whoosh on every transition |
| 8 | Rhythm and callbacks | Return to the opening anchor with changed state. Vary beat length | Memory benefits when boundaries align with meaningful units | Same anchor component and manifest references in first and last scenes | Metronomic cuts or an unexplained callback the viewer never learned |

`[JUDGMENT]` Rules for abstract CS and Math:

- **Make the concept the setting.** For arrays, graphs, trees, expressions, and state machines, keep the same anchor and change only the attribute under discussion. Sanderson's core-visual practice is the practitioner parallel.
- **Change one attribute at a time.** If the interval becomes a tree level, keep color and token labels, and let position change through a single motion.
- **Match cuts are for representation changes.** Use them when the same thing returns in a new role: sum becomes area, loop becomes recursion tree, expression term travels into the graph. This matches the graphic-match and identify uses above.
- **Do not use continuity to hide a conceptual change.** Edit blindness is useful for reframing and camera shifts. A new definition or a new edge case needs a visible signal, because signaling cues help learning.
- **Typography labels, it does not transcribe.** Use type for terms, symbols, and short annotations attached to the anchor. Full-sentence text that repeats the narration triggers the redundancy cost.
- **Sound is a thread, not punctuation.** Narration normally runs across picture cuts. Use the voice as the sound bridge and reserve silence and sound effects for meaningful events.

`[JUDGMENT]` Anti-patterns that break continuity: a new background color per slide, full-frame fades between every step, layout positions reassigned per scene, decorative motion running under definitions, different names for the same object, and captions that change pages in the middle of a transition.

### Gaps

- No experimental study was found that tests persistent anchors, shared-element transitions, or match cuts in instructional animation. The claims are inferences from event segmentation, narrative film research, signaling research, and practitioner accounts.
- The editing studies use narrative film and human action. Abstract diagrams have no actors or physical space, so the relative weight of action continuity there remains untested.
- Sanderson's statements are practitioner reflection, not controlled evidence.

## How should transitions carry meaning rather than decorate, and when does each transition type fit?

### Takeaway

A transition earns its place when it asserts a relation that the narration also makes. Prefer the weakest transition that carries the relation. Hard cuts, camera moves, and match cuts do most of the work in technical lessons. Slide, dissolve, wipe, and 3D presets are justified only when their motion matches the concept or the geometry of the change.

### Cited Findings

- Cuts, meaning abrupt frame-to-frame discontinuities, make up more than 99 percent of transitions in contemporary film. — [Cutting, DeLong, and Nothelfer (2010)](https://jordandelong.com/pubs/2010/AttentionEvolution.pdf)
- Glossary definitions: a graphic match joins shots through similarity of color, shape, or composition. A match on action joins two views of the same action so it reads as continuous. Continuity editing relies on matching screen direction, position, and temporal relations. — [Yale Film Analysis, "Part 4: Editing"](https://web.archive.org/web/20110723024728/http:/classes.yale.edu/film-analysis/htmfiles/editing.htm)
- Graphic matches that are close enough to notice "jolt" viewers and often carry metaphorical or narrative meaning, as with the bone-to-spaceship cut in 2001. — [David Bordwell, "Graphic content ahead" (2011)](https://www.davidbordwell.net/blog/2011/05/25/graphic-content-ahead/)
- Match-on-action and within-scene cuts were far more likely to go unnoticed than between-scene cuts. Continuity editing hides the edit and keeps attention on the action. — [Smith and Henderson (2008)](https://www.mdpi.com/1995-8692/2/2/11)
- In mathematics visualization, moving an object onto another or morphing one object into another is used to show that two things are the same. Intermediate frames of a morph can also suggest a false process, so morphs need conceptual care. — [ten Voorde, Piroi, and Bos (2025)](https://doi.org/10.1093/teamat/hrae007)
- A sound bridge connects two scenes through audio. In a J-cut, sound from the next scene starts before the picture changes. In an L-cut, sound from the previous scene continues over the new picture. Editors describe both as ways to keep flow and cushion the change. — [Adobe, "L cut and J cut in film"](https://www.adobe.com/creativecloud/video/post-production/cuts-in-film/l-and-j-cut.html)
- J-cuts and L-cuts are split edits where sound and picture shift at different times. "Every edit is always at least two edits": one visual and one on the soundtrack. — [Ohio State, "Sound and Editing", Close-Ups: An Introduction to Film](https://ohiostate.pressbooks.pub/introfilm/chapter/sound-editing/)
- A sound bridge is an editing technique that moves from one scene to another through sound. Dialogue, effects, and music bridges can reduce abruptness or build anticipation. — [StudioBinder, "What is a Sound Bridge in Film"](https://www.studiobinder.com/blog/what-is-a-sound-bridge-definition/)
- `[DOC]` Remotion's `@remotion/transitions` package (available from v4.0.53) provides `<TransitionSeries>` plus timing presets `linearTiming()` and `springTiming()`. — [Remotion docs: @remotion/transitions](https://www.remotion.dev/docs/transitions)
- `[DOC]` As listed on 23 to 24 December 2026, Remotion ships these presentations: `fade()`, `slide()`, `wipe()`, `flip()`, `clockWipe()`, `iris()`, `cube()`, `none()`, `pushCut()`. HTML-in-canvas presentations are `blurSlide()`, `bookFlip()`, `crosswarp()`, `crossZoom()`, `dissolve()`, `dreamyZoom()`, `filmBurn()`, `linearBlur()`, `ripple()`, `swap()`, `zoomBlur()`, and `zoomInOut()`. — [Remotion docs: Presentations](https://www.remotion.dev/docs/transitions/presentations/), [Remotion Transitions overview](https://www.remotion.dev/transitions/)
- `[DOC]` `fade()` fades the incoming scene in over the outgoing scene. The outgoing scene stays opaque by default. `shouldFadeOutExitingScene` defaults to `false`, which avoids both scenes becoming semi-transparent at once. — [Remotion docs: fade()](https://www.remotion.dev/docs/transitions/presentations/fade)
- `[DOC]` `wipe()` takes a direction such as `from-left` or `from-top`. `clockWipe()` and `iris()` reveal in a circular shape and need the video width and height. `flip()` rotates the exiting scene by 180 degrees and uses CSS perspective, which client-side rendering does not support unless HTML-in-canvas capture is active. — [wipe()](https://www.remotion.dev/docs/transitions/presentations/wipe), [clockWipe()](https://www.remotion.dev/docs/transitions/presentations/clock-wipe), [iris()](https://www.remotion.dev/docs/transitions/presentations/iris), [flip()](https://www.remotion.dev/docs/transitions/presentations/flip)
- `[DOC]` A `<TransitionSeries.Transition>` overlaps two scenes and shortens the total duration by the transition length. The total is the sum of sequence durations minus the sum of transition durations. A `<TransitionSeries.Overlay>` renders over the cut without shortening the timeline, for effects like flashes. — [Remotion docs: TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- `[DOC]` TransitionSeries rules: a transition cannot be longer than its neighboring sequences. Two transitions cannot be adjacent. Two overlays cannot be adjacent. A transition and an overlay cannot be adjacent. At least one sequence must come before or after. — [Remotion docs: Transitions](https://www.remotion.dev/docs/transitions)
- `[DOC]` `useTransitionProgress()` returns `entering`, `exiting`, and `isInTransitionSeries` inside a TransitionSeries sequence. It is designed for use with the `none()` presentation to drive your own transition. — [Remotion docs: useTransitionProgress()](https://www.remotion.dev/docs/transitions/use-transition-progress)
- `[DOC]` `none()` has no visual effect on its own and is used with `useTransitionProgress()`. — [Remotion docs: none()](https://www.remotion.dev/docs/transitions/presentations/none)
- `[DOC]` Transition sound can be added by wrapping a presentation in a custom presentation that renders `<Audio>` from `@remotion/media` when `presentationDirection` is `'entering'`. — [Remotion docs: Transitioning with audio](https://www.remotion.dev/docs/transitions/audio-transitions)

### Inferences

`[JUDGMENT]` Transition selection table. The "asserts" column is the sentence a viewer should be able to form.

| Transition | What it asserts | Use when | Avoid when | Remotion implementation |
|---|---|---|---|---|
| Hard cut (0 frames) | "Now this. Same thread, no elapsed time." | Default between steps of one argument. Camera or state changes within the same anchor | A relation exists that the cut would hide | Adjacent `<Series.Sequence>` or `<TransitionSeries.Sequence>` with no transition between them |
| Camera move (continuous) | "Same world, look here now." | Moving attention between parts of one anchor layout | The anchor layout itself must change | Single scene with camera keyframes driven by `interpolate()` and `spring()` |
| Match cut (action or graphic) | "Same thing, new view or new role." | Representation change, equivalence, scale change, sum becomes area, loop becomes tree | The matched elements are merely similar decoration | `none()` plus `useTransitionProgress()`. Shared carrier element at matching geometry |
| Morph | "This shape becomes that shape by these steps." | The concept itself is a continuous transformation with truthful intermediate states | The intermediate states are fictional or misleading. Discrete state changes | Scene-internal geometry interpolation or path morph, not a TransitionSeries preset |
| Push and slide | "Next item in this order." | Literal spatial or temporal order: next cell, next layer, next frame on a timeline | Generic "new slide" feeling. Most scene changes | `slide()` from `@remotion/transitions/slide`, direction must match the order |
| Crossfade and dissolve | "Same place, time passed" or "these two whole views are blended" | Time skip in a repeated view. Before-and-after comparison with simple silhouettes | Two text-heavy diagrams, or a conceptual break between distinct ideas | `fade()`. Keep it short. Ensure one state stays legible mid-fade |
| Wipe, iris, clockWipe | "A front sweeps across and replaces the old view" | The sweep geometry means something: scan direction, flood fill, budget closing, radial reveal | Used as a chapter ornament on every boundary | `wipe()`, `iris()`, `clockWipe()` |
| Type-led | "We name this now." | Definitions and terms. A spoken word becomes a label on the anchor | Full script sentences appear on screen | Term animation keyed to the word's caption timing, then the term docks as an anchor label |
| Sound bridge (J or L cut) | "The voice carries across the picture change." | Nearly every scene boundary in a narrated lesson | Cutting narration mid-word. Whoosh on every transition | Audio clips with `from` offsets that overlap the picture transition |

`[JUDGMENT]` Decision order for a scene boundary:

1. Does the anchor stay in the same layout and only attention shifts? Use a camera move or a hard cut. No TransitionSeries preset is needed.
2. Does the anchor keep its identity while its representation or role changes? Use a match cut with a shared carrier.
3. Is the boundary the next item in a real spatial or temporal order? Use a push in the direction of that order.
4. Is a name being fixed? Use a type-led cue on the spoken term.
5. Does time pass in a repeated view, or are two whole simple views being compared? Use a short dissolve.
6. Does a geometric front carry meaning? Use wipe, iris, or clockWipe.
7. Are example, world, or question completely new? Use a hard cut on a sentence boundary under continuous narration. Keep a persistent frame element and typography so the lesson still feels like one piece.

`[JUDGMENT]` Acceptance criteria for any transition:

- **Stated relation.** The manifest contains a `meaning` sentence of the form "X stays, Y changes" or "next in order Z". If the sentence is not writeable, the transition is decoration.
- **Declared carrier.** At least one anchor id, match pair, or term is present and identifiable on both sides. The carrier is listed in the manifest.
- **Truthful motion.** Every mid-transition frame is consistent with the concept. A morph may not invent a step. A wipe may not imply a direction the concept lacks.
- **Readable midpoint.** In a still at the midpoint, a viewer can tell what the two states are. No text is moving, overlapping, or fading while it is being read or spoken.
- **Word timing.** The transition starts after the previous beat's hold and completes before or on the landing word of the next beat. Its duration fits the declared budget, for example 6 to 18 frames at 30 fps for in-world transitions.
- **Scarcity.** The same decorative preset never appears at two consecutive boundaries. Flip, cube, ripple, and similar presets require a written reason and should usually be cut.
- **Weakest sufficient.** Replacing the transition with a hard cut would lose the stated relation. If the relation survives a hard cut, use the hard cut.

### Gaps

- No experimental evidence was found on transition style in instructional animation. The selection rules rest on film editing theory, event segmentation findings, and design reasoning.
- Specific duration budgets are design starting points. They need calibration against viewer comprehension tests.

## How should scene timing relate to narration at the level of pauses, anticipation, landing, holds, and sound?

### Takeaway

Time visuals to words, not to scenes. Start a motion shortly before the cue word, complete the new state at the end of the cue word, then hold still long enough to read and absorb it. Author silence deliberately for prediction and breath. Let narration run as a sound bridge across picture changes, and never cut speech in the middle of a word or phrase.

### Cited Findings

- Temporal contiguity, presenting narration and corresponding visuals at the same time, has a median effect size of d = 1.30 in Mayer's review. — [Mayer (2017)](https://onlinelibrary.wiley.com/doi/10.1111/jcal.12197)
- A meta-analysis of 50 independent studies found an overall contiguity effect of d = 0.85. Temporal contiguity was d = 0.78 and spatial contiguity was d = 0.72. The effect was larger for materials with high element interactivity, d = 0.78 versus d = 0.28 for low interactivity. — [Ginns (2006), "Integrating information: A meta-analysis of the spatial contiguity and temporal contiguity effects"](https://www.researchgate.net/publication/248498142_Integrating_information_A_meta-analysis_of_the_spatial_contiguity_and_temporal_contiguity_effects)
- The largest benefits across 29 reviews were for second-language captioning, temporal and spatial contiguity, and signaling. Design mattered more in system-paced settings such as lectures. — [Noetel et al. (2022)](https://journals.sagepub.com/doi/10.3102/00346543211052329)
- In segmenting research, pauses help when they fall at the boundaries of meaningful units. Breaks that interrupt a sentence are ineffective. — [Sweller et al. (2021), citing Biard et al. (2018)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7940870/)
- Dynamic visuals are transient. Animations are often too fast or too complex to be accurately perceived. The remedies include slowing down, schematizing, annotating, and allowing reinspection and learner control. — [Tversky, Morrison, and Bétrancourt (2002)](https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf)
- Anticipation is the preparation for an action. An action has three parts: preparation, the action itself, and termination. Anticipation tells the audience what is about to happen. Staging aims for one unmistakable action at a time. — [Thomas and Johnston (1981)](https://archive.org/stream/TheIllusionOfLifeDisneyAnimation/The%20Illusion%20of%20Life%20Disney%20Animation_djvu.txt)
- Tutorial videos are watched for 2 to 3 minutes on average and are rewatched often, so signposts and clear beat starts help viewers find their place. — [Guo, Kim, and Rubin (2014)](https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf)
- `[DOC]` `<Audio>` from `@remotion/media` is the recommended audio component. It extracts exact audio through Mediabunny during rendering, which keeps audio in sync with the timeline. It accepts `from` for the start frame, `durationInFrames` for clip length, `trimBefore` for source trimming, and `volume` as a number or via `interpolate()`. Volume callbacks are no longer recommended. — [Remotion docs: `<Audio>`](https://www.remotion.dev/docs/media/audio)
- `[DOC]` `trimAfter` is deprecated in favor of `durationInFrames`. `startFrom` and `endAt` were renamed to `trimBefore` and `trimAfter` in v4.0.319 and still work. — [Remotion docs: `<Audio>`](https://www.remotion.dev/docs/media/audio)
- `[DOC]` `getAudioData()` from `@remotion/media-utils` returns `channelWaveforms`, `sampleRate`, `durationInSeconds`, and `numberOfChannels`. When only duration is needed, Mediabunny metadata is faster because it does not decode waveforms. — [Remotion docs: getAudioData()](https://www.remotion.dev/docs/get-audio-data)
- `[DOC]` Parsed subtitles use the `Caption` shape with `text`, `startMs`, `endMs`, `timestampMs`, and `confidence`, as shown in the `parseSrt()` output. — [Remotion docs: parseSrt()](https://www.remotion.dev/docs/captions/parse-srt)
- `[DOC]` Remotion can import `.srt` and `.vtt` captions with `parseSrt()` and `parseVtt()`. Transcription options include `@remotion/whisper-webgpu`, `@remotion/install-whisper-cpp`, `@remotion/openai-whisper`, and `@remotion/elevenlabs`. The CLI command is `npx remotion whisper transcribe`. — [Remotion docs: Captions, Importing, Transcribing](https://www.remotion.dev/docs/captions/transcribing)
- `[DOC]` `spring()` takes `frame`, `fps`, `config`, `from`, `to`, `durationInFrames`, `delay`, and `reverse`. Defaults are mass 1, damping 10, and stiffness 100. Increasing damping removes bounce. `durationInFrames` stretches the curve to an exact length. — [Remotion docs: spring()](https://www.remotion.dev/docs/spring)
- `[DOC]` `interpolate()` defaults to `extrapolateLeft: 'extend'` and `extrapolateRight: 'extend'`, so clamp both for timed motion. It supports per-segment easing arrays, `output: 'perceptual-scale'` for scale changes, CSS transform value interpolation, and `posterize`. — [Remotion docs: interpolate()](https://www.remotion.dev/docs/interpolate)

### Inferences

`[JUDGMENT]` Give every beat five clock marks on the narration timeline:

| Mark | Meaning | Rule |
|---|---|---|
| `speechStart` | First spoken frame of the beat | From beat audio or word alignment. What precedes it is breath or prediction silence |
| `motionStart` | First frame of the state change for this beat | `land` minus motion duration. Clamp lead so motion never starts before the prior beat's hold ends |
| `land` | First frame where the new state is complete and static | Target the end of the cue word, or the start of the word after it for a landing on the pause |
| `speechEnd` | Last spoken frame of the beat | Converted from audio measurement, rounded up |
| `guard` | First frame where the next motion may begin | `max(speechEnd + minHold, lastStateChangeEnd + readHold)` |

`[JUDGMENT]` Starting timing budgets at 30 fps. Treat these as calibration values to test in previz, not as measured constants.

- **Motion length.** Small state change: 8 to 16 frames. Medium move or highlight: 16 to 30 frames. Large camera move or full re-layout: 30 to 60 frames with slow in and slow out.
- **Lead before the cue.** Motion starts 4 to 12 frames before the cue phrase begins, or during the last part of the preceding phrase, so the change is underway when the key word is spoken and complete by its end.
- **Landing rule.** `landFrame = frameAt(cueWord.endMs)`. `motionStartFrame = landFrame − motionFrames`. If that start falls before the previous beat's `guard`, shorten the motion. Never push the landing later than the cue word's end for a basic state change.
- **Comprehension hold.** At least 15 to 30 frames after a state change, and 30 to 75 frames after a definition, a finished derivation, or a revealed answer. Narration may continue during the hold, but no new motion begins.
- **Breath pause.** 6 to 12 frames between sentences. It gives the edit a place to live.
- **Prediction pause.** 30 to 60 frames of silence after a question and before the reveal. This supports generative processing and lets the viewer commit to an answer. It is a design judgment, not a measured optimum.
- **Chapter pause.** Optional 12 to 24 frames at a scene boundary, used at most a few times per video.

`[JUDGMENT]` Pause and sound rules:

- **Voice is the default sound bridge.** Keep narration continuous across picture transitions. A cut under a continuous voice feels like one explanation.
- **When narration is recorded as separate beat clips**, join them with deliberate overlap. Start the next clip 4 to 10 frames before the picture transition ends, a J-cut. If a scene change must breathe, let the prior clip's final consonant finish over the first frames of the new picture, an L-cut. Verify there is no double voice and no gap longer than one frame.
- **Use silence at the single biggest reveal, definition, or question.** Do not spend it on decorative transitions.
- **Sound effects only encode events.** One sound per meaningful state change type, for example a soft tick when a probe lands. No whoosh on every boundary. If the same sound plays on every transition, it becomes decoration and trains viewers to ignore it.
- **Music, if used, is continuous across scenes** and ducks under speech. Music changes at scene boundaries re-create the slideshow feeling.
- **Land on the phrase, then hold.** The landed state must be legible for its whole hold. If on-screen labels need more than one glance, the hold is too short.
- **Captions never straddle a transition midpoint or a landing frame.** Page breaks follow beat and sentence boundaries. Captions and narration come from the same word timings.

`[JUDGMENT]` Use a single time conversion helper for the whole project. Define `msToFrame(ms, fps)` once. Round speech starts down and speech ends up, so no phoneme is clipped. Video frame rate stays fixed. Test the final composition at 1x speed with headphones for sync drift at the first and last beats.

### Gaps

- No source was found that gives empirically optimal hold lengths, lead times, or prediction-pause durations for narrated instructional animation. The values above are calibration starting points.
- Temporal contiguity evidence comes mostly from controlled laboratory studies with short materials, not long-form animated lessons.
- Evidence on silence and sound design in educational video is thin. Most sound-bridge guidance comes from film editing practice.

## What can Remotion do natively for this workflow in 2026, and which APIs and packages are current?

### Takeaway

As of 24 December 2026, Remotion's current line is 4.0.x, with docs referencing v4.0.551. It natively supports the full workflow: compositions with `calculateMetadata()` and Zod prop schemas, sequences and series, `<TransitionSeries>` with presentations, timings, overlays, and transition progress hooks, `interpolate()` and `spring()`, recommended `<Audio>` from `@remotion/media`, caption parsing and transcription tooling, and still and frame-sampling APIs for render checks. Remotion 5.0 is documented as not yet released. Write code that already obeys its planned rules: pass `inputProps`, fix schema errors, and drop `layout="none"` from `<TransitionSeries>`.

### Cited Findings

**Version status**

- `[DOC]` The install note says "This assumes you are currently using v4.0.551 of Remotion", and a feature is listed as available from v4.0.551. The v5.0 migration page states: "Remotion 5.0 is not yet released. This is an incomplete list of breaking changes that are planned for the release." — [Remotion docs: @remotion/transitions](https://www.remotion.dev/docs/transitions), [v5.0 Migration](https://www.remotion.dev/docs/5-0-migration)
- `[DOC]` Planned v5.0 changes relevant to this workflow: invalid props fail the render instead of warning. `selectComposition()` and `getCompositions()` require `inputProps`. `bundle()` and `getCompositions()` take an options object. `<TransitionSeries>` and its sequences throw when `layout="none"` is used. Default premount duration becomes 2 seconds. `bt709` becomes the default color space. `getVideoMetadata()` is removed from `@remotion/renderer` in favor of Mediabunny. `@remotion/light-leaks` and `@remotion/media-parser` are not published for v5. — [v5.0 Migration](https://www.remotion.dev/docs/5-0-migration)

**Compositions, props, and calculated metadata**

- `[DOC]` `calculateMetadata()` (v4.0.0) is passed to `<Composition>`. It runs once, independently of render concurrency, in a separate tab as part of `selectComposition()`. It may be async and can return `props`, `durationInFrames`, `width`, `height`, `fps`, `defaultCodec`, `defaultOutName`, `defaultSampleRate`, and related defaults. It must resolve within the delay-render timeout. — [Remotion docs: calculateMetadata()](https://www.remotion.dev/docs/calculate-metadata)
- `[DOC]` A Zod `schema` on `<Composition>` validates props and drives the Studio controls. Since v4.0.544, rendering validates input props merged with defaults against the schema before calling `calculateMetadata()`. In v4.0 invalid props log a warning and the render continues. In v5.0 invalid props fail the render. Top-level schema must be a `z.object()`. Input props shallow-merge over `defaultProps`. — [Remotion docs: Defining a schema for your props](https://www.remotion.dev/docs/schemas)
- `[DOC]` Since v4.0.516, Remotion infers basic Studio controls from `defaultProps`. An explicit schema is needed for validation, constraints, choices, and specialized controls. — [Remotion docs: Defining a schema for your props](https://www.remotion.dev/docs/schemas)
- `[DOC]` All timing components share `from`, `trimBefore`, `durationInFrames`, `playbackRate`, and `loop`. The child frame at constant speed is `trimBefore + (frame - from) * playbackRate`. — [Remotion docs: Timing and trimming](https://www.remotion.dev/docs/timing)

**Sequences and series**

- `[DOC]` `<Series>` plays `<Series.Sequence>` children in order. `durationInFrames` sets display length and children unmount outside it. A positive `offset` delays a sequence. A negative `offset` starts it earlier and overlays it on the previous one. — [Remotion docs: `<Series>`](https://www.remotion.dev/docs/series)
- `[DOC]` Since v4.0.443, `<Series>` is a `<Sequence>` under the hood with `layout` defaulting to `"none"`. `<Series.Sequence>` defaults to `layout="absolute-fill"`. It supports `premountFor`. The Studio default premount is 2 seconds starting in v4.0.535. — [Remotion docs: `<Series>`](https://www.remotion.dev/docs/series)

**Transitions**

- `[DOC]` `<TransitionSeries>` contains only `TransitionSeries.Sequence`, `TransitionSeries.Transition`, and `TransitionSeries.Overlay`. `TransitionSeries.Sequence` accepts `offset` and `durationInFrames`, plus inherited timing props such as `premountFor` and `name`. Transitions shorten total duration by overlapping scenes. Overlays do not shorten the timeline and are centered on the cut by default. — [Remotion docs: TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- `[DOC]` `TransitionSeries.Transition` takes `timing`, optional `presentation` (default `slide()`), and optional `motionBlur` (v4.0.545) for HTML-in-canvas presentations. `<TransitionSeries.Overlay>` requires `durationInFrames` and optional `offset`, and it must not extend before frame 0 or beyond the adjacent sequences. — [Remotion docs: TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- `[DOC]` `linearTiming({durationInFrames, easing})` and `springTiming()` are the built-in timings. Call `getDurationInFrames({fps})` on a timing to compute its length. — [Remotion docs: Timings](https://www.remotion.dev/docs/transitions/timings), [TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- `[DOC]` `useTransitionProgress()` (v4.0.177) returns `{entering, exiting, isInTransitionSeries}`. For the outgoing scene, `exiting` runs from 0 to 1 and `entering` is 1. For the incoming scene, `entering` runs from 0 to 1 and `exiting` is 0. Outside a TransitionSeries, the values are fixed. It is intended for use with `none()`. — [Remotion docs: useTransitionProgress()](https://www.remotion.dev/docs/transitions/use-transition-progress)
- `[DOC]` Presentation inventory as of 23 to 24 December 2026 includes `fade`, `slide`, `wipe`, `flip`, `clockWipe`, `iris`, `cube`, `none`, `pushCut`, plus HTML-in-canvas presentations such as `blurSlide`, `bookFlip`, `crosswarp`, `crossZoom`, `dissolve`, `dreamyZoom`, `filmBurn`, `linearBlur`, `ripple`, `swap`, `zoomBlur`, and `zoomInOut`. `makeHtmlInCanvasPresentation()` builds custom HTML-in-canvas presentations. — [Remotion docs: Presentations](https://www.remotion.dev/docs/transitions/presentations/), [@remotion/transitions](https://www.remotion.dev/docs/transitions)
- `[DOC]` A transition can play a sound by wrapping a presentation so `<Audio>` from `@remotion/media` renders when `presentationDirection === 'entering'` (v4.0.58). — [Remotion docs: Transitioning with audio](https://www.remotion.dev/docs/transitions/audio-transitions)

**Animation primitives**

- `[DOC]` `interpolate(input, inputRange, outputRange, options)` takes `extrapolateLeft` and `extrapolateRight` with options `extend`, `clamp`, `wrap`, and `identity`. Easing can be a single function or an array per segment (v4.0.462). It supports `output: 'perceptual-scale'` (v4.0.490), CSS transform values (v4.0.472), `outputType` (v4.0.526), `posterize` (v4.0.470), and discrete string switches with `Easing.step1` (v4.0.509). Boolean switching with `Easing.step1` arrived in v4.0.530. — [Remotion docs: interpolate()](https://www.remotion.dev/docs/interpolate)
- `[DOC]` `spring({frame, fps, config, from, to, durationInFrames, delay, reverse})` is a physics-based primitive. Defaults are mass 1, damping 10, and stiffness 100. Increasing damping disables bounce. `durationInFrames` stretches the curve to an exact length. — [Remotion docs: spring()](https://www.remotion.dev/docs/spring)

**Audio and captions**

- `[DOC]` `<Audio>` from `@remotion/media` is the recommended audio component. It extracts exact audio with Mediabunny during rendering to keep sync with Remotion's timeline. It supports `from`, `durationInFrames`, `trimBefore`, `volume`, `loop`, `playbackRate`, `preservePitch`, `premountFor`, `name`, and error handling. `Html5Audio` from `remotion` is the previous `<Audio>` and is kept for HTML5 fallback. — [Remotion docs: `<Audio>`](https://www.remotion.dev/docs/media/audio), [`<Html5Audio>`](https://www.remotion.dev/docs/html5-audio)
- `[DOC]` `trimAfter` is deprecated in favor of `durationInFrames`. `startFrom` and `endAt` were renamed to `trimBefore` and `trimAfter`. — [Remotion docs: `<Audio>`](https://www.remotion.dev/docs/media/audio)
- `[DOC]` `getAudioData()` returns waveform data, sample rate, duration in seconds, and channel count. Mediabunny metadata is faster when only duration is needed. — [Remotion docs: getAudioData()](https://www.remotion.dev/docs/get-audio-data)
- `[DOC]` `@remotion/captions` provides `parseSrt()` (v4.0.216, strict mode v4.0.530) and `parseVtt()` (v4.0.537). `Caption` items carry `text`, `startMs`, `endMs`, `timestampMs`, and `confidence`. Transcription options include `@remotion/whisper-webgpu` as the recommended package, plus install-whisper-cpp, OpenAI, and ElevenLabs integrations. The CLI is `npx remotion whisper transcribe`. — [parseSrt()](https://www.remotion.dev/docs/captions/parse-srt), [Importing captions](https://www.remotion.dev/docs/captions/importing), [Transcribing audio](https://www.remotion.dev/docs/captions/transcribing)

**Stills and render checks**

- `[DOC]` `renderStill()` from `@remotion/renderer` renders a single frame to an image or returns a buffer. It accepts `frame`, `inputProps`, `imageFormat`, `scale`, and `output`. Stills no longer count against render count, so the old license options are deprecated (v4.0.409). — [Remotion docs: renderStill()](https://www.remotion.dev/docs/renderer/render-still)
- `[DOC]` `renderFrames()` can sample arbitrary frames with `frames: [0, 30, 60]` (v4.0.502) or render ranges with `frameRange`. Sampled stills cannot be passed to `stitchFramesToVideo()`. Source frame numbers are preserved in output filenames. — [Remotion docs: renderFrames()](https://www.remotion.dev/docs/renderer/render-frames)
- `[DOC]` `renderStill()` also notes that multiple stills can be rendered in one call with `renderFrames()` and the `frames` option. — [Remotion docs: renderStill()](https://www.remotion.dev/docs/renderer/render-still)

### Inferences

`[JUDGMENT]` Recommended Remotion architecture:

- One lesson composition. `calculateMetadata()` calls `buildTimeline(manifest)`, returns the derived `durationInFrames`, `fps`, and dimensions, and passes the parsed manifest and timeline as props. Run the Zod parse explicitly inside `calculateMetadata()` so invalid manifests fail on Remotion 4.0 as well as on 5.0.
- Scenes as `<TransitionSeries.Sequence>` items. Insert `<TransitionSeries.Transition>` only for manifest transitions whose kind is not `cut`. Adjacent sequences with no transition give a true hard cut.
- Camera moves stay inside a single scene. Do not create a transition for a pure attention shift.
- Match cuts use `none()` for the TransitionSeries transition and a shared carrier component in both sequences. Drive both copies with `useTransitionProgress()` using the same progress-to-rect function, so the two copies coincide and read as one object. Keep the transition length in the manifest so the timeline math stays exact.
- Per-beat narration uses `<Audio src={...} from={frame} durationInFrames={frames} name={...} />` from `@remotion/media`. A single continuous narration track is simpler for sound bridges, with word timings supplied from captions. Per-beat clips make the manifest and trimming explicit.
- Captions render from the same words array. Use `parseSrt()` or `parseVtt()` only as an input step, then merge into the manifest.

`[JUDGMENT]` Minimal patterns, validated against the docs above:

```tsx
// Root.tsx: props are validated first, then calculateMetadata() runs.
<Composition
  id="Lesson"
  component={Lesson}
  schema={LessonPropsSchema}
  defaultProps={{manifest: defaultManifest}}
  calculateMetadata={calculateLessonMetadata}
  durationInFrames={1}
  fps={30}
  width={1920}
  height={1080}
/>

// calculateLessonMetadata.ts
export const calculateLessonMetadata: CalculateMetadataFunction<LessonProps> = ({props}) => {
  const manifest = ManifestSchema.parse(props.manifest); // hard fail on v4, where schema errors only warn
  const timeline = buildTimeline(manifest);               // pure function shared with CI checks
  return {
    durationInFrames: timeline.durationInFrames,
    fps: manifest.meta.fps,
    width: manifest.meta.width,
    height: manifest.meta.height,
    defaultSampleRate: 48000,
  };
};
```

```tsx
// Lesson.tsx: timeline items are derived from the manifest. Non-cut items get a transition.
<TransitionSeries>
  {timeline.items.map((item) =>
    item.kind === 'scene' ? (
      <TransitionSeries.Sequence key={item.id} durationInFrames={item.durationInFrames} name={item.title}>
        <SceneView scene={item.scene} timeline={timeline} />
      </TransitionSeries.Sequence>
    ) : (
      <TransitionSeries.Transition
        key={item.id}
        timing={linearTiming({durationInFrames: item.durationInFrames})}
        presentation={presentationFor(item.transition)} // none(), fade(), slide(), wipe(), ...
      />
    ),
  )}
</TransitionSeries>
```

```tsx
// Shared-element match cut with none(): both copies use the same progress-to-rect function.
import {useTransitionProgress} from '@remotion/transitions';

const SharedCarrier: React.FC<{fromRect: Rect; toRect: Rect}> = ({fromRect, toRect}) => {
  const {entering, exiting, isInTransitionSeries} = useTransitionProgress();
  const progress = isInTransitionSeries ? exiting + entering : 0; // 0 until transition, 1 after it
  const rect = interpolateRect(progress, fromRect, toRect);
  return <AnchorGlyph rect={rect} />;
};
```

Note on the snippet: in the outgoing scene, `entering` is always 1 and `exiting` runs 0 to 1. In the incoming scene, `entering` runs 0 to 1 and `exiting` is 0. The sum is the shared 0 to 1 progress in both scenes during the transition. The helper `interpolateRect` is project code, not a Remotion API.

- `[JUDGMENT]` Do not adopt HTML-in-canvas presentations by default. Prefer the stable presentations and `none()` with custom progress for core explanatory transitions. Check rendering support and client-side limits before using `flip()`, HTML-in-canvas effects, or transition `motionBlur`.
- `[JUDGMENT]` What Remotion does not provide natively, based on the documentation reviewed: a FLIP-style shared-element primitive that measures DOM geometry across scenes, narration-to-visual alignment, a scene manifest concept, and automated visual continuity checks. Those belong in project code: the manifest builder, `buildTimeline()`, a shared carrier component, and a check script.

### Gaps

- Remotion documents change frequently, and several pages carry late-December-2026 timestamps. Re-verify versions and presentation names at build time.
- The docs describe HTML-in-canvas presentations as new. Their reliability in CLI server rendering and in long compositions was not tested here.
- No official Remotion recipe for shared-element transitions was found. The `useTransitionProgress()` plus `none()` pattern is documented, but the coincidence technique above is project design.
- The v5 migration page is an incomplete, unreleased list. Package behavior after release may differ.

## What data model or scene manifest should drive the video so narration timing, captions, scene boundaries, and visuals share one source of truth?

### Takeaway

Use one JSON manifest, validated by a schema, with word and beat timings on a single narration clock in milliseconds. Authors supply the script, beat grouping, anchor identities, transition meanings, and hold intents. One pure `buildTimeline()` function derives frames, scene durations, transition overlaps, caption pages, cue frames, and total length. Remotion's `calculateMetadata()`, the scene components, the caption track, and the check script all read that same derived timeline.

### Cited Findings

- `[DOC]` `calculateMetadata()` receives `props`, `defaultProps`, `abortSignal`, `compositionId`, and `isRendering`. It can return transformed `props` plus `durationInFrames`, width, height, fps, codec defaults, and sample rate. It is called once regardless of render concurrency. — [Remotion docs: calculateMetadata()](https://www.remotion.dev/docs/calculate-metadata)
- `[DOC]` Input props shallow-merge with `defaultProps`, so a top-level key replaces the whole default value for that key. Props are validated against the schema before `calculateMetadata()`. — [Remotion docs: Defining a schema for your props](https://www.remotion.dev/docs/schemas)
- `[DOC]` Captions parsed from SRT, VTT, or transcription share one `Caption[]` shape with millisecond times. `parseSrt()` returns objects with `text`, `startMs`, `endMs`, `timestampMs`, and `confidence`. — [parseSrt()](https://www.remotion.dev/docs/captions/parse-srt), [Transcribing audio](https://www.remotion.dev/docs/captions/transcribing)
- `[DOC]` Audio duration can be measured with Mediabunny metadata, and `getAudioData()` returns `durationInSeconds` with waveform data for visualization. — [getAudioData()](https://www.remotion.dev/docs/get-audio-data)
- `[DOC]` A `TransitionSeries.Transition` shortens total duration by the overlap length, so scene durations and transition durations must be computed together to keep the composition length exact. — [Remotion docs: TransitionSeries](https://www.remotion.dev/docs/transitions/transitionseries)
- `[EVIDENCE]` Timing that separates related words and visuals harms learning, so captions, cues, and visuals must come from one timing source rather than three hand-maintained lists. Temporal contiguity evidence is summarized in [Mayer (2017)](https://onlinelibrary.wiley.com/doi/10.1111/jcal.12197) and [Ginns (2006)](https://www.researchgate.net/publication/248498142_Integrating_information_A_meta-analysis_of_the_spatial_contiguity_and_temporal_contiguity_effects).
- `[EVIDENCE]` Scene boundaries aligned with meaningful beat boundaries support memory and comprehension. — [Schwan, Garsoffky, and Hesse (2000)](https://doi.org/10.3758/bf03213801), [Zacks and Sargent](https://pmc.ncbi.nlm.nih.gov/articles/PMC2852534/)

### Inferences

`[JUDGMENT]` Design rules for the manifest:

- **One clock.** Store authored times in milliseconds on the narration timeline. Convert to frames once in `buildTimeline()`. Never hand-type frame numbers into scene components.
- **Separate authored from derived.** Authored fields: script, beat type, anchor ids, hold intent, transition kind and meaning, narration files. Derived fields: frame positions, scene durations, transition starts, total duration, caption pages, sample frames. If a derived value is also stored, the build must overwrite it.
- **Stable ids everywhere.** Beat, scene, anchor, transition, and audio ids appear in code, captions, review sheets, and check reports.
- **Transitions are first-class records.** Each has a `kind`, a `meaning`, a `carrier`, a picture window, and an audio bridge offset. A cut is a record with zero duration.
- **Anchors are registered once.** Anchor ids own label, color token, and role. Scenes reference anchors and supply geometry and state.
- **Words bridge beats and captions.** The same words array feeds caption rendering, cue lookup (`cue.phrase` to `landMs`), and timing checks.

`[JUDGMENT]` Proposed TypeScript types for the manifest. This is a proposal, not a Remotion API.

```ts
type Ms = number;

type CameraState = {x: number; y: number; scale: number; rotation?: number};
type Rect = {x: number; y: number; w: number; h: number};

type BeatType = 'hook' | 'claim' | 'definition' | 'example' | 'contrast' | 'step' | 'check' | 'recap';

type TransitionKind = 'cut' | 'match-cut' | 'morph' | 'push' | 'dissolve' | 'wipe' | 'type-led' | 'camera-continuous';

type SceneState = {
  anchorStates: Record<string, {rect: Rect; opacity: number; style: string}>;
  camera: CameraState;
};

type LessonManifest = {
  meta: {
    id: string;
    title: string;
    fps: 24 | 30 | 60;
    width: number;
    height: number;
    theme: {
      colorRoles: Record<string, string>;   // e.g. ink, interval, probe, muted, paper
      fonts: {display: string; text: string; mono: string; caption: string};
    };
  };
  narration: {
    mode: 'single-track' | 'per-beat-clips';
    track?: {src: string; durationMs: Ms; sampleRate: number};
    clips?: Array<{beatId: string; src: string; durationMs: Ms}>;
    music?: {src: string; gainDb: number; duckUnderVoiceDb: number};
    sfx?: Array<{id: string; src: string; atMs: Ms; beatId?: string; gainDb: number}>;
  };
  anchors: Array<{
    id: string;
    label: string;
    colorToken: string;
    role: 'through-line' | 'supporting' | 'ephemeral';
  }>;
  beats: Array<{
    id: string;
    sceneId: string;
    order: number;
    type: BeatType;
    script: string;                         // exact words spoken in this beat
    speech: {startMs: Ms; endMs: Ms};        // on the lesson clock
    words?: Array<{text: string; startMs: Ms; endMs: Ms}>;
    anchorIds: string[];                    // anchors that persist through the beat
    stateChange: {anchorId: string; from: string; to: string; summary: string} | null;
    cue: {phrase: string; landMs?: Ms};      // landMs derived from words when omitted
    motionMs: Ms;                            // intended motion duration
    holdAfterSpeechMs: Ms;
    camera: {from: CameraState; to: CameraState};
  }>;
  scenes: Array<{
    id: string;
    title: string;
    order: number;
    beatIds: string[];
    worldId: string;                         // shared anchor layout or scene archetype
    enter: SceneState;
    exit: SceneState;
  }>;
  transitions: Array<{
    id: string;
    fromSceneId: string;
    toSceneId: string;
    kind: TransitionKind;
    meaning: string;                        // "same interval, rescaled" or "next cell in scan order"
    carrier: {type: 'anchor' | 'match-pair' | 'type' | 'none'; ids: string[]};
    durationMs: Ms;                          // 0 for cut
    remotion: {
      presentation: 'none' | 'fade' | 'slide' | 'wipe' | 'iris' | 'clockWipe' | 'flip' | 'cube' | 'pushCut';
      timing: 'linear' | 'spring';
      direction?: string;
    };
    audioBridge: {type: 'none' | 'j-cut' | 'l-cut'; offsetMs: Ms};
  }>;
  captions: {
    source: 'asr' | 'script-forced-alignment' | 'srt' | 'vtt';
    maxCharsPerPage: number;
    words: Array<{text: string; startMs: Ms; endMs: Ms; beatId: string}>;
  };
  review: {
    minHoldAfterLandMs: Ms;
    maxCueLeadMs: Ms;
    maxTransitionMs: Ms;
    forbiddenConsecutiveTransitionKinds: TransitionKind[];
  };
};

// Derived by buildTimeline(manifest). Never authored by hand.
type Timeline = {
  fps: number;
  durationInFrames: number;
  items: Array<
    | {kind: 'scene'; id: string; sceneId: string; startFrame: number; durationInFrames: number}
    | {kind: 'transition'; id: string; transitionId: string; startFrame: number; durationInFrames: number}
  >;
  beatMarks: Record<string, {speechStart: number; motionStart: number; land: number; speechEnd: number; guard: number}>;
  captionPages: Array<{text: string; startFrame: number; endFrame: number}>;
  sampleFrames: number[];                    // every land, guard, boundary frame, transition midpoint
};
```

`[JUDGMENT]` Illustrative manifest fragment for the binary-search example above. Values are illustrative, not measured:

```json
{
  "meta": {"id": "binary-search-halving", "title": "Why binary search halves the problem", "fps": 30, "width": 1920, "height": 1080,
    "theme": {"colorRoles": {"ink": "#1c1c1c", "interval": "#d97706", "probe": "#2563eb", "muted": "#9ca3af"}, "fonts": {"display": "Inter", "text": "Inter", "mono": "JetBrains Mono", "caption": "Inter"}}},
  "anchors": [
    {"id": "array", "label": "16 sorted cells", "colorToken": "ink", "role": "through-line"},
    {"id": "interval", "label": "live interval", "colorToken": "interval", "role": "supporting"},
    {"id": "probe", "label": "probe", "colorToken": "probe", "role": "supporting"}
  ],
  "beats": [
    {"id": "b2", "sceneId": "s1", "order": 2, "type": "claim", "script": "Each guess can throw away half.",
     "speech": {"startMs": 3400, "endMs": 6400}, "anchorIds": ["array", "interval"],
     "stateChange": {"anchorId": "interval", "from": "hidden", "to": "framing all 16 cells", "summary": "interval bracket closes"},
     "cue": {"phrase": "half"}, "motionMs": 500, "holdAfterSpeechMs": 1000,
     "camera": {"from": {"x": 0, "y": 0, "scale": 1}, "to": {"x": 0, "y": 0, "scale": 1}}}
  ],
  "transitions": [
    {"id": "t12", "fromSceneId": "s1", "toSceneId": "s2", "kind": "match-cut",
     "meaning": "Same array; the live interval is rescaled to the same outer frame.",
     "carrier": {"type": "match-pair", "ids": ["array", "interval"]}, "durationMs": 500,
     "remotion": {"presentation": "none", "timing": "linear"}, "audioBridge": {"type": "none", "offsetMs": 0}}
  ]
}
```

`[JUDGMENT]` Data flow:

1. `script.md` holds the narration and beat markers authored by the lesson writer.
2. Narration is recorded, either as one track or as per-beat clips. Word timings come from forced alignment, SRT, VTT, or transcription. Clip durations come from measured audio metadata.
3. `timing.json` stores measured speech spans and words.
4. `manifest.json` merges authored content with measured timing and is parsed by `ManifestSchema`.
5. `buildTimeline(manifest)` is a pure function. It computes scene frames, transition overlaps, beat marks, caption pages, and sample frames. It throws when any review rule fails.
6. Consumers are Remotion's `calculateMetadata()`, the caption component, the continuity sheet generator, and the CI check report. None of them keep their own timing.

### Gaps

- This schema is a proposal and has not been exercised in a production Remotion build. Field names and derived rules may change after use.
- No standard interchange format exists for scene manifests in Remotion. The design borrows the `Caption` millisecond convention from `@remotion/captions`.

## What should a continuity and previz review check before full animation, and what automated checks or render samples are useful?

### Takeaway

Review in rounds that each add fidelity: a beat-board read-through, a timed animatic, then a greybox Remotion previz with final narration. Gate the previz on five things: every scene has a findable anchor, every boundary has a stated relation, every state change lands on its spoken cue, every landed state holds long enough to read, and every frame stays legible. Automate schema, timeline, audio, and sampled-frame checks so human review focuses on meaning.

### Cited Findings

- `[DOC]` `renderStill()` renders a single frame with `frame`, `inputProps`, `imageFormat`, and `scale`. Stills do not count against render count. — [Remotion docs: renderStill()](https://www.remotion.dev/docs/renderer/render-still)
- `[DOC]` `renderFrames()` with `frames: [0, 30, 60]` samples arbitrary frames in one call (v4.0.502), preserving source frame numbers in filenames. `frameRange` renders contiguous ranges. Sampled frames cannot be stitched into a video. — [Remotion docs: renderFrames()](https://www.remotion.dev/docs/renderer/render-frames)
- `[DOC]` `calculateMetadata()` is a good place for one-time checks before rendering, because it runs once per render, independently of concurrency. — [Remotion docs: calculateMetadata()](https://www.remotion.dev/docs/calculate-metadata)
- `[DOC]` In Remotion 4.0, invalid schema props only log a warning and the render continues. In 5.0 they fail the render. Explicit parsing is therefore needed for a hard gate on 4.0. — [Remotion docs: Defining a schema for your props](https://www.remotion.dev/docs/schemas), [v5.0 Migration](https://www.remotion.dev/docs/5-0-migration)
- `[DOC]` Font measurement utilities in `@remotion/layout-utils` default `validateFontIsLoaded` to `true` in v5.0, so fonts must be loaded before measuring text. — [v5.0 Migration](https://www.remotion.dev/docs/5-0-migration)
- `[EVIDENCE]` Signaling cues and temporal contiguity improve learning, so a review should check that the important element is highlighted at the moment its words are spoken. — [Alpizar, Adesope, and Wong (2020)](https://link.springer.com/article/10.1007/s11423-020-09748-7), [Mayer (2017)](https://onlinelibrary.wiley.com/doi/10.1111/jcal.12197)
- `[EVIDENCE]` Animation is often too fast to perceive. Review should slow down and schematize rather than add polish. — [Tversky, Morrison, and Bétrancourt (2002)](https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf)
- `[EVIDENCE]` Cuts at event boundaries support recall, while mid-unit interruptions hurt. — [Schwan, Garsoffky, and Hesse (2000)](https://doi.org/10.3758/bf03213801), [Sweller et al. (2021)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7940870/)

### Inferences

`[JUDGMENT]` **Concrete previz artifact: the Continuity Previz Pack.** It has three generated parts plus one live composition.

1. **Beat board table.** Generated from `manifest.beats`. Reviewed for missing visual changes, unstated invariants, and beats with no landing phrase.
2. **Continuity sheet.** Generate one row per scene boundary. Each row shows three stills from the greybox previz. Use the last frame of scene A, the transition midpoint, and the first frame of scene B. Overlays draw anchor bounding boxes, ids, color tokens, and the `meaning` sentence. Show carrier ids, transition kind, duration, and the spoken words at each frame. A second strip shows one thumbnail per scene. All thumbnails use the same overlay coordinates, so anchor drift is visible at a glance.
3. **Greybox previz composition.** The real manifest and real narration with flat placeholder shapes, real colors, real typography, and a `renderMode: 'previz' | 'final'` prop. Previz omits particle effects, textures, and secondary motion. Render it at half scale for full-length timing review and sample stills at every derived `sampleFrames` entry.
4. **Review log.** A short table of findings by beat or boundary, each marked accept, retime, re-anchor, or recompose.

`[JUDGMENT]` Human review protocol, about 15 to 30 minutes for a short lesson:

1. Watch the animatic once at 1x with sound only. Write the argument as you heard it. A gap means narration or beat order failed.
2. Watch the greybox once at 1x muted. Write the argument as you saw it. A gap means the visual channel fails. This is the core "not a slideshow" test.
3. Watch at 0.5x around every landing and boundary. For each boundary, say the relation sentence out loud. If you cannot, the transition fails acceptance.
4. Point at the through-line anchor in every scene within one second of scene start. If you need to search, continuity fails.
5. Hold a finger over the next motion until you have read every on-screen label. If you cannot, the hold is too short or the label is too dense.
6. Check captions against speech at the first, middle, and last beat. Confirm no caption page crosses a transition midpoint.
7. Confirm the last scene calls back to the opening anchor configuration with the changed state, and uses the same terms.

`[JUDGMENT]` Automated checks, all run from the manifest by `buildTimeline()` or a check script:

| Check | Method | Fail condition |
|---|---|---|
| Schema validity | `ManifestSchema.parse(manifest)` in CI and in `calculateMetadata()` | Any parse error. Run a deliberately invalid fixture to prove the gate fails |
| Referential integrity | Lookup of anchor, beat, and scene ids | Unknown id, empty `anchorIds`, transition carrier ids missing from both scenes |
| Boundary alignment | Compare each scene boundary time with beat speech spans | Boundary falls inside a spoken word or inside a beat |
| Transition rules | Manifest-level equivalents of Remotion's TransitionSeries rules | Transition longer than a neighbor, adjacent transitions, transition without a `meaning` or carrier |
| Cue landing | `land = frameAt(cueWord.endMs)`, `motionStart = land - motionFrames` | `motionStart` before previous `guard`, or more than `maxCueLeadMs` before `speechStart` |
| Hold budget | `guard - lastStateChangeEnd` | Below `review.minHoldAfterLandMs`, or below a longer per-type hold for definitions and results |
| Transition scarcity | Walk transitions in order | Same decorative kind at consecutive boundaries, or a worn-out preset used without a reason |
| Caption safety | Check caption pages against boundaries, transition windows, and landings | Any page crosses a boundary midpoint or a landing frame, or any word falls outside its beat |
| Audio existence and duration | Check every file exists and measure duration with Mediabunny | Missing file, measured duration differs from manifest by more than one frame, sample rate mismatch, overlapping narration clips, trailing speech beyond composition length |
| Segment length | Sum scene durations with overlaps | Lesson exceeds the target segment limit, for example 6 minutes, without a declared split |
| Sampled stills | `renderFrames({frames: timeline.sampleFrames})` at half scale | Missing or blank frame, runtime error, console error forwarded by `onBrowserLog` |
| Hold stability | Compare stills at `land` and `guard` for each beat | Unexpected pixel change during a hold, which indicates drifting motion or a layout shift |
| Text fit and overflow | Measure with `@remotion/layout-utils` after fonts load, or DOM measurement in a dev harness | Text exceeds its box, clips, or overlaps captions or another anchor |
| Contrast | Compute contrast ratio for every text and background token pair | Below the project's accessibility threshold, for example 4.5:1 for body text |
| Anchor drift | Read anchor bounding boxes from the dev overlay at each scene boundary | Anchor moves or changes color token without a declared transition carrier |

`[JUDGMENT]` Render sample set. Render stills at these frames for every lesson: first frame of each scene, every beat `land`, every beat `guard`, every transition midpoint, the first and last frame of every transition, and the final frame. Add a half-scale greybox render for timing review and a full-scale render of one scene per act before the full render. Use `renderStill()` for single spot checks and `renderFrames({frames})` for the batch.

`[JUDGMENT]` Entry criteria for full animation, all required:

- Beat board accepted, with every beat having a declared state change or an explicit hold waiver.
- Continuity sheet reviewed, with every boundary marked accept.
- Every boundary passes the seven transition acceptance criteria from the transitions section.
- Every beat has a computed `land` within tolerance of its cue word and a hold at or above the budget.
- The muted greybox test and the sound-only animatic test both preserve the argument.
- All automated checks pass, and one human has signed off on the previz review log.

### Gaps

- No validated rubric or instrument was found for reviewing continuity in educational animation. The criteria above are design judgment built from the cited research and film practice.
- Numeric thresholds such as hold lengths, contrast ratios, and segment limits are project conventions, not findings from the cited studies.
- Automated checks can catch drift, overflow, and timing errors. They cannot judge whether an animation teaches the concept accurately or whether a transition's stated meaning is true. That requires expert review and, ideally, learner testing.
- No evidence was found on how much previz fidelity is enough to predict comprehension in the final video.
