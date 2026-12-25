# Narrative Decision-Making and Story Architecture for Technical Lesson Videos

Compiled 24 December 2026. Each key claim names its source type. Items marked "Design judgment" are inferences for lesson design, not direct experimental findings.

## Key Question 1: Which narrative structures work for explanatory lessons?

### Takeaway

Treat narrative structure as a load-bearing causal spine, not as an engagement wrapper. The best-supported structures are contrasting cases, invent-before-telling, worked examples with comparison, prediction-rich failure and repair, and a recurring case frame. Direct comparisons among the seven named structures are scarce, so the fit table below is a design synthesis grounded in adjacent evidence.

### Cited Findings

- Narrative texts are easier to understand and remember than expository texts. The pooled effect was g = 0.55 across 150 effect sizes, more than 75 samples, and more than 33,000 participants. [Mar et al., 2021, meta-analysis](https://link.springer.com/article/10.3758/s13423-020-01853-1)
- In science education, the advantage is much smaller when narrative and expository materials teach the same concepts. A 2024 preprint meta-analysis found g = 0.16 across 30 studies and 72 effect sizes, with very high heterogeneity (I² = 79%). The prediction interval included zero, and low-risk-of-bias studies gave a non-significant g = 0.06. [Tobler et al., 2024, preprint meta-analysis](https://doi.org/10.31219/osf.io/ev6gd)
- Story type moderated that result. Scientist-centered stories averaged g = 0.35, personal stories g = 0.17, and fictional stories g = -0.16. Understanding outcomes averaged g = 0.23, recall g = 0.13, and transfer g = 0.02. In the 11 studies with delayed tests, narrative averaged g = 0.30. [Tobler et al., 2024, preprint meta-analysis](https://doi.org/10.31219/osf.io/ev6gd)
- A narrative frame helped sustain learning in a 15-minute instructional video, but only with emotionally designed visuals. The study used 128 tenth graders and three five-minute sections. Emotional design without a narrative frame reduced learning in the final section. [Endres et al., 2024, randomized experiment](https://doi.org/10.1016/j.learninstruc.2024.101962)
- Prior knowledge changed the better structure. Students with low prior knowledge did best with narrative-embedded content. Students with higher prior knowledge did best when a narrative prepared them for expository instruction. [Tobler et al., 2024, randomized text experiment](https://doi.org/10.1016/j.learninstruc.2024.101944)
- Analyzing contrasting cases before a lecture helped college students make better predictions one week later. The comparison beat reading about the distinctions, summarizing a text, and analyzing cases without a lecture. [Schwartz & Bransford, 1998, three classroom studies](https://doi.org/10.1207/s1532690xci1604_4)
- Inventing with contrasting cases before being told the rule improved transfer more than tell-and-practice. It worked for both low- and high-achieving eighth graders, while word-problem performance was equal. [Schwartz et al., 2011, two experiments](https://doi.org/10.1037/a0025140)
- Solving ill-structured problems before instruction produced poor initial solutions but better near and far transfer than solving well-structured problems first. The study used 309 eleventh graders. [Kapur, 2008, randomized experiment](https://doi.org/10.1080/07370000802212669)
- Worked examples are highly effective for initial skill acquisition. They reduce problem-solving load and support later transfer when learners explain and compare examples. [Renkl, 2014, theoretical review](https://doi.org/10.1111/cogs.12086)
- Passive algorithm visualization often had no learning advantage. Across 24 controlled experiments, results were mixed and active prediction, what-if analysis, and programming were more effective. [Hundhausen et al., 2002, meta-study](https://doi.org/10.1006/jvlc.2002.0237)
- A predict-run-investigate-modify-make sequence improved programming posttest scores in a non-randomized trial with 493 students in 13 schools. The advantage was small (r = 0.13). [Sentance et al., 2019, quasi-experiment](https://doi.org/10.1080/08993408.2019.1608781)
- Subgoal labels on worked examples improved programming quizzes (d = 0.44) and reduced failure and withdrawal. Average exam scores did not differ significantly. Sections were not randomly assigned. [Margulieux et al., 2020, quasi-experiment](https://link.springer.com/article/10.1186/s40594-020-00222-7)
- Heroic discovery stories can teach false ideas about science. A rhetorical analysis of Mendel, Kettlewell, Fleming, Semmelweis, and Harvey describes monumentality, idealization, sharpening, leveling, and inevitable plotlines. Error-and-recovery stories can better show how science works. [Allchin, 2003, historical and rhetorical analysis](https://doi.org/10.1002/sce.10055)

### Inferences

Design judgment. The structures below are spines, not genres. One lesson can combine them, for example a question hook, a contrasting-case middle, and a worked-example finish. Costs are real, so choose the lightest spine that serves the learning objective.

| Structure | Source of tension | Strengths | Costs and failure modes | Best first fits |
|---|---|---|---|---|
| Question-driven inquiry | An unanswered why or how question, tested by prediction | Focuses attention, activates prior knowledge, supports transfer when followed by explicit instruction | Open inquiry overloads novices, uncorrected errors persist, and prequestions help mainly the content they target | Physics, systems, statistics, algorithms |
| Mystery or puzzle | A hidden cause, rule, or culprit revealed by clues | Strong curiosity, sustained attention, natural causal inference | Artificial withholding, guessing the author's mind, weak link to formal definitions, persuasion without justification | Debugging, anomaly detection, data forensics, math puzzles |
| Historical discovery | A real anomaly, failed experiment, or competing explanation | Relevance, scientist-centered stories performed best in meta-analysis, can model reasoning and error recovery | Lone-genius myth, hindsight inevitability, false eureka moments, biographical detail that becomes seductive | Concepts with strong documented experiments and disputes |
| Design challenge | Constraints conflict and a plausible design fails a requirement | Makes criteria and tradeoffs explicit, creates a need for the method, supports transfer | High setup load, novices stall, story can overwhelm the criteria | Engineering, systems, algorithms, programming, study design |
| Failure and repair | A plausible method or model fails on a concrete case | Surfaces misconceptions, creates prediction and feedback, mirrors debugging | Errors can be learned if not contrasted and repaired, low-prior-knowledge viewers need support | Programming, algorithms, statistics, systems, proof errors |
| Worked example | How the steps reach the goal and why each move is warranted | Strong evidence for initial skill acquisition, lowers extraneous load, supports self-explanation and comparison | Passive viewing if not paired with explanation and practice, weak for experts, little dramatic pull | Proofs, procedures, programming patterns, algorithm tracing |
| Conceptual contrast | Near-miss cases differ on one hidden feature | Creates a "time for telling" and improves deep structure and transfer | Cases may differ on the wrong feature, needs explicit instruction after exploration | Definitions, math concepts, statistics, semantics, model boundaries |
| Recurring case frame | One evolving case shows why the content matters | Sustains interest and learning in longer video when tightly integrated with content | Can become a seductive detail, can distort typicality, can outlive its usefulness | Multi-part applied lessons that need one through-line |

Design rules:

1. Start from the learning outcome and prior knowledge, not from the story genre. Use Tobler's prior-knowledge split and the expertise-reversal finding as gates. [Tobler et al., 2024](https://doi.org/10.1016/j.learninstruc.2024.101944) [Kalyuga et al., 2003, review](https://doi.org/10.1207/S15326985EP3801_4)
2. For novices facing high element interactivity, provide worked examples or structured contrasts before open problems. Add explicit telling after exploration. [Renkl, 2014](https://doi.org/10.1111/cogs.12086) [Schwartz et al., 2011](https://doi.org/10.1037/a0025140)
3. For viewers with relevant prior knowledge, open with a problem, failed prediction, or short story as activation. Move quickly to explicit instruction. [Tobler et al., 2024](https://doi.org/10.1016/j.learninstruc.2024.101944)
4. Default to real scientist stories, personal cases, or real failures. Use a fictional story only when its structure maps tightly to the target concept. [Tobler et al., 2024](https://doi.org/10.31219/osf.io/ev6gd)
5. Choose one spine and reuse it. A recurring case is usually safer than a new character or scenario in every segment.
6. Make every narrative element participate in the explanation. Apply the removal test from Key Question 7 to every scene and example.
7. Add active moments to every structure: predict, compare, trace, explain, or apply. Narrative exposure alone is not enough. [Hundhausen et al., 2002](https://doi.org/10.1006/jvlc.2002.0237) [Fyfield et al., 2022, systematic review](https://doi.org/10.14742/ajet.7296)
8. Do not force three acts. Documentary craft and the evidence both allow question-led, essayistic, or cumulative structures. [Bernard, 2022, documentary craft excerpt](https://api.pageplace.de/preview/DT0400.9781000588576_A42846133/preview-9781000588576_A42846133.pdf)

### Gaps

- No head-to-head randomized trial compares these seven structures in technical lesson videos.
- Most narrative-versus-expository studies use text, science topics, and immediate posttests. Delayed transfer in video is understudied.
- Evidence on fictional stories is mostly null or negative, but moderators are poorly mapped.
- Direct evidence is thin for advanced mathematical proof, systems mechanisms, and algorithm explanation.

## Key Question 2: What do hook, inciting incident, rising action, climax, and resolution mean in a lesson that must teach accurately?

### Takeaway

Translate each film beat into a change in the viewer's knowledge state. The hook opens a precise gap. The inciting incident makes the gap concrete and sets the promised payoff. Rising action narrows the answer. Climax states and justifies the insight. Resolution consolidates it. The ending sends the viewer to use it. A beat earns its place only when removing it breaks the question-answer chain or a learning outcome.

### Cited Findings

- Curiosity arises from a perceived gap in knowledge or understanding. It can be triggered by a question, a violated expectation, or partial information. It is aversive, transient, and tends to disappoint when satisfied. [Loewenstein, 1994, theoretical review](https://doi.org/10.1037/0033-2909.116.1.75)
- Questions asked before study strongly improved learning of the questioned material (g = 0.54, k = 97). They did not improve learning of other, non-questioned material (g = 0.04, k = 91). [Guessing as a learning intervention, 2023, meta-analysis](https://link.springer.com/article/10.3758/s13423-023-02353-8)
- Pretesting improved later memory in five experiments with 1,573 participants. It outperformed posttesting overall and worked across test formats and retention intervals. [Pan & Sana, 2021, five experiments](https://doi.org/10.1037/xap0000345)
- Analyzing contrasting cases before being told the principle prepared learners to understand the explanation. The authors call this a "time for telling." [Schwartz & Bransford, 1998](https://doi.org/10.1207/s1532690xci1604_4)
- Inventing a method with contrasting cases before instruction improved transfer over telling first. Explicit instruction still followed the invention phase. [Schwartz et al., 2011](https://doi.org/10.1037/a0025140)
- Productive failure improved transfer only after learners struggled with an ill-structured problem and then received instruction. Initial solutions were poor. [Kapur, 2008](https://doi.org/10.1080/07370000802212669)
- Studying correct and incorrect examples can help, but low-prior-knowledge learners need extra support. Self-explanation and comparison are common active ingredients. [Renkl, 2014](https://doi.org/10.1111/cogs.12086)
- Narrative comprehension builds an integrated situation model. The event-indexing model discussed in this review treats events as indexed by time, space, causality, intentionality, and agent. [Zwaan & Radvansky, 1998, review](https://doi.org/10.1037/0033-2909.123.2.162)
- Coherence, segmenting, learner control, shorter video, and integration of learning activities had strong support across 113 instructional-video papers. Segmenting was positive in 10 of 12 studies, and added learning activities were positive in 7 of 7 studies. [Fyfield et al., 2022, systematic review](https://doi.org/10.14742/ajet.7296)
- The coherence principle held in 13 of 14 comparisons, with a median effect size of d = 0.97. Concise presentations beat versions with extraneous words, pictures, sounds, or music. [Mayer, Multimedia Learning chapter, synthesis](https://www.cambridge.org/core/books/abs/multimedia-learning/coherence-principle/4E80B70CB76E2166B76E5653EBDE7D3E)
- Seductive details, defined as interesting but irrelevant information, reduced retention and transfer. Across 39 effects in Rey's review, retention averaged d = 0.30 and transfer d = 0.48. The review counted 11 supporting studies, 13 mixed, and 15 not supporting. [Rey, 2012, meta-analysis](https://eric.ed.gov/?id=EJ986386) [Tislar & Steelman, 2021, review of effect sizes](https://pmc.ncbi.nlm.nih.gov/articles/PMC8442593/)
- A later meta-analysis found an average seductive-details effect of g = -0.33. The effect was larger for learners with low prior knowledge (-0.52 vs. -0.24) and on open-ended tests. [Sundararajan & Adesope, 2020, meta-analysis](https://link.springer.com/article/10.1007/s10648-020-09522-4) [Author summary](https://www.aft.org/ae/fall2020/sundar)
- A 2026 multi-level meta-analysis found a smaller average effect (g = -0.16) across 177 effect sizes from 50 studies. The effect was mediated mainly by extraneous cognitive load. [Seductive Details, Cognitive Load, and Learning Outcomes, 2026, meta-analysis](https://link.springer.com/article/10.1007/s10648-025-10099-z)
- Performance during instruction is an unreliable index of durable learning. Learners often mistake fluent performance for understanding. [Soderstrom & Bjork, 2015, integrative review](https://doi.org/10.1177/1745691615569000)
- In screenwriting craft, the inciting incident upsets the balance of the protagonist's world. It raises a "Major Dramatic Question" and projects an "Obligatory Scene" that the audience expects to see. [McKee, 1997, screenwriting craft](https://archive.org/stream/RobertMcKeeStorypdf/Robert%20McKee%20-%20Story%20%28pdf%29_djvu.txt)
- Documentary craft distinguishes arrangement from invention. Nonfiction may not take artistic license with truth. Tension should come from the material, not from artificial conflict. [Bernard, 2022, documentary craft excerpt](https://api.pageplace.de/preview/DT0400.9781000588576_A42846133/preview-9781000588576_A42846133.pdf)
- Narrative transportation reduces detection of false notes in a story. Highly transported readers found fewer false notes than less-transported readers. [Green & Brock, 2000, four experiments](https://doi.org/10.1037/0022-3514.79.5.701)

### Inferences

Design judgment. This brief separates the hook from the inciting incident for lesson planning. In a short video they can be the same beat.

| Beat | Meaning in a teaching lesson | Earns its place when | Cut or rewrite when |
|---|---|---|---|
| Hook | First attention event: a surprising result, failed prediction, contradiction, or concrete question | It points at the core objective, and the viewer can state the question it opens | It is trivia, biography, or a "did you know" fact unrelated to the payoff |
| Inciting incident | The problem, demonstration, or case that makes the question concrete and launches the lesson | It creates a specific question and a clear promise of what the lesson will reveal | The question could be asked without the scene, or the scene delays the real problem |
| Rising action | Two to four complications that narrow the answer or add a necessary condition | Each beat changes the viewer's model, rules out a candidate, or resolves a subquestion | It repeats an example, introduces a new character, or adds an interesting tangent |
| Climax or insight | The explicit answer to the opening question: the key step, invariant, mechanism, or proof idea | It answers the exact opening question and justifies the answer rather than asserting it | It is a plot twist, a new fact not set up earlier, or an appeal to authority |
| Resolution | Consequences of the insight: restate the principle, connect it, and show where it applies | The viewer can explain the answer and separate it from nearby errors | It only repeats the plot or introduces new complications after the answer |
| Ending | Final exit state: one-sentence takeaway, a retrieval or transfer task, and an optional next question | The viewer produces or applies the idea rather than only recognizing it | It withholds the core answer for a later video or ends on a teaser unrelated to the objective |

How each beat earns its place:

1. Hook: passes when the opening anomaly is the same concept the climax resolves. A hook that asks about a side detail will focus attention on that side detail. [Guessing as a learning intervention, 2023](https://link.springer.com/article/10.3758/s13423-023-02353-8)
2. Inciting incident: passes when it makes the central question unavoidable. In a lesson, the disrupted status quo is usually a naive model, failed prediction, or design constraint.
3. Rising action: passes when every complication is causally connected to the question. Use situation-model continuity: time, space, causality, intentionality, and agent. [Zwaan & Radvansky, 1998](https://doi.org/10.1037/0033-2909.123.2.162)
4. Climax or insight: the lesson's "obligatory scene." If the lesson promises to explain why a method works, the explanation must appear on screen. [McKee, 1997](https://archive.org/stream/RobertMcKeeStorypdf/Robert%20McKee%20-%20Story%20%28pdf%29_djvu.txt)
5. Resolution: must include explicit consolidation. After emotional engagement or narrative transport, return the viewer to evidence, assumptions, and limits. [Green & Brock, 2000](https://doi.org/10.1037/0022-3514.79.5.701) [Dahlstrom, 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/)
6. Ending: must test learning, not just close the story. A feeling of resolution is not evidence of durable learning. [Soderstrom & Bjork, 2015](https://doi.org/10.1177/1745691615569000)

Practical beat rules:

- Do not put a cliffhanger before a necessary definition or the core explanation.
- Keep the opening promise bounded. One lesson answers one main question.
- Make the climax the place where the name and definition of the concept land, if the lesson is organized around discovery.
- Use the ending for retrieval, transfer, or a boundary case. Do not introduce a new twist in the last thirty seconds.
- Keep the number of complications small. Each additional complication adds working-memory load. [Sweller et al., 2019, review](https://link.springer.com/article/10.1007/s10648-019-09465-5)

### Gaps

- No experimental literature directly tests an "inciting incident" or "climax" in instructional video. This beat framework is a translation from curiosity research, narrative comprehension, worked-example research, and craft practice.
- The best hook length, number of complications, and placement of the insight in a video are unknown.

## Key Question 3: Which decisions must be made before writing the script?

### Takeaway

Decide ten things before drafting: learner and prior knowledge, learning objective, central question, promise and payoff, stakes, starting misconception or obstacle, narrative structure, discovery and definition order, scope and segment map, and fidelity rules. These choices determine whether narrative organizes the content or merely decorates it. Most are design judgments informed by research on prior knowledge, coherence, curiosity, and persuasion.

### Cited Findings

- In screenwriting craft, the inciting incident should raise a Major Dramatic Question and imply the scene the audience must see. The story's spine is the sustained pursuit of the goal. [McKee, 1997, screenwriting craft](https://archive.org/stream/RobertMcKeeStorypdf/Robert%20McKee%20-%20Story%20%28pdf%29_djvu.txt)
- In documentary craft, a story may begin as an idea, hypothesis, or series of questions. Structure is an arrangement of factual material, not a license to invent. Tension should come from within the material. [Bernard, 2022, documentary craft excerpt](https://api.pageplace.de/preview/DT0400.9781000588576_A42846133/preview-9781000588576_A42846133.pdf)
- Prior knowledge moderated which narrative design worked best. Low-prior-knowledge students learned best with narrative-embedded content. Higher-prior-knowledge students learned best when a narrative preceded expository instruction. [Tobler et al., 2024, randomized experiment](https://doi.org/10.1016/j.learninstruc.2024.101944)
- Instructional techniques that help novices can lose effectiveness or become harmful for more experienced learners. This is the expertise reversal effect. [Kalyuga et al., 2003, review](https://doi.org/10.1207/S15326985EP3801_4)
- A recurring, value-evoking narrative frame helped sustain learning in a 15-minute video when combined with emotional audiovisual design. Without the frame, emotional design reduced sustained learning. [Endres et al., 2024, randomized experiment](https://doi.org/10.1016/j.learninstruc.2024.101962)
- The benefit of a prequestion was specific to the questioned content (g = 0.54) and did not generalize to other content (g = 0.04). The central question must therefore match the core objective. [Guessing as a learning intervention, 2023, meta-analysis](https://link.springer.com/article/10.3758/s13423-023-02353-8)
- Working memory is limited, and element interactivity raises intrinsic load. Extraneous demands compete with the processing needed to build schemas. Scope and sequencing are therefore load decisions, not only editorial choices. [Sweller et al., 2019, review](https://link.springer.com/article/10.1007/s10648-019-09465-5)
- Worked examples and comparison support initial skill learning, but self-explanation and comparison usually need prompting. Discovery order should include explicit moments for comparing cases and explaining why steps make sense. [Renkl, 2014](https://doi.org/10.1111/cogs.12086)
- Segmenting and embedded learning activities improved learning in instructional-video research. Segment length and activity placement should be planned before scripting. [Fyfield et al., 2022, systematic review](https://doi.org/10.14742/ajet.7296)
- Curiosity is triggered by a perceived information gap and is transient. A useful gap must be specific and closeable within the lesson. [Loewenstein, 1994](https://doi.org/10.1037/0033-2909.116.1.75)

### Inferences

Design judgment. Make these decisions in this order. The order is a backward chain from outcome to opening.

| Early decision | What to write before scripting | Default rule |
|---|---|---|
| 1. Learner and prior knowledge | Intended viewer, prerequisite skills, likely misconceptions, novice, mixed, or expert | Novices get pre-training or worked examples first. Experts get problem-first activation. |
| 2. Learning objective | Observable outcome: recall, explain, apply, or transfer | Pick one primary outcome and one transfer check. Do not promise all four. |
| 3. Central question | One viewer-facing question the lesson answers | Use one sentence with one question mark. Split compound questions into separate lessons. |
| 4. Promise and payoff | One-sentence promise plus the exact "obligatory scene" that delivers it | Payoff must answer the central question on screen. Never reserve it for a later lesson. |
| 5. Stakes and value | Why the answer matters, to whom, and for what decision or capability | State a practical, intellectual, or design consequence. Avoid generic "this is important." |
| 6. Starting state and obstacle | Naive expectation, failed method, conflicting cases, or design constraint | Use a real conceptual or practical obstacle, not a character quarrel. |
| 7. Narrative structure | Chosen spine and reason. Name one rejected alternative and why. | Pick the lightest structure that serves the objective and prior knowledge. |
| 8. Discovery and definition order | Subquestions, concepts, pre-trained terms, and what is held back | Define terms needed to reason. Delay only the names and formal labels that the insight will earn. |
| 9. Scope and segment map | Three to six segments with question, content, and viewer activity for each | Each segment has one job. Keep a cut list of interesting but out-of-scope material. |
| 10. Emotional arc and fidelity rules | Sequence of epistemic states plus real, simplified, composite, and analogy labels | Aim for curiosity, effort, surprise, insight, and agency. Never invent quotes, eureka moments, or villains. |

Backward-chain procedure:

1. Write the objective as "After watching, the viewer can ..." in one sentence.
2. Write the central question and the payoff statement. If the payoff needs two sentences, cut scope.
3. List the obstacles that must be overcome to reach the payoff. Cut any obstacle that does not block the payoff.
4. Choose the structure from Key Question 1 that matches the obstacles and prior knowledge.
5. Write the inciting incident and the opening hook that lead into the first obstacle.
6. Map the concepts and definitions onto the obstacle sequence.
7. Set the segment boundaries and the active check in each segment.
8. Only then write the script.

Stop rule: if the designer cannot state the central question, the payoff, and the final transfer task in three sentences, the lesson is not ready to script.

### Gaps

- No validated decision record or instrument exists for pre-script narrative design in educational video. The table synthesizes craft practice and adjacent research.
- Evidence does not specify optimal segment counts or durations for technical lesson videos.

## Key Question 4: What does evidence from multimedia learning, narrative comprehension, cognitive load, coherence, and seductive details say about story in instruction?

### Takeaway

Narrative can improve comprehension, memory, and sustained interest when it organizes causal information and gives content value. It can also overload working memory, distract through interesting irrelevance, and persuade through false inevitability or single cases. Average effects are conditional and often small. Use narrative as an organizing scaffold, not as an entertainment layer.

### Cited Findings

**Narrative can help**

- Narrative texts show a large comprehension and memory advantage over expository texts (g = 0.55, more than 33,000 participants). This compares narrative and expository texts, often stories versus essays, rather than matched science instruction. [Mar et al., 2021, meta-analysis](https://link.springer.com/article/10.3758/s13423-020-01853-1)
- When narrative and expository texts teach the same science concepts, the pooled advantage drops to g = 0.16. Scientist and personal stories were positive, and fictional stories were negative. [Tobler et al., 2024, preprint meta-analysis](https://doi.org/10.31219/osf.io/ev6gd)
- A narrative frame maintained situational interest and improved learning in the final section of a 15-minute video. The frame had to recur across examples. [Endres et al., 2024](https://doi.org/10.1016/j.learninstruc.2024.101962)
- Narratives can increase comprehension, interest, and engagement with science for nonexpert audiences. They also link events causally and make conclusions feel inevitable. [Dahlstrom, 2014, review perspective](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/)
- Contrasting cases, invent-before-telling, productive failure, worked examples with comparison, active prediction, and practice activities have direct evidence behind them. [Schwartz & Bransford, 1998](https://doi.org/10.1207/s1532690xci1604_4) [Schwartz et al., 2011](https://doi.org/10.1037/a0025140) [Kapur, 2008](https://doi.org/10.1080/07370000802212669) [Renkl, 2014](https://doi.org/10.1111/cogs.12086) [Hundhausen et al., 2002](https://doi.org/10.1006/jvlc.2002.0237) [Fyfield et al., 2022](https://doi.org/10.14742/ajet.7296)

**Coherence and seductive details**

- Seductive details are interesting but irrelevant information not needed for the learning objective. Earlier studies found lower retention and transfer when they were added. [Rey, 2012, meta-analysis](https://eric.ed.gov/?id=EJ986386)
- A meta-analysis of 68 comparisons found an average effect of g = -0.33. The harm was larger for low-prior-knowledge learners (-0.52 vs. -0.24) and for open-ended questions. [Sundararajan & Adesope, 2020, meta-analysis](https://link.springer.com/article/10.1007/s10648-020-09522-4) [Author summary](https://www.aft.org/ae/fall2020/sundar)
- The effect is heterogeneous. One review reports 11 of 39 studies supporting it, 13 mixed, and 15 not supporting it. It also notes publication bias and methodological confounds. [Tislar & Steelman, 2021, review](https://pmc.ncbi.nlm.nih.gov/articles/PMC8442593/)
- A 2026 multi-level meta-analysis of 177 effect sizes from 50 studies found a smaller average effect (g = -0.16). The negative effect was mediated mainly by extraneous cognitive load. [Seductive Details, Cognitive Load, and Learning Outcomes, 2026, meta-analysis](https://link.springer.com/article/10.1007/s10648-025-10099-z)
- A 2023 experiment with 247 participants supported diversion over disruption. Learners who saw seductive details as more relevant spent more time on them and recalled less. An irrelevance prompt reduced perceived relevance and improved recall. [Seductive details hamper learning even when they do not disrupt, 2023, experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC10176302/)
- The coherence principle held in 13 of 14 comparisons of concise versus expanded multimedia lessons. The median effect size was d = 0.97. [Mayer, Multimedia Learning chapter, synthesis](https://www.cambridge.org/core/books/abs/multimedia-learning/coherence-principle/4E80B70CB76E2166B76E5653EBDE7D3E)
- An overview of 29 reviews covering 1,189 studies and 78,177 participants found significant positive effects for coherence and removing seductive details, signaling, segmenting, and personalization. Good design mattered more for complex materials and system-paced settings. [Noetel et al., 2022, meta-meta-analysis](https://journals.sagepub.com/doi/10.3102/00346543211052329)

**Video and cognitive load**

- Across 113 instructional-video papers, coherence, segmenting, learner control, shorter video, and embedded learning activities had strong support. Redundancy and modality effects were inconsistent in video. [Fyfield et al., 2022, systematic review](https://doi.org/10.14742/ajet.7296)
- Working memory holds only a few novel interacting elements at once. Intrinsic load comes from element interactivity. Extraneous load comes from poor design and distractions. [Sweller et al., 2019, review](https://link.springer.com/article/10.1007/s10648-019-09465-5)
- Guidance that helps novices can be redundant and harmful for experts. Prior knowledge changes what counts as useful narrative support. [Kalyuga et al., 2003, review](https://doi.org/10.1207/S15326985EP3801_4)

**Narrative comprehension and persuasion**

- Comprehension builds an integrated situation model across time, space, causality, intentionality, and agency. Causal and goal continuity help the mind connect events. [Zwaan & Radvansky, 1998, review](https://doi.org/10.1037/0033-2909.123.2.162)
- Narrative transportation lowers detection of false notes. Highly transported readers found fewer false notes than less-transported readers. [Green & Brock, 2000, four experiments](https://doi.org/10.1037/0022-3514.79.5.701)
- Narratives need not justify claims in the way arguments do. Their causal structure makes outcomes feel inevitable, and exemplification pulls judgment toward specific cases. [Dahlstrom, 2014, review perspective](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/)
- Narrative thinking gives single cases and anecdotes heavy weight and is a default mode of thought. When the goal is scientific reasoning, narrative can be counterproductive unless it models reasoning itself. [Dahlstrom & Scheufele, 2018, perspective](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.2006720)
- Fluent performance during instruction is not a reliable sign of durable learning. Learners often misread ease and clarity as understanding. [Soderstrom & Bjork, 2015, review](https://doi.org/10.1177/1745691615569000)
- Heroic historical stories can create myth-conceptions about science. They inflate discovery, hide failed paths, and make outcomes look inevitable. [Allchin, 2003, rhetorical analysis](https://doi.org/10.1002/sce.10055)

### Inferences

Design judgment. Narrative is more likely to help when it carries the causal structure and when it is tightly integrated with explicit teaching.

| Narrative is more likely to help when ... | Narrative is more likely to hurt when ... |
|---|---|
| The content is causal, sequential, or mechanism-like, so events and explanation share a spine | The story is a separate layer that pauses the explanation |
| A recurring case gives meaning and value to abstract material | New characters, places, and subplots compete with technical terms |
| The viewer is a relative novice who needs a concrete anchor | The viewer is an expert who must wade through redundant context |
| The narrative sets up a question that targets the core objective | The hook or mystery targets a side detail that is not tested |
| Cases recur and are compared, so viewers abstract the deep structure | One vivid case is treated as typical of a population |
| The lesson returns to evidence, definitions, and limits after the story | Transport makes a weak or oversimplified claim feel settled |
| The story shows error, revision, and reasoning | The story turns discovery into a lone-genius eureka moment |
| Emotional design and narrative frame support each other | Emotional visuals or music appear without a frame that gives them value |

Three working rules:

1. Integration rule: every narrative element must be used again in the explanation. If it never re-enters, cut it.
2. Evidence-return rule: after the narrative high point, restate the claim, evidence, assumptions, and limits in plain terms.
3. Prior-knowledge rule: when in doubt, give novices more explicit structure and experts more problem-first structure.

Counterexamples to keep in view:

- Narrative is not automatically beneficial in science instruction. The pooled effect is small, and fictional stories averaged negative in one meta-analysis. [Tobler et al., 2024](https://doi.org/10.31219/osf.io/ev6gd)
- Interesting additions are not always harmful. Seductive-detail effects are heterogeneous, and a recent meta-analysis found a small average effect. Use a removal test rather than a blanket ban on affect. [Tislar & Steelman, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8442593/) [2026 meta-analysis](https://link.springer.com/article/10.1007/s10648-025-10099-z)
- Emotional design without a narrative frame reduced sustained learning in one video experiment. [Endres et al., 2024](https://doi.org/10.1016/j.learninstruc.2024.101962)
- Passive viewing of a clear visualization often fails. Activity matters more than visual polish. [Hundhausen et al., 2002](https://doi.org/10.1006/jvlc.2002.0237)

### Gaps

- Long-term retention and transfer from narrative lesson videos are understudied.
- Most studies use short texts or short videos and immediate posttests.
- Mediation by transportation and cognitive load is often tested with self-report measures, so causal pathways remain uncertain.
- The interaction between narrative strength, prior knowledge, and seductive-detail load is not well mapped.

## Key Question 5: How can a lesson create genuine intellectual tension without fake drama, delaying necessary definitions, or using a misleading story?

### Takeaway

Make tension from a precise conceptual discrimination, not from withheld facts or invented conflict. Set up a plausible expectation. Break it with a real case, constraint, or near miss. Let the viewer feel the need for a distinction, then supply the definition or method when it resolves the tension. Close the loop explicitly and honestly.

### Cited Findings

- Curiosity comes from a perceived knowledge gap. Violated expectations, questions, and partial information can trigger it. It is aversive and transient, so gaps should be resolved rather than stretched. [Loewenstein, 1994](https://doi.org/10.1037/0033-2909.116.1.75)
- Analyzing contrasting cases creates differentiated knowledge and a "time for telling." Learners are prepared to understand a principle after they notice the distinctions. [Schwartz & Bransford, 1998](https://doi.org/10.1207/s1532690xci1604_4)
- Inventing with contrasting cases before instruction improved transfer over telling first. Both low- and high-achieving students benefited, and explicit telling still followed. [Schwartz et al., 2011](https://doi.org/10.1037/a0025140)
- Productive failure improved transfer after learners struggled with ill-structured problems, even though their early solutions were poor. [Kapur, 2008](https://doi.org/10.1080/07370000802212669)
- Worked examples reduce load during initial skill learning. Studying errors helps, but low-prior-knowledge learners need extra support to interpret them. [Renkl, 2014](https://doi.org/10.1111/cogs.12086)
- Prequestions strongly improved learning of the questioned content (g = 0.54) but not other content (g = 0.04). A tension question must therefore ask about the target concept. [Guessing as a learning intervention, 2023, meta-analysis](https://link.springer.com/article/10.3758/s13423-023-02353-8)
- Pretesting can improve memory relative to no testing and can outperform posttesting in expository passages. Correct-answer feedback still matters for tested content. [Pan & Sana, 2021](https://doi.org/10.1037/xap0000345) [Prequestioning and pretesting review, 2023](https://link.springer.com/article/10.1007/s10648-023-09814-5)
- Error-and-recovery narratives can illustrate the nature of science better than flawless discovery myths. [Allchin, 2003](https://doi.org/10.1002/sce.10055)
- Nonfiction storytelling cannot take artistic license with truth. Tension should come from the material rather than artificial conflict. [Bernard, 2022](https://api.pageplace.de/preview/DT0400.9781000588576_A42846133/preview-9781000588576_A42846133.pdf)
- Narrative causal structure can make conclusions seem inevitable, and narrative persuasion can work without explicit justification. [Dahlstrom, 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/) [Green & Brock, 2000](https://doi.org/10.1037/0022-3514.79.5.701)

### Inferences

Design judgment. Use this protocol to build tension from the content itself.

1. Name the exact discrimination the viewer must make.
2. State the plausible naive expectation in the viewer's words.
3. Show one case that breaks the expectation without tricks.
4. Ask one question that targets the core concept.
5. Let the viewer predict before revealing the result.
6. Give only the information needed to reason, and pre-train necessary terms.
7. Add complications that each rule out one candidate explanation.
8. Name and define the concept when it resolves the tension.
9. Show the reasoning and boundary conditions explicitly.
10. Apply the concept to a new case, then state what the story simplified.

Definition timing rules:

- Define early when the viewer needs the term to understand the problem. [Sweller et al., 2019](https://link.springer.com/article/10.1007/s10648-019-09465-5)
- Define early for novices facing high element interactivity. Use pre-training or a worked example. [Renkl, 2014](https://doi.org/10.1111/cogs.12086) [Kalyuga et al., 2003](https://doi.org/10.1207/S15326985EP3801_4)
- Delay the name, not the operational meaning. Use a placeholder such as "the quantity that stays fixed across both runs" until the insight earns the formal term.
- Use a discovery-and-telling sequence only when viewers have enough prior knowledge to compare the cases. Tell explicitly after the discovery phase. [Schwartz et al., 2011](https://doi.org/10.1037/a0025140)
- Never make the viewer guess an arbitrary name. Tension should come from a distinction, not from vocabulary recall.

Honest-drama rules:

- Use evidentiary obstacles: failed predictions, counterexamples, near misses, scale changes, adversarial inputs, resource limits, and conflicting data.
- Do not invent quotes, composite events presented as real, lone heroes, or eureka moments. [Bernard, 2022](https://api.pageplace.de/preview/DT0400.9781000588576_A42846133/preview-9781000588576_A42846133.pdf) [Allchin, 2003](https://doi.org/10.1002/sce.10055)
- Include failed paths, collaborators, and disagreement when they explain the concept or the nature of the field. [Allchin, 2003](https://doi.org/10.1002/sce.10055)
- Label a composite or analogy. State the mapping and the point where it breaks. [Dahlstrom, 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/)
- Keep the emotional arc tied to epistemic progress. A useful arc is curiosity, productive confusion, effort, surprise, insight, and agency.
- Keep confusion brief and answerable. If a segment adds confusion without progress, stop and clarify.

Tension blacklist:

- Riddle hooks that withhold a simple definition.
- "Wait for it" delays before the central explanation.
- Mystery-box formatting around plain factual content.
- Invented villains, deadlines, or disaster stakes.
- Personal conflict between characters that does not change the technical analysis.
- Questions that ask viewers to guess the author's preferred term.
- Fake surprises where the result was never in doubt.
- Withholding core answers for a sequel video.

### Gaps

- No direct randomized trials test definition timing or dramatic withholding in explanatory video.
- The optimal duration and intensity of confusion are unknown and likely depend on prior knowledge and task complexity.

## Key Question 6: How should narrative decisions vary by topic type?

### Takeaway

Match the narrative spine to the content's native causal structure. Abstract math and proof need necessity and contrast. Algorithms need state change and prediction. Systems mechanisms need entity-activity causal chains. Programming needs executable artifacts and prediction-repair cycles. Statistics needs decision context plus distributions and comparison, not single anecdotes. Evidence is strongest for worked examples, prediction, contrasting cases, and active use. It is weakest for fictional framing in abstract domains.

### Cited Findings

**Math and proof**

- Worked examples are effective for initial skill acquisition. Self-explanation, comparison, and studying errors with support improve learning. [Renkl, 2014, theoretical review](https://doi.org/10.1111/cogs.12086)
- Instructional support that helps novices can become redundant or harmful for experts. [Kalyuga et al., 2003, review](https://doi.org/10.1207/S15326985EP3801_4)
- A 2025 systematic review of 47 digital-storytelling studies in mathematics education reported benefits for reasoning, motivation, and engagement. It also noted small-scale and short-term designs that limit generalizability. [Deslis et al., 2025, systematic review](https://www.mdpi.com/2227-7102/15/11/1548)
- A 2018 meta-analysis of 17 storytelling studies in early-childhood and elementary mathematics reported a very large effect (d = 1.72). It does not establish effects for advanced mathematics or proof. [Hwang & Oh, 2018, meta-analysis](https://doi.org/10.30528/jolss.2018.8.2.006)

**Algorithms**

- Across 24 controlled experiments, algorithm visualization produced mixed results. Passive viewing rarely helped. Prediction exercises, what-if analysis, and programming exercises were more effective. [Hundhausen et al., 2002, meta-study](https://doi.org/10.1006/jvlc.2002.0237)
- The same review concluded that how students use a visualization mattered more than what the visualization showed. [Hundhausen et al., 2002](https://doi.org/10.1006/jvlc.2002.0237)

**Systems mechanisms**

- Mechanisms are entities and activities organized to produce regular changes from set-up to termination. A mechanistic explanation shows how the phenomenon is produced. [Machamer et al., 2000, philosophy of science](https://doi.org/10.1086/392759)
- Situation-model research indexes events by time, space, causality, intentionality, and agent. Causal and goal continuity support comprehension. [Zwaan & Radvansky, 1998, review](https://doi.org/10.1037/0033-2909.123.2.162)
- Element interactivity makes many-component mechanisms load-heavy for novices. Pre-training and segmentation help. [Sweller et al., 2019](https://link.springer.com/article/10.1007/s10648-019-09465-5)

**Programming**

- A predict-run-investigate-modify-make sequence improved posttest scores in a non-randomized trial with 493 students. [Sentance et al., 2019, quasi-experiment](https://doi.org/10.1080/08993408.2019.1608781)
- Subgoal labels improved quiz scores (d = 0.44) and reduced failure and withdrawal, with no significant average exam gain. [Margulieux et al., 2020, quasi-experiment](https://link.springer.com/article/10.1186/s40594-020-00222-7)
- Worked examples with self-explanation and comparison support initial skill learning. [Renkl, 2014](https://doi.org/10.1111/cogs.12086)

**Data and statistics**

- A randomized study with 64 graduate students found no significant learning difference between a simulation with a storyline and one without. The no-story version was rated more enjoyable. [Effects of simulation-based learning, 2013, randomized experiment](https://doi.org/10.1111/jcal.12027)
- Adding a storyline to a statistics simulation did not significantly improve learning effectiveness, efficiency, or engagement. [Effects of an instructional gaming characteristic, 2014, experiment](https://doi.org/10.1080/10494820.2014.881393)
- Scripted stories produced higher statistical method-selection scores than humor or traditional teaching in a two-semester study (d = 0.49 vs. non-story conditions). Topics were not randomly assigned. [The T(ea) Test, 2015, quasi-experiment](https://files.eric.ed.gov/fulltext/EJ1077240.pdf)
- Medical students randomized to a graphic narrative or a journal article showed no significant difference in p-value knowledge at postreading quizzes four days and 38 days later. The trial was small and underpowered. [Graphic Narrative Versus Journal Article, 2021, randomized trial](https://doi.org/10.1016/j.jacr.2021.03.013)
- Exemplification theory finds that specific cases pull judgments toward the case even when statistical information points elsewhere. [Dahlstrom, 2014, review perspective](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/)
- Only one of 30 studies in the 2024 science-narrative meta-analysis covered statistics. [Tobler et al., 2024, preprint meta-analysis](https://doi.org/10.31219/osf.io/ev6gd)

### Inferences

Design judgment. The table below is a topic-sensitive synthesis from the evidence above. These are starting points, not laws.

| Topic type | Productive narrative spine | Hook | Complications | Climax or insight | Resolution check | Main narrative risk |
|---|---|---|---|---|---|---|
| Abstract math and proof | Necessity and conceptual contrast, then worked proof | A plausible method fails, or a near-miss object violates a condition | Eliminate candidate definitions, check edge cases, weaken assumptions | The invariant or key idea that makes the proof step forced | Complete a proof step in a new case and identify a non-example | Fiction with no mathematical role, or undefined terms needed to start |
| Algorithm | State-transition trace with prediction and adversarial input | Two similar inputs behave differently, or the naive method fails | Trace state changes, invariants, termination, edge cases, complexity | Why the invariant holds or why the cost is what it is | Predict a fresh trace, modify the algorithm, explain complexity | Decorative animation or step-by-step tracing with no question |
| Systems mechanism | Causal chain from set-up to termination using entities and activities | Surprising macro-behavior or failure unexplained by one component | Feedback, bottleneck, competing causes, boundary conditions | Mechanism closes the causal gap between setup and outcome | Predict an intervention and state what the model omits | Single-cause story, static part list, or unmarked intentional language |
| Programming concept | Predict-run-investigate-modify-make or bug-repair around a real program | Predicted output differs from actual output | Vary one line or input, expose hidden state, repair an edge case | Evaluation model or abstraction that explains all observations | Modify or write code and justify it with a boundary test | Metaphor without mapping, or code dump before a question |
| Data and statistics | Decision under uncertainty with contrasting datasets or simulation | Intuition conflicts with data, or one summary hides different distributions | Sampling variability, confound, base rate, missingness, alternative explanations | Inference rule plus assumptions and uncertainty | Analyze a new dataset or decision and state limits | Single anecdote, or story details that make one case seem typical |

Topic-specific rules:

- Abstract math and proof: use story as the genesis of a question or a field of contrasts, not as a costume for variables. State necessary definitions early. Delay only the name of the insight. Use a near-miss non-example to make the condition necessary. Pair every proof with a transfer problem. Evidence anchor: worked examples and contrasting cases. [Renkl, 2014](https://doi.org/10.1111/cogs.12086) [Schwartz & Bransford, 1998](https://doi.org/10.1207/s1532690xci1604_4)
- Algorithms: make the story world the algorithm's state. The protagonist is the data, the invariant, or the invariant-breaking input. Do not trace passively. Ask for a prediction at each state change. Use subgoal labels to name what each block achieves. Evidence anchor: active algorithm visualization and subgoal worked examples. [Hundhausen et al., 2002](https://doi.org/10.1006/jvlc.2002.0237) [Margulieux et al., 2020](https://link.springer.com/article/10.1186/s40594-020-00222-7)
- Systems mechanisms: define the system boundary, entities, activities, setup, and termination. Make the hook a macro-behavior that needs a mechanism. Keep causal arrows visible. Avoid saying a component "wants" something unless the lesson marks that as shorthand. Evidence anchor: mechanistic explanation and causal situation models. [Machamer et al., 2000](https://doi.org/10.1086/392759) [Zwaan & Radvansky, 1998](https://doi.org/10.1037/0033-2909.123.2.162)
- Programming: anchor every segment to a short executable program and a prediction. Let errors be real and repaired. Use a sequence like PRIMM, then fade support into modification and writing. Name subgoals rather than only lines of syntax. Evidence anchor: PRIMM, subgoal labels, worked examples. [Sentance et al., 2019](https://doi.org/10.1080/08993408.2019.1608781) [Margulieux et al., 2020](https://link.springer.com/article/10.1186/s40594-020-00222-7)
- Data and statistics: use narrative to make the decision context and value clear. Use data, simulation, and contrasting cases to make the inference. Keep the single case subordinate to the distribution. Show variability, uncertainty, and what would change the conclusion. Evidence anchor: mixed storyline studies, exemplification risk, contrasting cases. [Dahlstrom, 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/) [Schwartz et al., 2011](https://doi.org/10.1037/a0025140)

Cross-topic rules:

1. Use the smallest narrative layer that does the job. Abstract content usually needs question or contrast plus worked example. Concrete causal content can carry a fuller historical or mechanism story.
2. Use historical discovery when the historical record is documented and the reasoning is the lesson. Use it as reasoning-and-error story, not hero story. [Allchin, 2003](https://doi.org/10.1002/sce.10055)
3. Use fictional stories sparingly. Require a written mapping from story elements to target concepts and a clear statement of where the analogy breaks. [Tobler et al., 2024](https://doi.org/10.31219/osf.io/ev6gd)
4. Set the prior-knowledge gate for every topic. Novices receive explicit guidance and pre-training. Experts receive problem-first activation.

### Gaps

- Direct experimental evidence by technical topic is sparse. The topic table is a design synthesis from adjacent domains.
- No high-quality meta-analysis isolates narrative video for advanced proof, systems mechanisms, or algorithm instruction.
- Statistics evidence is mixed and mostly small, quasi-experimental, or underpowered.
- Mathematics storytelling reviews concentrate on early childhood and elementary school.

## Key Question 7: What story brief should a designer write before the script, and what checks catch a weak or dishonest narrative?

### Takeaway

Write a one-to-two-page narrative brief before the script. Force explicit answers about learner, objective, central question, promise, payoff, obstacles, definition timing, scope, emotion, and fidelity. Then run removal, definition, transfer, and honesty checks. Reject any story whose tension comes from withheld definitions, fake conflict, or unsupported inevitability.

### Cited Findings

- The coherence principle and seductive-detail research support a removal test. Extraneous material can reduce transfer and retention. [Mayer coherence chapter](https://www.cambridge.org/core/books/abs/multimedia-learning/coherence-principle/4E80B70CB76E2166B76E5653EBDE7D3E) [Sundararajan & Adesope, 2020](https://link.springer.com/article/10.1007/s10648-020-09522-4)
- Prequestions helped only the content they asked about (g = 0.54 vs. g = 0.04 for other content). Check that the central question targets the core objective. [Guessing as a learning intervention, 2023](https://link.springer.com/article/10.3758/s13423-023-02353-8)
- Guidance effects depend on prior knowledge. Check the learner level before choosing discovery or direct explanation. [Kalyuga et al., 2003](https://doi.org/10.1207/S15326985EP3801_4) [Tobler et al., 2024](https://doi.org/10.1016/j.learninstruc.2024.101944)
- Worked examples, self-explanation, comparison, and practice are active ingredients. Check that the lesson includes explanation, comparison, or application. [Renkl, 2014](https://doi.org/10.1111/cogs.12086)
- Segmenting and embedded activities had strong support in instructional-video research. Check segment length and activity placement. [Fyfield et al., 2022](https://doi.org/10.14742/ajet.7296)
- Narrative transportation and causal structure can hide weak claims. Check that the lesson returns to evidence and limits. [Green & Brock, 2000](https://doi.org/10.1037/0022-3514.79.5.701) [Dahlstrom, 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4183170/)
- Nonfiction cannot take artistic license with truth. Check every composite, simplification, and invented line. [Bernard, 2022](https://api.pageplace.de/preview/DT0400.9781000588576_A42846133/preview-9781000588576_A42846133.pdf)
- Heroic discovery stories can mislead about science. Check for lone-genius framing and missing failed paths. [Allchin, 2003](https://doi.org/10.1002/sce.10055)
- Fluent performance is not durable learning. Check for production, explanation, or transfer, not only recognition. [Soderstrom & Bjork, 2015](https://doi.org/10.1177/1745691615569000)

### Inferences

Design judgment. The brief below is the pre-script decision record. Keep it to one or two pages.

```text
Narrative Brief: <working title>

1. Learner and prior knowledge
   Audience, prerequisites, likely misconception, novice or expert.

2. Learning objective
   After watching, the viewer can ...

3. Central question
   One viewer-facing question that the lesson answers.

4. Promise and payoff
   What the viewer will understand or do.
   The obligatory scene that delivers the payoff.

5. Why it matters
   The practical, intellectual, or design consequence.

6. Starting state and misconception
   What the viewer probably believes or tries first.

7. Inciting incident
   The real case, demonstration, failure, or conflict of constraints that starts the lesson.

8. Narrative spine
   Chosen structure and reason.
   Rejected alternative and reason.

9. Discovery order and definitions
   Terms pre-trained before the question.
   Subquestion 1, concept, check.
   Subquestion 2, concept, check.
   What is held back until the payoff.

10. Complications
    Two to four obstacles. What each one rules out or adds.

11. Climax or insight
    The answer in one or two sentences.
    The evidence or proof step that justifies it.

12. Resolution and ending
    Explicit principle and boundary condition.
    Retrieval or transfer task.
    Optional next question.

13. Scope and segment map
    Three to six segments with question, content, and viewer activity.
    Cut list of interesting but out-of-scope material.

14. Emotional arc
    Start state, middle states, end state.
    How each state comes from epistemic progress.

15. Fidelity ledger
    Real facts and sources.
    Simplifications, composites, invented dialogue, and analogies.
    Analogy mapping and where it breaks.
    Known uncertainties.

16. Open risks
    What a subject expert or novice viewer might challenge.
```

Checks before scripting:

| Check | Question | Pass condition | If it fails |
|---|---|---|---|
| Removal | If I remove this scene, what breaks? | The objective or causal chain breaks | Cut or merge the scene |
| Central question | Can I state the question in one sentence? | Climax answers that exact question | Rewrite question or cut scope |
| Promise and payoff | Where is the promised demonstration? | It appears on screen in this lesson | Restructure before scripting |
| Causal change | What does this complication rule out? | It changes the model, rules out a candidate, or adds a needed condition | Replace it or cut it |
| Prior knowledge | Can the intended viewer start without missing prerequisites? | Yes, or pre-training is built in | Pre-train, add a worked example, or shift audience |
| Definition timing | Does any reasoning step need an undefined term? | No | Define earlier or add an operational placeholder |
| Segment and activity | Does each segment have a question and an active check? | Yes | Re-segment or add prediction, comparison, or retrieval |
| Transfer | Can the viewer solve a new case after watching? | The lesson includes variation, principle, and practice | Add a transfer task and varied examples |
| Fluency | Does the lesson require production or explanation? | Viewer must explain, solve, or build | Add retrieval or teach-back prompt |
| Fidelity ledger | Is every composite, simplification, and analogy labeled or sourced? | Yes | Relabel, source, or remove |
| Inevitability | Are failed alternatives and assumptions visible? | Yes, where they matter | Add them or weaken the claim |
| Representativeness | Is a single case presented as typical? | No. It is compared with a range or distribution | Add base rates, range, or contrasting cases |
| Tension source | Where does the tension come from? | A real conceptual difference or constraint | Rebuild the inciting problem |
| Hero and error | Does a real person become a lone genius? | No. Errors and collaborators appear when relevant | Add context or use error-recovery |
| Transport check | Does the lesson return to evidence after the emotional high? | Yes, with limits and a check | Add an explicit verification step |

Weak or dishonest narrative patterns:

| Pattern | Telltale sign | Fix |
|---|---|---|
| Costume story | New characters appear only to deliver examples and are never used again | Use one recurring case that carries the causal spine |
| Riddle hook | The opening withholds a simple definition to manufacture mystery | Make the question conceptual and give the viewer a fair case |
| Definition debt | The viewer must reason with a term that has not been defined | Pre-train the term or reorder the explanation |
| Fake conflict | Character disagreement does not change the technical analysis | Replace it with an evidentiary or design obstacle |
| Cliffhanger paywall | The core answer is deferred to a later video | Deliver the payoff in this lesson |
| Lone-genius myth | One hero has a sudden eureka moment and no one else matters | Show collaborators, prior work, and failed attempts |
| Inevitable hindsight | The result looks obvious from the first minute | Show the alternatives that had to be ruled out |
| Anecdote override | One vivid case contradicts base rates or distributions | Show the distribution first and label the case as an example |
| Runaway analogy | The metaphor is pushed past its mapping | State the mapping and where the analogy breaks |
| Decorative emotion | Music, color, or mascots carry no narrative role | Integrate them with the value of the content or remove them |
| Fluency trap | The story feels clear, but the viewer only recognizes terms | Add a retrieval, explanation, or transfer task |
| Twist ending | A new fact or character appears after the apparent answer | Set it up earlier or move it into the resolution |

Go or no-go rule: do not draft the script while any of these five checks fail: payoff, definition timing, tension source, fidelity ledger, or transfer. These failures produce lessons that feel complete while teaching inaccurately or leaving the viewer unable to use the idea.

### Gaps

- The brief and check tables are design heuristics. They have not been validated as a single protocol in randomized studies.
- Evidence cannot yet specify optimal hook length, number of complications, or ideal timing of definitions in video.
- Tools for measuring narrative transportation and cognitive load in real viewing conditions remain limited.
