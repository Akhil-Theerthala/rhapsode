# ElevenLabs Voice Selection and Script-to-Voice-to-Timed-Scenes Pipeline for Educational Lesson Videos

**Verification date:** 24 December 2026. Official ElevenLabs pages, API reference, pricing, policies, and named external sources were checked live on this date unless marked otherwise. **Reading key:** "Official fact" means stated by ElevenLabs or another named primary source. "Design recommendation" means an inference or proposed workflow for the lesson-making skill, not an ElevenLabs guarantee. Volatile items to re-check before implementation: model IDs, plan limits, prices, voice availability, and legal terms.

## 1. Which voice options exist, and which fit an original educational narrator?

### Takeaway
ElevenLabs offers four relevant routes: Voice Library, Voice Design, Instant Voice Cloning (IVC), and Professional Voice Cloning (PVC). For an original educational narrator, the cleanest choices are a licensed Infinity or Studio Quality Voice Library voice on a paid plan, an original Voice Design v4 voice, or a PVC of the creator's own voice. Unlicensed cloning or impersonation of a living person, or harmful use of a deceased person's voice, is prohibited. Feynman is a special case: ElevenLabs lists a licensed "Richard Feynman™" voice in its Iconic Marketplace, but access requires a separate rights-holder license, not an ordinary API key.

### Cited Findings
**Voice types and lifecycle**
- ElevenLabs lists Community (Voice Library), Cloned (IVC and PVC), Voice Design, and Infinity voices (ElevenLabs-created voices from licensed recordings with infinite notice period) — [ElevenLabs Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices).
- All legacy Default voices expire on 31 December 2026 and will no longer be accessible after that date; ElevenLabs is replacing them with Infinity voices — [ElevenLabs Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices).
- The Voice Library contains over 10,000 community-shared voices; only Professional Voice Clones can be shared there, not IVCs or Voice Design voices — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library); [Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices).
- Voice Library voices are not available through the API on the free tier — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library); [ElevenAPI pricing](https://elevenlabs.io/pricing/api).
- Voice Library filters include Language, Accent, Category (including Narration and Educational), Gender, Age, Notice period, Infinity voices, Live Moderation enabled, and Quality (including Studio Quality) — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library).
- Studio Quality voices are described as recorded with proper equipment, mixed well, tested to be mostly free of reverb, echo, distortion, and artifacts, and reviewed by ElevenLabs QA testers — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library).
- Voice Library notice periods range from 30 days to a maximum of 2 years; if no notice period is set, a removed voice disappears immediately. Infinity voices have an infinite notice period and remain available — [What is a notice period?](https://elevenlabs.io/docs/help-center/product/voices/voice-library/what-is-a-notice-period); [ElevenLabs Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices).
- API users can inspect `disable_at_unix` from the Get Voice endpoint when a notice period is active — [What is a notice period?](https://elevenlabs.io/docs/help-center/product/voices/voice-library/what-is-a-notice-period); [Get voice API reference](https://elevenlabs.io/docs/api-reference/voices/get).
- Some Voice Library voices are paid-only or carry a credit multiplier; a 2x multiplier doubles credit usage for that voice — [Voice Library FAQ](https://elevenlabs.io/docs/help-center/product/voices/voice-library/why-cant-i-use-some-voices-from-the-voice-library); [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library).
- Voice Library voices use no custom voice slots; Voice Design and cloned voices consume custom voice slots — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library); [Billing](https://elevenlabs.io/docs/overview/administration/billing).

**Voice Design**
- Voice Design creates three voice previews from a voice description of 20–1,000 characters and optional preview text of 100–1,000 characters — [ElevenLabs Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices).
- Voice Design charges only for the preview text once, even though it generates three samples; saving a generated voice takes one custom voice slot — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- Voice Design is described as best for quick exploration and iteration; output quality can vary, it is still experimental, and ElevenLabs says PVC is the highest-quality, most consistent production option — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- Voice Design v4 (`eleven_ttv_v4`) is the default Voice Design model in the app; through the API, set `model_id` to `eleven_ttv_v4`. Its voices are made for Eleven v4, work with all TTS models, and support audio tags in previews — [ElevenLabs Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices); [21 December 2026 changelog](https://elevenlabs.io/docs/changelog/2026/12/21).
- Voice Design v4 became available through the API on 21 December 2026. The API reference still lists `eleven_multilingual_ttv_v2` as the optional `model_id` default for `POST /v1/text-to-voice/design`, so callers must pass `eleven_ttv_v4` explicitly — [21 December 2026 changelog](https://elevenlabs.io/docs/changelog/2026/12/21); [Design a voice API reference](https://elevenlabs.io/docs/api-reference/text-to-voice/design).
- Voice Design v4 does not take a `loudness` parameter; describe loudness in the prompt instead. `guidance_scale` for v4 is limited to 2.5–7.5, with default 5; `prompt_strength` defaults to 0.6 for remixes — [Design a voice API reference](https://elevenlabs.io/docs/api-reference/text-to-voice/design); [21 December 2026 changelog](https://elevenlabs.io/docs/changelog/2026/12/21).
- Voice Design voices cannot be shared in the Voice Library — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library).
- Voice Design preview generation can return `409 Conflict` if a generation for that preview is already in progress — [Design a voice API reference](https://elevenlabs.io/docs/api-reference/text-to-voice/design).

**Instant Voice Cloning (IVC)**
- IVC creates a voice from short samples, generally less than two minutes; ElevenLabs recommends 1–2 minutes of clean audio, warns against exceeding 3 minutes, and requires each uploaded file to be at least 5 seconds with at least 10 seconds total — [Instant Voice Cloning](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/instant-voice-cloning); [Voice Cloning FAQ](https://elevenlabs.io/docs/help-center/product/voices/voice-cloning/what-is-the-difference-between-instant-voice-cloning-ivc-and-professional-voice-cloning-pvc).
- IVC does not train a dedicated custom model; it relies on prior model knowledge and can struggle with very unique voices or uncommon accents — [Voice Cloning](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/).
- ElevenLabs My Voices help says IVC is available on Starter and above, requires confirmation that the user has permission to clone the voice, and produces voices that cannot be shared — [What is My Voices?](https://elevenlabs.io/docs/help-center/product/voices/my-voices/what-is-my-voices).
- Eleven v4 improves IVC accuracy, but also captures source flaws such as clipping, plosives, uneven EQ, and volume jumps from the reference audio — [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- ElevenLabs' voice cloning concept page says both IVC and PVC include a voice verification step, described as an ethical and legal safeguard; verification cannot guarantee the recording belongs to the requester, so responsibility for authorized use stays with the creator — [Voice cloning: how it works](https://elevenlabs.io/docs/eleven-api/concepts/voice-cloning).

**Professional Voice Cloning (PVC)**
- PVC requires a Creator plan or above, uses 30–180 minutes of training audio, and usually takes 3–6 hours to fine-tune, sometimes longer depending on the queue — [Voice Cloning FAQ](https://elevenlabs.io/docs/help-center/product/voices/voice-cloning/what-is-the-difference-between-instant-voice-cloning-ivc-and-professional-voice-cloning-pvc); [ElevenLabs Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices).
- PVC verification uses a voice CAPTCHA: the voice owner reads and records lines, and failure locks further attempts for 24 hours unless support resets them — [PVC quickstart](https://elevenlabs.io/docs/eleven-api/guides/how-to/voices/professional-voice-cloning); [PVC verification FAQ](https://elevenlabs.io/docs/help-center/product/voices/voice-cloning/what-can-i-do-if-i-failed-to-verify-my-professional-voice-clone-pvc).
- ElevenLabs says users can only create a PVC of their own voice; even with consent, they cannot clone someone else's voice. The other person must create and verify the PVC on their own account and share it — [Can I create a PVC of someone else's voice?](https://elevenlabs.io/docs/help-center/product/voices/voice-cloning/can-i-create-a-professional-voice-clone-of-someone-elses-voice).
- PVCs are fully supported on Eleven v4 and are not fully optimized for Eleven v3 — [What is Eleven v4?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/what-is-eleven-v4); [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- A verified PVC can be shared privately, with workspace members, via link, or published to the Voice Library, subject to review and the Voice Library Addendum — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library); [What is My Voices?](https://elevenlabs.io/docs/help-center/product/voices/my-voices/what-is-my-voices).

**Commercial use, consent, and rights**
- ElevenLabs Terms of Service (non-EEA), last updated 9 October 2026: free users may use the service only for non-commercial purposes; paid subscribers may use it commercially, subject to the Prohibited Use Policy — [ElevenLabs Terms of Service](https://elevenlabs.io/terms-of-use); the EEA/UK/Swiss version has the same restriction — [ElevenLabs Terms of Service (EEA)](https://elevenlabs.io/terms-of-use-eu).
- ElevenLabs help center: free-plan or signed-out output cannot be used commercially and must attribute ElevenLabs using "elevenlabs.io" or "11.ai" in the title when shared non-commercially; paid plans include a commercial license, provided output is not from Beta Services, rights are cleared, and use complies with terms — [Can I publish generated content?](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform).
- Content generated during a paid subscription can continue to be used commercially after the subscription ends; content generated outside a subscription always requires attribution — [What happens to my content after my subscription ends?](https://elevenlabs.io/docs/help-center/account/general/what-happens-to-my-content-after-my-subscription-ends).
- As between the user and ElevenLabs, users retain rights in their Input and Output, but grant ElevenLabs a broad perpetual, irrevocable, worldwide, sub-licensable license to use Input and User Voice Models to provide and improve its services; ElevenLabs promises not to commercialize a user's voice on a standalone basis without permission — [ElevenLabs Terms of Service](https://elevenlabs.io/terms-of-use).
- Users may not provide Input or create Output without all rights necessary to grant that license — [ElevenLabs Terms of Service](https://elevenlabs.io/terms-of-use).
- The Prohibited Use Policy, last updated 9 October 2026, forbids cloning, synthesizing, or impersonating the voice, identity, or likeness of a living individual without explicit informed consent or other valid authorization, and forbids cloning a deceased individual in a way reasonably likely to cause harm or infringe post-mortem rights — [ElevenLabs Prohibited Use Policy](https://elevenlabs.io/use-policy).
- The Prohibited Use Policy also forbids using Output to train or improve AI models except as expressly permitted, using commercial features on a free plan, and making Services or Output available to end users on more permissive terms than apply to the user — [ElevenLabs Prohibited Use Policy](https://elevenlabs.io/use-policy).
- The Voice Library Addendum, last updated 21 December 2026, allows sharing only voices the user owns or is authorized to share, requires appropriate rights and consents, and says outputs generated before the end of a notice period continue to exist and remain available — [ElevenLabs Voice Library Addendum](https://elevenlabs.io/vla); [What is a notice period?](https://elevenlabs.io/docs/help-center/product/voices/voice-library/what-is-a-notice-period).
- Outputs generated while using a Voice Library voice before its notice period ends remain usable after removal, per the addendum; commercial rights follow the paid-plan terms — [Voice Library Addendum](https://elevenlabs.io/vla); [Can I publish generated content?](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform).
- Venue-specific licensing exists for famous voices: ElevenLabs' Iconic Marketplace lets creators request a license directly from the talent or rights holder; approval is not guaranteed, terms are set in an individual licensing agreement, and ElevenLabs says review can take several weeks — [ElevenLabs Iconic Marketplace](https://elevenlabs.io/iconic-marketplace).
- As of 24 December 2026, the Iconic Marketplace lists "Richard Feynman™" with a "Request Voice" action; eligible project types include educational and cultural content, film and documentary narration, audiobooks, and podcasts, but each project requires rights-holder approval — [ElevenLabs Iconic Marketplace](https://elevenlabs.io/iconic-marketplace).
- ElevenLabs' Iconic Marketplace FAQ says unlicensed celebrity voice tools create legal risk under right-of-publicity laws and that using a celebrity voice requires explicit permission from the person or their estate — [ElevenLabs Iconic Marketplace](https://elevenlabs.io/iconic-marketplace).
- The Congressional Research Service reported in 2024 that 35 U.S. states recognized a right of publicity as of 2020, with varied protection for voice and varied post-mortem duration (examples: 20 years in Virginia, 70 in California, 100 in Oklahoma, indefinite in Tennessee) — [CRS, Artificial Intelligence Prompts Renewed Consideration of a Federal Right of Publicity](https://www.congress.gov/crs-product/LSB11052).
- Legal commentary on voice-cloning litigation says written consent should be specific about scope, duration, and nature of use, including whether AI will train on or clone the voice and how output will be distributed — [Blank Rome, Right-of-Publicity Law and AI](https://www.blankrome.com/news-and-events/breaking-down-intersection-right-publicity-law-ai/).
- The Feynman website criticized unauthorized "Feynman" YouTube videos on 15 March 2026 for putting words in his mouth and misleading viewers — [feynman.com, "Feynman slop on YouTube"](https://feynman.com/2026/03/15/feynman-slop-on-youtube-aaarrrrrgh/).
- A March 2026 article in *The Physics Teacher* described both useful and nonsensical Feynman AI-voice videos on YouTube, noting some were removed for copyright infringement — [AIP Publishing, "Feynman AI Voice on YouTube"](https://pubs.aip.org/aapt/pte/article-abstract/64/3/238/3380998/Feynman-AI-Voice-on-YouTube-Opportunity-and).

### Inferences
**Design recommendation: route selection for an original educational narrator**

| Route | Rights and consent | Quality and consistency | Lifecycle risk | Best use in this skill |
|---|---|---|---|---|
| Voice Library, Infinity + Studio Quality | Licensed under ElevenLabs terms; paid plan for commercial use and API access | High; PVC-grade voice; curated filter reduces noise | Low; infinite notice period | Default production choice when a suitable Narration/Educational voice exists |
| Voice Library, community PVC | Paid plan; creator consented to library use; check multiplier and notice period | Variable; filter to Studio Quality and audition | Medium; 30-day to 2-year notice period, or immediate removal if none | Acceptable alternative; store fallback voice and `disable_at_unix` |
| Voice Design v4 | Original synthetic voice; no real-person likeness; avoid real names and "sounds like X" prompts | Experimental; can be excellent but varies by prompt/take | Low if saved voice is retained; no Library sharing | Good for a distinctive original series narrator when Library options fail |
| Own-voice PVC | Creator's own voice, verified CAPTCHA; Creator plan+; 30–180 min recording | Highest consistency and fidelity; fully supported on v4 | Low; user controls voice | Best long-term choice if the creator will be the narrator |
| Own-voice IVC | Creator's own voice; Starter plan+; consent confirmation | Fast but lower fidelity for unique accents; improved on v4 | Low; user controls voice | Scratch tracks, prototypes, or short low-budget series |
| Third-party IVC/PVC or prompt imitation | Not allowed without consent; PVC cannot clone someone else; unlicensed imitation banned by policy | Risky and unethical | High | Do not use |

**Design recommendation: Feynman and real-person imitation rules**
- Do not use his recordings to build IVC or PVC; do not ask Voice Design for "a voice like Richard Feynman"; do not use an unlabeled soundalike. The official route is a licensing request through the Iconic Marketplace or the rights holder, with approval and negotiated terms. An ElevenLabs API key alone does not confer that license.
- For the "Feynman" lesson blueprint, copy Feynman's pedagogy rather than his vocal identity: first-principles explanations, concrete analogies, curiosity, visible reasoning, and respect for the learner. Use an original narrator and state the creative intent in production notes.
- If a licensed Feynman voice is obtained, label the narration as synthetic or licensed where the agreement allows or requires. Do not title or frame it so learners reasonably believe the words are authentic archival Feynman statements.
- In an original series, disclose synthetic narration in the lesson credits or description. The Feynman website's complaint about "Feynman slop" illustrates the reputational and trust risk of unlabeled synthetic voices.
- If using a community Voice Library voice for a multi-lesson series, pin a fallback voice with similar metrics. Check `disable_at_unix` before each production run, and avoid building new work on legacy Default voices because they expire on 31 December 2026.
- Treat platform policies and summaries as a floor, not legal advice. For a commercial course, confirm rights for the specific voice, jurisdiction, advertising claims, and distribution channels.

### Gaps
- No public price list or standard turnaround exists for Iconic Marketplace licenses; approval and terms are negotiated per project — [ElevenLabs Iconic Marketplace](https://elevenlabs.io/iconic-marketplace).
- ElevenLabs labels Voice Design experimental but does not clearly state on the Voice Design page whether all Voice Design output is excluded from commercial use under a separate Beta Services Addendum. Clarify before a commercial launch.
- No official ElevenLabs guidance resolves whether voice-designed output is copyrightable or protectable as a brand asset; that depends on jurisdiction and local law.
- No official list quantifies how often Voice Library voices are removed or how credit multipliers affect auditions; check live metadata.

## 2. How should a creator audition and select a voice for clear technical teaching, and what about imitating real people?

### Takeaway
Audition for a "knowledgeable colleague": clear articulation, warm but restrained authority, deliberate pacing around 130–150 words per minute for planning, reliable technical pronunciation, and stable energy over a full lesson segment. Run blind, same-script comparisons on headphones and a phone speaker, then test one direction note and a multi-minute stamina passage. Reject movie-trailer hype, generic announcer delivery, and any real-person imitation; a seven-criterion weighted scorecard with hard pronunciation gates turns taste into an auditable decision.

### Cited Findings
**What to listen for in educational and technical narration**
- ElevenLabs says voice selection is the most important factor in output, followed by model selection, then voice settings — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- ElevenLabs says a voice's training data shapes which deliveries are easiest to reproduce; tags work better when the voice has already demonstrated that delivery in training — [Best practices / Prompting Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Eleven v4 captures source recording flaws accurately, including clipping, plosives, uneven EQ, and volume jumps; ElevenLabs warns these are likely in the training data and are reproduced — [Eleven v4 showcase warning](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- TechSmith's training-video guidance says technical/software training suits a clear, patient voice with moderate pace and calm, steady energy; common mistakes are speaking too fast and assuming knowledge — [TechSmith, Hiring a Voice Actor for Training Videos](https://www.techsmith.com/blog/hiring-a-voice-actor-for-training-videos/).
- TechSmith says to evaluate clarity and diction, natural pacing that allows processing time, emotional match, and vocal fatigue over a 20–30 minute training module, and to listen on headphones in different environments — [TechSmith](https://www.techsmith.com/blog/hiring-a-voice-actor-for-training-videos/).
- Voiceovers.com recommends the same passage for every voice, blind-labeled files, listening on the audience's playback device, scoring fit/clarity/pace before discussion, testing hard words, and a second round with one new direction note — [Voiceovers.com, How to Compare Voice Over Samples](https://www.voiceovers.com/guides/how-to-compare-voice-over-samples).
- Voiceovers.com suggests an audition passage include the key message, a name/place/product, a number/date/acronym, one long sentence, and a mood change — [Voiceovers.com](https://www.voiceovers.com/guides/how-to-compare-voice-over-samples).
- E-learning voice guidance says adult learners respond best to a narrator who sounds like a knowledgeable colleague, not a salesperson or stern instructor; it recommends "clear and warm" delivery and slowing slightly on definitions, steps, and important terms — [Leah Voiceover, Choosing an eLearning Voice Actor](https://www.leahvoiceover.com/how-to-choose-a-voice-actor-for-elearning/).
- Columbia University's teaching center recommends aiming for about 130 words per minute for educational video scripts and adopting a conversational tone — [Columbia CTL, Script Writing Recommended Practices](https://ctl.columbia.edu/resources-and-technology/teaching-with-technology/diy-video/effective-videos/script-writing/); [Columbia CTL, Creating Effective Educational Videos](https://ctl.columbia.edu/resources-and-technology/teaching-with-technology/diy-video/effective-videos/).
- A computing-education replication study used narration paced at about 150 words per minute, citing it as a recommended rate for multimedia instruction — [Should Explanations of Program Code Use Audio, Text, or Both?](https://doi.org/10.1145/3428029.3428050).
- Voice-over explainer guidance places informational narration at roughly 130–150 words per minute, with slower delivery for dense technical content and lower end for whiteboard-style lessons — [KolaVid, Explainer Video Voiceover Guide](https://kolavid.com/blog/voiceover-whiteboard-video-guide).
- ElevenLabs' Voice Library filters expose "Narration," "Educational," "Studio Quality," "Infinity," and notice-period filters, which can form the first candidate screen — [ElevenLabs Voice Library](https://elevenlabs.io/docs/eleven-creative/voices/voice-library).

**Voice Design prompts for an original narrator**
- ElevenLabs recommends this prompt shape: specify native language and dialect first, then gender and age, quality level, persona (2–5 words), emotion (2–3 adjectives), and 1–2 sentences about timbre, pacing, and delivery — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- ElevenLabs warns not to use the word "accent" when you mean intonation, to avoid FX words such as reverb or echo, to name the language and regional variant first, and to state quality descriptors such as "studio quality" when high fidelity matters — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- ElevenLabs says preview text should match the voice description's intended tone, and that longer preview texts tend to produce more stable and expressive results than short phrases — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- For instructional content, ElevenLabs says pacing should be described explicitly using terms such as deliberate and measured pacing, even pacing, or relaxed conversational pacing — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).

**Ethics and real-person imitation**
- ElevenLabs forbids impersonating a living person's voice or likeness without explicit informed consent, and harmful or post-mortem-rights-infringing impersonation of a deceased person — [Prohibited Use Policy](https://elevenlabs.io/use-policy).
- ElevenLabs restricts PVC to the account holder's own voice and requires verification; another person must create and share their own verified PVC — [PVC of someone else's voice](https://elevenlabs.io/docs/help-center/product/voices/voice-cloning/can-i-create-a-professional-voice-clone-of-someone-elses-voice).
- Publicity rights vary by state and can survive death; the CRS lists different post-mortem terms across states — [CRS right-of-publicity report](https://www.congress.gov/crs-product/LSB11052).
- Feynman's website publicly objected to unauthorized synthetic Feynman videos in March 2026 — [feynman.com](https://feynman.com/2026/03/15/feynman-slop-on-youtube-aaarrrrrgh/).
- A licensed Feynman voice is available only by request through the Iconic Marketplace, subject to rights-holder approval and a separate agreement — [ElevenLabs Iconic Marketplace](https://elevenlabs.io/iconic-marketplace).

### Inferences
**Design recommendation: the target narrator profile**
- **Sound like:** a knowledgeable colleague at a whiteboard. Clear consonants and word endings, natural breath, steady moderate pace, restrained warmth, curiosity, and calm confidence.
- **Avoid:** movie-trailer gravitas, high-energy sales or edutainer delivery, sing-song cadence, constant rising inflection, heavy vocal fry, breathy ASMR intimacy, exaggerated accents, or an announcer tone that distances the learner.
- **Pace target for auditioning:** 130–150 words per minute for general technical explanation. Aim slower (roughly 110–135 words per minute) for dense equations, first exposure to notation, second-language learners, or younger learners. Treat these as starting points, not rules; measure the actual voice.
- **Not a real person:** no "sounds like Feynman," "like David Attenborough," "like a famous physicist," or other named-person prompts. Describe functional qualities instead: "patient physicist explaining at a whiteboard, curious, plain-spoken, precise, not theatrical."

**Design recommendation: four-passage audition kit (same text and settings for every candidate)**
1. **Teach-back (45–60 seconds, about 100–130 words).** One core idea, one analogy, one contrast, and one direct address to the learner ("you"). Tests warmth, clarity, and whether the voice sounds like it is explaining rather than announcing.
2. **Technical stress test (30–45 seconds).** Include one multi-digit number, one decimal or percentage, and one unit. Add an acronym that could be spelled or spoken as a word, plus one code identifier. Include one equation or symbol, one proper name, one negation, and a sentence with a parenthetical or colon.
3. **Stamina pass (3–5 minutes, 400–700 words).** Use real lesson prose with definitions, steps, examples, and a short recap. Generate as 3–5 stitched chunks to expose voice drift, seams, breath noise, loudness changes, and repeated cadence.
4. **Direction pass (two short sentences).** After blind scoring, send each finalist one note, such as "calmer, 10 percent slower on the definition, less dramatic." Regenerate the same sentence. In round two, fix one pronunciation via dictionary or text rewrite.

**Design recommendation: audition protocol**
1. **Set constraints first.** Audience, language and accent, listening device, lesson length, commercial distribution, and budget. Confirm whether the narrator is original, the creator's own voice, or licensed.
2. **Build a shortlist of 6–8 voices.** Start with 3–4 Voice Library candidates. Filter for Narration and Educational categories, target language and accent, Studio Quality, Infinity first, and long notice periods. Add 2–3 Voice Design v4 candidates built from the same functional brief. Optionally include an own-voice IVC or PVC reference if the creator will record.
3. **Blind-label and batch-generate.** Rename candidates A–H. Generate two takes per candidate with identical model, settings, text, and normalization, because generation is non-deterministic. Store raw audio and metadata.
4. **Listen on two devices.** First on headphones with the script in hand, then on a phone or laptop speaker at normal volume. Listen without looking at names until scores are recorded.
5. **Gate before scoring.** Reject any take with a mispronounced technical term, number, unit, or negation. Also reject clipped word endings, audible artifacts, tag leakage, or a theatrical and salesy delivery that cannot be tamed.
6. **Score independently.** Each listener fills the scorecard below, with a short note per score. Discuss only after scores are locked.
7. **Run the direction and stamina rounds.** Advance the top two. Test one direction note and a 3–5 minute stitched read. Eliminate candidates that ignore direction, drift in pace or timbre, or sound tired or robotic by minute three.
8. **Lock the winner in writing.** Record the voice ID, source type, license or terms snapshot date, and model ID. Record settings, normalization, dictionary version IDs, seed policy, audition files, and fallback voice. Create a 20–30 phrase golden set for regression testing.

**Design recommendation: narrator scorecard (1–5 per criterion; 5 is strong)**

| Criterion | Weight | What a 5 sounds like | What a 3 sounds like | What a 1 sounds like |
|---|---:|---|---|---|
| Clarity and articulation | 20% | Every word and word ending lands cleanly on phone speaker and headphones; no mumbling or masking noise. | Mostly clear; occasional soft ending or consonant blur. | Learner must infer words; slurring, clipping, or heavy noise. |
| Pronunciation and technical accuracy | 20% | Every number, unit, acronym, identifier, equation, name, and negation is correct and consistent. | One minor non-critical slip that is easy to fix with a rule. | Any wrong technical term, number, unit, or negation; misread equation. |
| Pace and pausing | 15% | Unhurried; pauses after definitions and before key terms; dense lines still have processing time. | Slightly fast or slightly draggy; pauses not always logical. | Rushed, breathless, mechanical, or long dead air. |
| Warmth and approachability | 10% | Sounds glad to teach; friendly without being chirpy or salesy. | Neutral or slightly distant, but not unpleasant. | Cold, condescending, pushy, or performative. |
| Authority and credibility | 10% | Grounded confidence; treats learner as intelligent; no overclaiming or theatrical gravitas. | Competent but generic announcer tone. | Hype, trailer voice, stern lecturer, or uncertain cadence. |
| Stamina and consistency | 15% | Timbre, loudness, pace, and energy stay steady across 3–5 minutes and chunk seams. | Noticeable mild drift or one seam issue; still usable after editing. | Voice changes character, volume jumps, artifacts, or fatigue by minute three. |
| Topic and audience fit | 10% | Accent, age impression, register, and cultural feel fit this subject and these learners. | Acceptable but not distinctive. | Wrong register, hard to follow, or feels untrustworthy for the topic. |

**Decision rule (design recommendation):** Reject a take outright if Clarity or Pronunciation scores ≤2, or if any critical term, number, unit, or negation is wrong. A finalist should score at least 3 on every criterion and at least 4.0 weighted average. If two finalists tie, choose the one with the better phone-speaker clarity and stamina score. These weights are a project default and should be tuned to audience needs.

**Design recommendation: Voice Design prompt for an original technical narrator**
```text
Native English, neutral international English with [chosen regional variant].
[Gender presentation], 35–45. Studio quality.
Persona: patient technical explainer. Emotion: curious, warm, composed.
Clear, forward, unstrained voice with crisp consonants and natural breath.
Deliberate, even pacing with small pauses before definitions and gentle
emphasis on key terms. Sounds like a knowledgeable colleague explaining
at a whiteboard: conversational, precise, never theatrical or salesy.
```
Use a 100–1,000 character preview built from the technical stress passage, not a generic sentence. Set `model_id: "eleven_ttv_v4"` explicitly. Do not mention a real person, "movie trailer," "hype," or reverb/echo effects. Because Voice Design is experimental, generate several prompts and previews and treat it as one candidate class in the blind audition.

**Design recommendation: real-person ethics in practice**
- Do not use Feynman's name, photograph, or "Feynman voice" framing for an imitation unless a signed license covers that use. An "inspired by Feynman's teaching" label is ethical only if it clearly describes method or content and does not imply his voice or endorsement.
- If a rights-holder license is obtained, keep the approval scope, territory, duration, disclosure requirements, and prohibited claims in the project manifest. Do not assume educational use is automatically fair use or exempt from publicity rights.
- Consider that even licensed posthumous voices raise questions of consent, dignity, and audience deception; the learner's trust matters more than novelty.

### Gaps
- There is no official ElevenLabs educational-narrator scorecard, and no controlled evidence that these exact weights predict learning. Validate with target learners.
- The 130–150 words-per-minute range is an advisory planning heuristic from teaching and voice-production sources, not a universal standard; it varies by language, audience, topic density, and whether visuals carry information.
- No reliable public benchmark shows how synthetic narrator personas affect learner trust, comprehension, or perceived credibility compared with human narration.
- No official guidance states how to disclose AI narration on YouTube or in courses; platform policies and local law may impose separate requirements.

## 3. Which current models and settings fit long-form educational narration?

### Takeaway
Start with `eleven_v4` explicitly set, with `stability` around 0.55 and `similarity_boost` 0.75, because ElevenLabs positions v4 as its highest-quality model for audiobooks, voiceovers, and content creation. Eleven v4 uses only Stability and Similarity (plus Clone Strength for PVC); Style and Speed sliders and SSML are not available. Control pacing through voice choice, script structure, punctuation, and post-production silence. Generate in stitched chunks, keep audio tags sparse, and audition settings because output is non-deterministic and the model is actively changing.

### Cited Findings
**Current model lineup (as of 24 December 2026)**
- ElevenLabs launched Eleven v4 and Eleven v4 Turbo on 28 September 2026; v4 is described as its latest and most advanced TTS model, a net upgrade over v3, with better quality, voice accuracy, consistency, emotion, delivery, audio tags, and language coverage — [28 September 2026 changelog](https://elevenlabs.io/docs/changelog/2026/9/28); [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- `eleven_v4` is positioned as the highest-quality variant, ideal for content creation, audiobooks, character voiceovers, and quality-first work; `eleven_v4_turbo` is for real-time and conversational use, with median latency around 100 ms — [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4); [Models](https://elevenlabs.io/docs/overview/models).
- Model table: `eleven_v4` (90+ languages, 100,000-character limit per request, about 100 minutes); `eleven_v4_turbo` (realtime, 90+ languages); `eleven_v3` (previous generation, 70+ languages, 5,000-character limit, about 5 minutes); `eleven_multilingual_v2` (29 languages, 10,000-character limit, about 10 minutes); `eleven_flash_v2_5` (40,000-character limit, 32 languages); `eleven_flash_v2` (English, 30,000-character limit) — [Models](https://elevenlabs.io/docs/overview/models).
- ElevenLabs' FAQ says Multilingual v2 is "most stable on long-form generations" and the pricing page calls it "lifelike, consistent quality for long-form audio" — [Models](https://elevenlabs.io/docs/overview/models); [ElevenAPI pricing](https://elevenlabs.io/pricing/api).
- ElevenLabs' Audiobooks product guide recommends Eleven Multilingual v2 (Studio Quality) for long-form voiceovers and audiobooks, while the Eleven v4 page calls v4 ideal for audiobooks and strongly recommends switching — [Audiobooks](https://elevenlabs.io/docs/eleven-creative/products/audiobooks); [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- Thirty-five more languages were added to v4 on 14 December 2026, and v4 supports 90+ languages — [14 December 2026 changelog](https://elevenlabs.io/docs/changelog/2026/12/14); [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- The Text to Speech API request schema defaults `model_id` to `eleven_multilingual_v2` when omitted, so callers must set `model_id` explicitly — [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- Eleven v4 is under active continuous development; ElevenLabs warns behavior may shift as the model improves and recommends periodic retesting — [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- ElevenLabs' product guide says voice selection matters most, then model selection, then settings; it also recommends testing models with the chosen voice because strengths and weaknesses differ by voice — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).

**Voice settings and parameters**
- Common starting settings are stability around 50, similarity around 75, and style 0; ElevenLabs calls generation non-deterministic and says sliders define a range of variation rather than a fixed output — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- API defaults: `stability` 0.5; `similarity_boost` 0.75; `style` 0; `speed` 1; `use_speaker_boost` true — [Get voice settings](https://elevenlabs.io/docs/api-reference/voices/settings/get).
- Stability: lower values broaden emotional range and variability; higher values produce more consistent delivery, with risk of monotony. ElevenLabs says the default of 50 is a good starting point — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- Similarity: higher values adhere more closely to the reference voice; if the source audio has noise or artifacts, high similarity can reproduce them — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- Style exaggeration: ElevenLabs recommends keeping style at 0 at all times; non-zero style consumes extra compute, may add latency, and has been shown to make output less stable — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- Speaker Boost boosts similarity to the original speaker, adds some compute and latency, and is described as subtle — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- Speed adjusts speech from 0.7 to 1.2, with 1.0 as default; extreme values may hurt quality. Speed is not available for Eleven v3; ElevenLabs' agent guide also says speed is not available for Eleven v3 and v4 — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech); [Agents voice design guide](https://elevenlabs.io/docs/eleven-agents/customization/voice/best-practices/conversational-voice-design).
- Eleven v4 uses two voice settings, Stability and Similarity. For a PVC on v4, an additional `clone_strength` setting controls adherence to training recordings; ElevenLabs says most voices should start at 0% — [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- `clone_strength` is 0–1; API guidance recommends 0 for most use cases and 0.5 as a fallback if issues arise; it applies only to PVCs fine-tuned for the selected v4 model — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps).
- Style and Speed sliders are not available in Eleven v4, and SSML is not supported — [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- `seed` accepts integers from 0 to 4,294,967,295 and makes a best effort at deterministic sampling; determinism is not guaranteed — [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- The model will produce different results across takes even with identical inputs; low stability and low similarity can increase variation — [Why does my voice sound different in the API?](https://elevenlabs.io/docs/help-center/technical/why-does-my-voice-sound-different-in-the-api-compared-to-the-website); [Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).

**Tags, punctuation, and pauses**
- Eleven v4 and v3 support square-bracket audio tags for emotions, delivery direction, human reactions, and sound effects; recommendations are to place a short instruction where delivery should change — [How do audio tags work?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4).
- ElevenLabs warns v4 tags are not perfect, can be interpreted as sound effects instead of delivery instructions, and land more reliably when that delivery exists in the voice's training data; descriptive voice-quality tags work better than ambiguous sound cues — [Best practices / Prompting Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- In v4, ellipses add pauses and weight, capitalization increases emphasis, and standard punctuation supplies rhythm — [Best practices / Prompting Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Eleven v4 and v3 do not support SSML break tags; other models such as Multilingual v2, Flash v2, and Flash v2.5 support `<break time="1.5s" />` up to 3 seconds, but excessive break tags can cause instability, faster speech, or artifacts — [How can I add pauses?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-can-i-add-pauses); [Best practices](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Excessive style exaggeration can cause instability, inconsistent speed, mispronunciation, and extra sounds — [ElevenLabs troubleshooting](https://elevenlabs.io/docs/eleven-creative/troubleshooting).

**Long-form generation and request stitching**
- Request stitching maintains voice prosody across chunks by supplying preceding and following context; request stitching is not available for `eleven_v3` — [Stitching multiple requests](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching).
- Request stitching accepts at most 3 `previous_request_ids`, with the most recent last; more than 3 returns `400`. Request IDs should be no older than 30 minutes, and results are best when all chunks use the same model — [Stitching multiple requests](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching); [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- When both `previous_text` and `previous_request_ids` are sent, `previous_text` is ignored; when both `next_text` and `next_request_ids` are sent, `next_text` is ignored. Each list accepts at most 3 IDs — [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- For regenerating a middle clip, pass the previous clip's request ID as `previous_request_ids` and the next clip's request ID as `next_request_ids` to preserve natural flow — [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- With streaming, a request ID can only condition a later request after its audio has been fully read from the response body — [Stitching multiple requests](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching).
- Request stitching is available on all plans unless an enterprise user has increased privacy requirements; setting `enable_logging=false` disables history features including request stitching and is only available to enterprise customers — [Stitching multiple requests](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching); [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- ElevenLabs troubleshooting says audio quality may degrade during extended generations and recommends breaking text into sections under 800 characters; other ElevenLabs pages say v4 handles up to 100,000 characters and is ideal for audiobooks — [Troubleshooting](https://elevenlabs.io/docs/eleven-creative/troubleshooting); [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4); [23 November 2026 changelog](https://elevenlabs.io/docs/changelog/2026/11/23).

**Pronunciation support by model**
- Pronunciation dictionary phoneme tags work with `eleven_v4`, `eleven_v4_turbo`, `eleven_flash_v2`, and `eleven_v3`; other models skip phoneme tags and need alias rules instead. IPA and CMU rules in non-English languages require v4 or v4 Turbo — [Using pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries).
- Eleven v4 has improved native IPA handling: wrap IPA in forward slashes, include stress markers, apply selectively, and test with the chosen voice — [Best practices / Pronunciation](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Pronunciation dictionaries accept alias and phoneme rules, support IPA and CMU, up to 3 locators per request applied in order; PLS files are case-sensitive, and rules match from top to bottom using the first replacement — [Using pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries); [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).

### Inferences
**Design recommendation: starting settings to audition, not a guaranteed recipe**

| Parameter | Starting value | Audition range / notes |
|---|---|---|
| `model_id` | `eleven_v4` | Set explicitly. A/B against `eleven_multilingual_v2` only if v4 pacing or consistency disappoints. Do not use `eleven_v4_turbo` for produced lessons unless latency matters. |
| `voice_settings.stability` | 0.55 | Test 0.45, 0.55, 0.65. Official default is 0.50. Raise for steadier technical delivery; lower if it sounds flat. Avoid above 0.8 unless auditioned; risk of monotony. |
| `voice_settings.similarity_boost` | 0.75 | Test 0.70–0.80. Official default 0.75. High values can reproduce source-voice artifacts; clean Infinity/Studio voices reduce risk. |
| `style` | Omit or 0 | Not part of v4's settings. Keep 0 if a fallback Multilingual v2 path is used. |
| `speed` | Omit or 1.0 | Not available in v4/v3. Control pace through voice choice, sentence length, punctuation, and post-production. Multilingual v2 supports 0.7–1.2. |
| `use_speaker_boost` | Omit unless an A/B on a fallback model justifies it | v4 docs specify only Stability and Similarity (plus Clone Strength). Do not build the pipeline around speaker boost on v4. |
| `clone_strength` | 0.0 for v4 PVC | Try 0.5 if pronunciation or identity issues appear. Ignored for non-PVC voices. |
| `seed` | Omit for final selection; fix during A/B | Best effort only; never use as a reproducibility guarantee. |
| `apply_text_normalization` | `auto` | Try `on` for number-heavy technical sections; `off` only when `tts_text` is already fully verbalized. |
| `language_code` | Target ISO 639-1 code, e.g. `en` | Not supported for Multilingual v2; ignored if unsupported by the model. Use to disambiguate number and symbol normalization. |
| `pronunciation_dictionary_locators` | Up to 3, with pinned `version_id` | Apply in order. Keep global technical terms in one dictionary and lesson-specific names in another. |
| `previous_request_ids` | Last 3 chunk IDs, most recent last | Sequential generation inside a 30-minute window. Use `next_request_ids` for middle-chunk regeneration. |
| Chunk size | 600–1,200 characters target; keep under 800 for dense or risky passages | This is a QA/control recommendation, not a model limit. The v4 model accepts up to 100,000 characters, but small chunks make timing, retries, and pronunciation checks manageable. |
| Output format | `mp3_44100_128` for drafts; `mp3_44100_192` or `pcm_44100`/`wav_44100` for final if plan permits | MP3 192 kbps requires Creator+; 44.1 kHz PCM/WAV requires Pro+ — [API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps). |
| Takes per chunk | 2–3 | Generation is non-deterministic. Blind-pick the best take; log take IDs and settings. |
| Audio tags | Sparse, descriptive, optional | Use only where the voice already supports the style. Prefer punctuation and sentence structure. Do not rely on tags for pronunciation or exact pause length. |

**Design recommendation: model and chunking decisions**
- Default to `eleven_v4` because ElevenLabs' model-specific page and launch changelog position it as the quality leader and direct replacement for v3. The conflicting long-form advice for Multilingual v2 is noted as a real documentation conflict: run a 3-minute A/B on the same voice before choosing v2, especially if using Studio/Audiobooks tooling.
- Because v4 has no speed slider, do not plan on fixing pace with API `speed`. Audition voices that are naturally paced for teaching, rewrite long sentences, and add exact pauses in post. If a small tempo adjustment is unavoidable, use high-quality time-stretching and apply the corresponding time-warp to all timestamps.
- Generate sequentially by scene or paragraph, not as one giant request. Keep each chunk semantically complete and avoid splitting inside a sentence, equation, code phrase, or pronunciation target. Pass the previous three request IDs for prosody continuity.
- If one chunk fails pronunciation or quality, regenerate only that chunk with its neighbors' request IDs as context. Do not regenerate the whole lesson; that increases cost and makes voice continuity worse.
- Use audio tags as seasoning: optional `[curious]` or `[quietly]`-style delivery cues for a transition, not on every sentence. Avoid tags in the same block as an equation or critical technical phrase unless you strip and verify the tag timings. Never use sound-effect words as delivery tags.
- For exact pauses, insert digital silence or room tone between chunks in post-production. Do not depend on ellipses, dashes, or capitalization to produce an exact 600 ms pause.
- Test `eleven_multilingual_v2` only as a fallback for long-form stability or if speed/break tags are essential. It is a previous-generation model with 29 languages, 10k-character requests, and a lower long-form positioning in the current model lineup.

### Gaps
- Official docs conflict on long-form choice: the Eleven v4 page calls v4 ideal for audiobooks and recommends switching, while the Audiobooks guide recommends Multilingual v2 and the Models page calls v2 "most stable on long-form generations."
- Official docs conflict on v4 request size: the 23 November 2026 changelog, Models page, and API schema list 100,000 characters, while the pricing FAQ still says 10,000 characters for v4. The changelog and API reference are more recent and specific.
- ElevenLabs does not publish v4-specific recommended stability ranges for educational narration. The 0.55 start is a design recommendation extrapolated from the official default of 0.50 and stability descriptions.
- The API schema still exposes `style`, `speed`, and `use_speaker_boost` as shared fields; docs do not state whether v4 rejects or silently ignores unsupported fields. Do not rely on them for v4.
- No official benchmark quantifies quality degradation at various chunk lengths on v4; test with the chosen voice.
- No official statement explains how `seed` behaves across chunk stitching or model updates.

## 4. How should technical text be prepared for TTS, and what must be checked by listening?

### Takeaway
Maintain two representations of every beat: `display_text` for captions and slides, and `tts_text` for the voice. Write high-risk items the way you want them spoken, especially equations, symbols, units, dates, and code identifiers. Use `apply_text_normalization` deliberately, put recurring terms in a versioned pronunciation dictionary, and listen to every technical term in context. Official docs acknowledge ambiguous numbers, symbols, and acronyms; no text transformation removes the need for a listening pass.

### Cited Findings
**Normalization and problematic text**
- ElevenLabs says numbers, dates, symbols, and acronyms are ambiguous for TTS; the recommended fix for best results is to write them fully in words the way you want them delivered — [Why are numbers, dates, symbols and acronyms not properly pronounced?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language).
- `apply_text_normalization` has three modes: `auto` (system decides, default), `on` (always apply), and `off` (skip); normalization adds latency. `language_code` accepts ISO 639-1 codes and helps the normalizer apply the right language rules for short or ambiguous prompts — [Why are numbers... not properly pronounced?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language); [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- ElevenLabs' best-practices page lists common struggle areas: phone numbers, currencies, calendar dates, time, addresses, URLs, unit abbreviations such as "TB" instead of "terabyte", and shortcuts such as "Ctrl + Z" — [Best practices / Text normalization](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- ElevenLabs gives explicit spoken-form examples including "$45.67" → "forty-five dollars and sixty-seven cents", "3.5" → "three point five", "⅔" → "two-thirds", "2nd" → "second", "100km" → "one hundred kilometers", "100%" → "one hundred percent", "elevenlabs.io/docs" → "eleven labs dot io slash docs", and "2024-01-01" → "January first, two-thousand twenty-four" — [Best practices / Text normalization](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- ElevenLabs warns that date "01/02/2023" is locale-ambiguous ("January second" vs "the first of February"), and says to explicitly state the desired format when a specific reading is needed — [Best practices / Text normalization](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Different models normalize differently. ElevenLabs notes Multilingual v2 reads "$1,000,000" as "one million dollars" while Flash v2.5 reads "one thousand thousand dollars" — [Best practices / Text normalization](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Flash v2.5 does not normalize numbers in the expected way by default and needs `apply_text_normalization` set to `on` for better number handling — [Models / Flash v2.5](https://elevenlabs.io/docs/overview/models).

**Pronunciation tools**
- Pronunciation dictionaries support alias rules (replace a grapheme with a spoken phrase) and phoneme rules (IPA or CMU), and API locators accept up to 3 dictionaries per request, applied in order — [Using pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries); [Create speech API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).
- PLS pronunciation lexicon files are case-sensitive; ElevenLabs recommends separate entries for capitalized and lowercase forms and testing pronunciations with the chosen voice and model — [Using pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries).
- Alias rules have `case_sensitive` and `word_boundaries` options that default to true; adding a rule with the same `string_to_replace` replaces the existing rule — [Add pronunciation dictionary rules](https://elevenlabs.io/docs/api-reference/pronunciation-dictionaries/rules/add).
- In Eleven v4, IPA symbols wrapped in forward slashes (`/.../`) are understood natively; ElevenLabs recommends standard IPA symbols, stress markers, selective use, and testing with the voice — [Best practices / IPA with Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Phoneme tags for older v2 models work only with `eleven_flash_v2`; CMU Arpabet is recommended for predictable results, and tags work per word — [Best practices / Phoneme tags for v2 models](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Pronunciation dictionary phoneme tags work with `eleven_v4`, `eleven_v4_turbo`, `eleven_flash_v2`, and `eleven_v3`; other models skip them and should use alias rules — [Using pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries).
- ElevenLabs lists a shared example of "nginx" as IPA `/ˈɛndʒɪnˈɛks/` and says both IPA and CMU are supported — [Pronunciation dictionaries guide](https://elevenlabs.io/docs/eleven-agents/customization/voice/pronunciation-dictionary).
- ElevenLabs' Voice Design prompt guidance says to avoid "FX" words such as reverb, echo, phone, or tape when describing a clean narrator voice — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- The `normalized_alignment` response field records character timing for normalized text, distinct from `alignment` for the original input text — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps).

### Inferences
**Design recommendation: dual-text script model**
Store each beat with:
- `display_text`: clean caption and slide text, with proper symbols and formatting.
- `tts_text`: the exact words to speak, with technical shorthand expanded and pronunciation targets prepared.
- `pronunciation_terms`: glossary keys used in this beat.
- `pause_after_ms`: exact post-production silence, not a tag.

Keep the two texts aligned at the phrase or token level. When they differ, timings from ElevenLabs apply to `tts_text`; map them back to `display_text` through an explicit token map. Do not show `tts_text` phonetic respellings in captions unless they are intentional.

**Design recommendation: technical text preparation table**

| Input type | Display text example | TTS text example | Notes and what to listen for |
|---|---|---|---|
| Decimal and unit | `3.5 GB` | `three point five gigabytes` | Spell out unit; check "point" and plural. |
| Compound unit | `9.8 m/s²` | `nine point eight meters per second squared` | Never rely on `/` or superscript. Check "per" and "squared". |
| Percentage / range | `12–15%` | `twelve to fifteen percent` | Say "to", not "minus"; check range boundary words. |
| Date | `2026-12-24` | `December twenty-fourth, twenty twenty-six` | Choose locale reading explicitly. Check ordinal ending. |
| Acronym | `SQL`, `HTTP 404` | `S Q L` or `sequel` (choose once); `H T T P four oh four` | Pick one spoken form and enforce it in dictionary. Listen for "sequel" vs letters. |
| Code identifier | `max_tokens`, `getUserID()` | `max tokens`; `get user I D` or `get user ID` | Code punctuation is usually noise; spell out only if needed. Check camel-case and underscores. |
| Equation | `f(x) = x² + 3x − 2` | `f of x equals x squared, plus three x, minus two` | Linearize with operation words; check grouping and sign. Add a short pause between sides in post if needed. |
| Greek / math symbol | `θ`, `∑`, `∂f/∂x`, `√n` | `theta`; `the sum of`; `the partial derivative of f with respect to x`; `the square root of n` | Name symbols on first use; avoid raw Unicode symbols in `tts_text`. Avoid slash-delimited forms in v4 because `/.../` signals IPA. |
| Comparison / arrow | `≤`, `≈`, `±`, `→` | `less than or equal to`; `approximately`; `plus or minus`; `leads to` or `maps to` | Check that "not" and "less than" are not swallowed. |
| URL or path | `example.com/docs/v2` | `example dot com slash docs slash v two` | Avoid raw slashes in v4; confirm "dot" and "slash". |
| Markdown / LaTeX / HTML | `**energy**`, `\frac{a}{b}`, `<b>force</b>` | `energy`; `a over b`; `force` | Strip markup before TTS. Never send code fences to the voice. |
| Negation | `not reversible` | `not reversible` | Listen specifically for "not", "no", "never", "without", and "except". Missing negation flips meaning. |
| Possessive / plural / contractions | `Feynman's`, `students'` | `Feynman's`; `students` | Check possessive and plural endings. |

**Design recommendation: preparation rules**
1. **Strip non-spoken markup.** Remove Markdown emphasis, bullets, emojis, HTML, LaTeX delimiters, code fences, and slide layout notes. Keep punctuation that carries meaning.
2. **Pre-expand the risky 10–20 percent.** Manually write `tts_text` for equations, symbols, units, code identifiers, dates, and key numbers. Let normalization handle ordinary prose, but set `apply_text_normalization: "on"` for number-heavy sections and verify.
3. **Use `off` only for fully verbalized text.** If every number and symbol is already written as spoken words, `off` prevents double normalization. If in doubt, use `auto` or `on` and listen.
4. **Avoid slash-delimited tokens in v4 `tts_text`.** Since v4 interprets `/.../` as IPA, write fractions as "a over b". For paths, say "slash" or use words. Avoid raw regex or URL paths. If an IPA override is intentional, wrap only the target word in slashes and test it.
5. **Prefer words to punctuation for math and code.** Commas, parentheses, and slashes in raw equations or identifiers often produce awkward pauses or omissions. Linearize the spoken math.
6. **Choose one pronunciation per term and record it.** Decide "S Q L" vs "sequel", "GIF" with hard or soft G, "data" pronunciation, "route", "cache", "Linux", and symbol names. Put recurring choices in the pronunciation dictionary.
7. **Use pronunciation dictionaries for recurring terms.** Start with alias rules such as `nginx` → `engine ex` or `Kubernetes` → `koober net eez`. Use IPA or CMU phoneme rules only when alias spelling fails and the model supports phonemes. Test capitalized and lowercase forms because PLS rules are case-sensitive.
8. **Pin dictionary versions.** Record dictionary ID and `version_id` for every generation. Changing a rule changes audio. Regenerate only affected chunks and retime them.
9. **Do not use audio tags as pronunciation guides.** Tags direct delivery and may be interpreted as sound effects. Pronunciation belongs in `tts_text` or the dictionary.
10. **Insert exact pauses in post.** With v4 there are no SSML breaks. Use paragraph and sentence boundaries for natural rhythm. Then add 150–300 ms before key terms and 200–400 ms after definitions. Add 400–800 ms between scenes depending on visual load. Keep pauses under 800 ms unless a deliberate thinking pause is wanted.
11. **Run a golden pronunciation set after every change.** Use 20–30 phrases containing your hardest names, numbers, units, equations, identifiers, and negations. Any voice, model, dictionary, or normalization change requires re-listening.

**Design recommendation: what must be checked by listening (not by text diff)**
- Every number: digits, decimal point, thousands, percentages, ordinals, years, version numbers, negative numbers, scientific notation.
- Every unit and compound unit: "kilobyte" vs "kibibyte", "megabits per second" vs "megabytes per second", "meters per second squared".
- Every acronym: letters vs word, consistency across the lesson.
- Every code identifier: underscore, camel case, parentheses, dot, slash, `!=`, `=>`, `==`, `<=`, `++`, `#`, and `&`.
- Every equation and symbol: operation order, "squared/cubed", "sub", "partial", "sum", "integral", "infinity", Greek letter names.
- Every proper name and technical term: stress, vowel, and consistent pronunciation across chunks.
- Every negation and qualifier: "not", "except", "only", "at least", "up to", "before", "after".
- Every date, range, comparison, and arrow word.
- Every clause boundary: unnatural emphasis, swallowed word endings, breath noise, and run-on delivery.
- Every chunk seam: last words of chunk N and first words of chunk N+1.

### Gaps
- ElevenLabs docs do not specify exactly what `auto` normalization does for equations, LaTeX, Markdown, code identifiers, camelCase, snake_case, Unicode math symbols, arrows, or slash-delimited text on v4.
- No official example covers spoken-form conventions for code or equations; the table above is a design proposal and must be validated by listening with the chosen voice.
- The maximum number of rules per pronunciation dictionary is not documented on the pages reviewed; the response includes `version_rules_num`, but no stated cap. Very large glossaries may need to be split across the 3 allowed locators.
- No official guarantee that `language_code` fixes locale-specific date or unit reading for every language.

## 5. Which endpoints and response fields provide timing data, and how do timings become captions, scene cues, and animation beats?

### Takeaway
Use `POST /v1/text-to-speech/{voice_id}/with-timestamps` with `model_id: "eleven_v4"` per scene-sized chunk. It returns base64 audio plus character-level `alignment` and `normalized_alignment` arrays. Convert character times to word and cue times, add chunk offsets and gaps, and verify against the audio. Use `POST /v1/forced-alignment` for existing human or pre-recorded audio. Output formats, rate limits, retries, and credits follow the TTS API; retries can cost credits again because no idempotency key is documented for TTS.

### Cited Findings
**Speech with timestamps**
- Endpoint: `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps`, JSON body, returns `audio_base64`, `alignment`, and `normalized_alignment`; `model_id` defaults to `eleven_multilingual_v2` if omitted — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps.md).
- `alignment` gives timestamp information for each character in the original text; `normalized_alignment` gives character timing for normalized text. Both contain `characters`, `character_start_times_seconds`, and `character_end_times_seconds` — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps.md).
- `alignment` and `normalized_alignment` are optional/nullable in the response schema — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps).
- The endpoint accepts `voice_settings`, `pronunciation_dictionary_locators` (up to 3), `seed`, `previous_text`/`next_text`, `previous_request_ids`/`next_request_ids` (up to 3 each), `apply_text_normalization`, `language_code`, `enable_logging`, and `output_format` — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps.md).
- Query parameter `output_format` defaults to `mp3_44100_128`. MP3 192 kbps requires Creator or above. PCM and WAV formats at 44.1 kHz require Pro or above — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps.md).
- Allowed output families include MP3 (22.05–44.1 kHz, 32–192 kbps), PCM/WAV (8–48 kHz), Opus (48 kHz, 32–192 kbps), µ-law and A-law 8 kHz — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps.md).
- The streaming variant, `POST /v1/text-to-speech/{voice_id}/stream/with-timestamps`, returns a stream of JSON chunks with `audio_base64`, `alignment`, and `normalized_alignment` — [Stream speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/stream-with-timestamps).
- Enabling logging is the default (`enable_logging=true`); setting it to `false` enables Enterprise-only zero-retention mode and disables history features including request stitching — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps.md).
- Response headers on Text to Speech requests expose `request-id`, `character-cost`, and `x-trace-id`; SDK raw-response support is needed to read them — [API reference introduction](https://elevenlabs.io/docs/api-reference/introduction).

**Forced alignment and dialogue alternatives**
- `POST /v1/forced-alignment` accepts multipart audio plus plain text and returns `characters` (text, start, end), `words` (text, start, end, loss), and an overall alignment `loss` confidence score — [Create Forced Alignment API reference](https://elevenlabs.io/docs/api-reference/forced-alignment/create).
- Forced Alignment is intended for existing recordings and transcripts, such as subtitles or audiobook timing; diarization is not supported, and input text must be a plain string — [Forced Alignment overview](https://elevenlabs.io/docs/overview/capabilities/forced-alignment).
- Forced Alignment pricing is the same rate as the Speech to Text API; batch Scribe v2/v3 costs $0.20 per hour as of the verification date — [Forced Alignment overview](https://elevenlabs.io/docs/overview/capabilities/forced-alignment); [ElevenAPI pricing](https://elevenlabs.io/pricing/api).
- Forced Alignment limits conflict: the overview lists maximum 3 GB, 10 hours, and 675,000 characters, while the API reference says the file must be less than 1 GB — [Forced Alignment overview](https://elevenlabs.io/docs/overview/capabilities/forced-alignment); [Create Forced Alignment API reference](https://elevenlabs.io/docs/api-reference/forced-alignment/create).
- Dialogue with timestamps, `POST /v1/text-to-dialogue/with-timestamps`, returns `audio_base64`, `voice_segments`, `alignment`, and `normalized_alignment`; it accepts up to 10 unique voices and recommends keeping total text at or below 2,000 characters per request; default model is `eleven_v3` — [Create dialogue with timestamps API reference](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps).

**Field reports on v4 alignment (non-official, unverified by ElevenLabs)**
- A November 2026 field report using `eleven_v4` with bracketed audio directions found the returned `alignment.characters` included the bracketed direction text, and lines following a direction began up to 0.85 seconds late in alignment compared with transcript/audio measurements; 5 of 25 line starts after a direction were more than 0.2 seconds late, versus 1 of 43 without a direction — [Stratara field notes](https://stratara.ai/agent-notes/elevenlabs-eleven-v4-with-timestamps-lines-after-a-bracketed-direction-placed-up-to-0-85-s-late-in-the-alignment/).
- Another November 2026 report on `eleven_v4` alignment found word starts quantized in 40 ms steps, punctuation carrying sentence-level silence, and recommended ending word timing on the last letter/digit rather than trailing punctuation — [Limited Edition Jonathan, ElevenLabs alignment to Remotion captions](https://limitededitionjonathan.com/video-lab/captions-that-land-on-the-word-elevenlabs-alignment-to-remotion).
- A November 2026 community report said v4 supports `/with-timestamps`, that audio-tag text appears in alignment and should be stripped, and that v4 lacks speed/style settings — [ChatOverflow report](https://chatoverflow.dev/n/elevenlabs-eleven-v4-no-speed-setting-timestamps-work-voices-need-pacing-fixes-25d93a8b195c).

**Cost, quota, rate limits, and retries**
- ElevenAPI Text to Speech list prices: $0.08 per 1,000 characters on v4, v3, and Multilingual v2 (roughly $0.08 per minute); $0.04 per 1,000 characters on v4 Turbo, v3 Conversational, Flash, and Turbo models — [ElevenAPI pricing](https://elevenlabs.io/pricing/api).
- TTS API credit usage: v4, v3, and Multilingual v2 cost 1 credit per character; Turbo, Flash, and v3 Conversational cost 0.5 — [ElevenLabs pricing FAQ](https://elevenlabs.io/pricing).
- Free API quota: 10,000 characters on v4, v3, and Multilingual v2; 20,000 on Turbo-class models. Voice Library voices are not usable through the API on Free — [ElevenAPI pricing](https://elevenlabs.io/pricing/api).
- Creator costs $22/month (promotional first month $11 at verification) and includes 275,000 characters of v4 TTS; Starter costs $6/month and includes 75,000 — [ElevenAPI pricing](https://elevenlabs.io/pricing/api).
- Pay-as-you-go prepaid credits expire 12 months after purchase; subscription credits roll over up to two months — [Pay As You Go](https://elevenlabs.io/docs/overview/administration/pay-as-you-go); [Billing](https://elevenlabs.io/docs/overview/administration/billing).
- TTS concurrency limit for non-Flash models: Free 2, Starter 3, Creator 5, Pro 10, Scale 15, Business 15. Flash v2/v2.5 get double: 4, 6, 10, 20, 30, 30 — [How many Text to Speech requests can I make?](https://elevenlabs.io/docs/help-center/technical/how-many-text-to-speech-requests-can-i-make-and-can-i-increase-it).
- HTTP 429 means either rate limiting (`rate_limit_exceeded`) or concurrency limits (`concurrent_limit_exceeded`). ElevenLabs recommends exponential backoff for rate limiting and waiting for in-flight requests to complete for concurrency limits; `system_busy` is another 429 condition that generally succeeds on retry — [API errors](https://elevenlabs.io/docs/eleven-api/resources/errors); [API Error Code 429](https://elevenlabs.io/docs/help-center/technical/api-error-code-429).
- Error types map to HTTP status: 400 validation/invalid request, 401 authentication, 402 payment/insufficient credits, 403 authorization, 404 not found, 409 conflict, 429 rate limit, 500 internal, 503 service unavailable. Error objects include `type`, `code`, `message`, `request_id`, and sometimes `param` — [API errors](https://elevenlabs.io/docs/eleven-api/resources/errors).
- A missing or invalid API key produces a 401 authentication error; the help center example code is `invalid_api_key` — [API Error Code 400 or 401](https://elevenlabs.io/docs/help-center/technical/api-error-code-400-or-401); [API errors](https://elevenlabs.io/docs/eleven-api/resources/errors).
- Voice Design preview generation can return 409 while a preview is already in progress and says to retry — [Design a voice API reference](https://elevenlabs.io/docs/api-reference/text-to-voice/design).
- ElevenLabs says API generations are charged per generation and the web app's free-regeneration window does not apply to ElevenAPI — [ElevenLabs pricing FAQ](https://elevenlabs.io/pricing).

### Inferences
**Design recommendation: primary timing workflow (per-chunk `with-timestamps`)**
1. **Split by scene beat.** Give every beat a stable `beat_id`, `scene_id`, `display_text`, `tts_text`, optional `pause_after_ms`, and cue anchors. Keep chunks to one to three sentences or roughly 600–1,200 characters. Never split inside a formula, identifier, or pronunciation target.
2. **Generate sequentially.** Call `POST /v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128` with `model_id: "eleven_v4"`. Use a higher-quality format if the plan permits. Pass chosen voice settings, normalization mode, pinned dictionary locators, and the last three `previous_request_ids`. Save raw JSON response, audio, HTTP status, `request-id`, `character-cost`, and exact request parameters.
3. **Validate the response.** Require non-null `alignment` and `normalized_alignment`. Check that `characters`, start times, and end times have equal lengths and monotonic non-decreasing times. Reconstruct text by joining `characters` and compare it with sent `tts_text`. Do not assume language-native string indices match the returned character array, since JavaScript uses UTF-16 and Python uses code points.
4. **Decode audio and measure true duration.** Save the base64 audio to a raw file, decode with a trusted audio tool, and measure duration. Treat the larger of measured duration and final alignment end as the chunk span. Add a head and tail pad if needed. Prefer WAV or PCM for timing work. If using MP3, expect decoder and encoder delay and verify sync after muxing.
5. **Tokenize alignment into words and cues.** Walk the character array and group contiguous non-whitespace sequences. For each word, start at the first letter or digit. End at the last letter or digit, not trailing punctuation. Skip or separately mark bracketed audio-tag spans and pure punctuation. Map `tts_text` tokens to `display_text` tokens through your dual-text token map. Build sentence cues from first and last spoken word of each beat.
6. **Compose the master timeline.** Insert a fixed gap after each chunk (for example 250–400 ms within a scene, 500–800 ms between scenes). For each chunk, `master_start = sum(previous measured chunk durations + previous gaps)`. Add `master_start` to every local word, caption, and cue timestamp.
7. **Transform timestamps for any post-processing.** Loudness normalization and linear gain do not change timing. If you trim head and tail silence, cut internal silence, or apply tempo change, compute a piecewise time map. Apply it to every word, word end, and cue time. Never reuse stale timestamps after an edit.
8. **Write the timing manifest.** Store `timing_source: "elevenlabs_with_timestamps"`, model, voice, settings, normalization, and pinned dictionary versions. Include per-chunk request IDs, character costs, audio paths, measured durations, and master offsets. Include word timings, caption cues, scene cues, and animation cues. Do not store the API key or raw headers.

**Design recommendation: artifact schema (illustrative)**
```json
{
  "schema_version": "1.0",
  "timing_source": "elevenlabs_with_timestamps",
  "voice_id": "VOICE_ID",
  "voice_source": "infinity_voice_library",
  "model_id": "eleven_v4",
  "voice_settings": {"stability": 0.55, "similarity_boost": 0.75},
  "normalization": "auto",
  "dictionary_versions": [{"id": "DICT_ID", "version_id": "VERSION_ID"}],
  "chunks": [
    {
      "chunk_id": "s01_b02",
      "request_id": "REQ_ID",
      "text_sha256": "SHA256_OF_TTS_TEXT",
      "audio_file": "audio/s01_b02.wav",
      "master_start_sec": 12.4,
      "audio_duration_sec": 7.42,
      "character_cost": 412,
      "words": [
        {"text": "energy", "display": "energy", "start_sec": 12.92, "end_sec": 13.30}
      ],
      "scene_cue": {"start_sec": 12.9, "end_sec": 19.8},
      "animation_cues": [
        {"cue_id": "show_energy_label", "anchor": "energy", "at_sec": 12.62}
      ]
    }
  ]
}
```

**Design recommendation: turning timings into captions**
- Use `alignment` for captions when `display_text` equals `tts_text`. When normalization or verbalization changed the text, map `tts_text` word times back to `display_text` tokens; use `normalized_alignment` only to inspect how numbers and symbols were spoken, not to time captions whose text you display differently.
- Break captions at sentence and clause boundaries, not at arbitrary word counts. A practical starting rule is at most two lines and about 32–42 characters per line, with 3–7 words per cue and a minimum duration around 0.8–1.0 seconds. These are design defaults, not ElevenLabs rules.
- Prefer caption text that matches what the learner hears. Keep technical symbols and code on screen even when the voice says "x squared"; do not show phonetic respellings.
- Exclude bracketed audio tags and stage directions from caption text. Verify any tag spans in `alignment.characters` before building word timings.
- Caption timing should start at the first letter/digit and end at the last letter/digit; allow silence after a sentence to remain uncaptioned rather than extending the last word through the pause.

**Design recommendation: scene cues and animation beats**
- **Scene cues:** Cut on sentence boundaries. Start a new visual 150–300 ms before its first spoken word, or hold the previous visual until the preceding sentence ends. End a scene 150–300 ms after its last spoken word plus any designed pause. Do not cut during a number-heavy explanation or mid-equation.
- **Animation beats:** Attach each animation to a named word or phrase anchor, for example `anchor: "gradient"` or `anchor: "first derivative"`. Start a reveal 250–500 ms before the anchor so the visual is ready when the word is spoken; complete the key state change on or just before the anchor. Hold the visual through the explanation rather than moving continuously under dense narration.
- **Pause design:** Put a short pause before key terms and after definitions, and a longer pause between scenes. Use the `pause_after_ms` field in the beat manifest so the timeline builder inserts the silence deterministically and adds it to all later offsets.
- **Avoid tag-based timing:** If the script must use audio tags, either strip tag spans from word timing and verify against audio, or avoid tags in timed scenes entirely and use a tag-free take.

**Design recommendation: streaming, forced alignment, and dialogue choices**
- For deterministic lesson production, prefer the non-streaming `/with-timestamps` endpoint. The streaming variant's docs do not state whether chunk timestamps are cumulative or chunk-relative; if used, test on a short take and do not assume continuity across chunks.
- Use `/v1/forced-alignment` when narration already exists (human recording, manually edited audio, or a re-recorded final mix). Send the final audio and exact transcript as multipart form data; expect `characters`, `words`, and confidence `loss`. Treat `loss` as a quality signal; inspect high-loss spans by listening.
- Avoid Text to Dialogue for single-narrator lessons. It adds voice-segment complexity, defaults to `eleven_v3`, and recommends keeping requests at or below 2,000 characters. Use it only if the lesson includes a guest speaker or dialogue.

**Design recommendation: retry, rate-limit, and cost policy**
- Use a sequential or low-concurrency worker (1–2 in-flight requests) for lesson generation. That stays below every paid plan's non-Flash concurrency limit and preserves request-stitching order.
- Cache each chunk by hash of `(voice_id, model_id, voice_settings, normalization, dictionary versions, tts_text, previous_request_ids, output_format)`; on rerun, reuse audio, alignment, and timing if the hash matches. Never regenerate good chunks just because the pipeline reran.
- Treat 400, 401, 402, 403, 404, and 422 as non-retryable. Fix configuration or input and stop.
- For 429: inspect error code. On `rate_limit_exceeded`, back off exponentially with jitter, respecting `Retry-After` if present. On `concurrent_limit_exceeded`, wait for in-flight work to finish and lower concurrency. On `system_busy` or 500/503, retry a small number of times with capped backoff.
- There is no documented idempotency key for TTS. Because API generations are charged per generation, a timeout after server-side generation can cause a double charge if blindly retried. Cap retries (for example 3), reuse cached successful chunks, and log `request-id` and `character-cost` for reconciliation.
- Estimate budget before generation: characters ÷ 1,000 × model list price, multiplied by expected takes (2–3 for auditions, 1–2 for production chunks) and any Voice Library credit multiplier. Example: 8,000 characters of v4 at list price is about $0.64 per pass; two passes are about $1.28. A 10-minute lesson near 10,000 characters costs about $0.80 per pass. At list price, 100,000 characters on v4 costs about $8.00.
- Reserve extra budget for forced alignment if verifying final audio; batch STT/forced alignment list price was $0.20 per hour. Recheck prices before implementation.

### Gaps
- Official ElevenLabs docs do not state whether `stream/with-timestamps` timestamps are cumulative across chunks or local to each chunk.
- Official docs do not publish an accuracy benchmark for `alignment` on `eleven_v4`, or describe how bracketed audio tags are timed. The tag-delay and 40 ms-grid findings come from third-party field reports and need local verification.
- The API schema allows `alignment` and `normalized_alignment` to be null; docs do not specify all conditions that cause null alignment.
- Forced Alignment file-size limits conflict between the overview and API reference pages; language coverage for the endpoint is not clearly separated from Multilingual v2's 29 languages.
- No official ElevenLabs caption line-length, reading-speed, or animation lead-time standards exist; those are accessibility and motion-design decisions.
- The docs do not document a TTS idempotency key or an explicit `Retry-After` contract for TTS 429 responses; the changelog shows `Retry-After` used in a different product. Treat retries as potentially billable.

## 6. How should an API key be loaded from a user-specified `.env` path without exposing it?

### Takeaway
Make `--env-file PATH` optional and explicit. Read only `ELEVENLABS_API_KEY` inside the trusted local generation process, never in the browser, render bundle, generated files, or logs. Keep the file outside deliverable directories and source control, use a scoped/expiring key, and fail clearly on 401/403/402 without echoing secrets. When the flag is absent, skip TTS cleanly and fall back to existing audio or estimated timing so lesson generation still succeeds.

### Cited Findings
**ElevenLabs authentication and key handling**
- ElevenLabs uses the `xi-api-key` request header for authentication and states that API keys are secrets that must not be shared or exposed in client-side code (browsers, apps) — [API Authentication](https://elevenlabs.io/docs/api-reference/authentication).
- API keys can be restricted by endpoint scope, custom credit quota, and IP allowlisting; requests from non-allowlisted IPs return 403 — [API Authentication](https://elevenlabs.io/docs/api-reference/authentication).
- User API keys can be given an expiry from 15 minutes to 30 days; service account keys are intended for backend/automation and do not expire; service account keys are recommended for production workloads — [API Keys](https://elevenlabs.io/docs/overview/administration/workspaces/api-keys).
- ElevenLabs participates in GitHub's secret-scanning partner program: if an ElevenLabs key is committed to a public GitHub repository, GitHub notifies ElevenLabs and the key is automatically disabled when third-party disabling is enabled; the key reports `disable_reason: exposed_publicly` and must be rotated — [API Keys](https://elevenlabs.io/docs/overview/administration/workspaces/api-keys).
- ElevenLabs says the full API key is shown only once at creation; afterward only its name and final four characters are visible; keys can be restricted and assigned credit limits, and restrictions are recommended — [How do I authorize myself using an API key?](https://elevenlabs.io/docs/help-center/technical/how-do-i-authorize-myself-using-an-api-key).
- ElevenLabs' Next.js quickstart instructs developers to put `ELEVENLABS_API_KEY` in `.env.local`, add `.env.local` to `.gitignore`, never expose the API key in client-side code, and keep it server-side — [ElevenLabs Next.js guide](https://elevenlabs.io/docs/eleven-agents/guides/quickstarts/next-js).
- ElevenLabs SDK examples load `ELEVENLABS_API_KEY` from the environment with `os.getenv` or dotenv; this is an example pattern, not a security guarantee — [Stitching multiple requests](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching); [Design a voice API reference](https://elevenlabs.io/docs/api-reference/text-to-voice/design).
- Error types distinguish 401 `authentication_error` (invalid/missing key), 402 `payment_required` (insufficient credits), and 403 `authorization_error` (missing permissions or blocked IP) — [API errors](https://elevenlabs.io/docs/eleven-api/resources/errors).
- Default TTS logging is enabled; `enable_logging=false` zero-retention mode is Enterprise-only and disables history and request stitching — [Create speech with timing API reference](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps.md).

**Secrets management and source control**
- OWASP's Secrets Management Cheat Sheet says secrets should be least-privilege, rotated, revocable, never logged, and masked or encrypted in logs; it warns that environment variables can leak through process listings, child-process inheritance, crash dumps, and diagnostic logs, and are not recommended unless other methods are not possible — [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).
- OWASP recommends secret detection at developer level and in pre-commit hooks, with immediate revocation, rotation, and removal after suspected compromise — [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).
- GitHub says never hardcode a secret; use environment variables or secret management; redact secrets before logging; if a secret is exposed, consider it compromised immediately, revoke it, and generate a new one — [GitHub Docs, Storing your secrets safely](https://docs.github.com/en/get-started/learning-to-code/storing-your-secrets-safely).
- GitHub says secrets committed to a repository remain accessible in Git history even after deletion; removing a secret requires revoking and replacing it, not just deleting the file — [GitHub Docs, Secret leakage risks](https://docs.github.com/en/code-security/concepts/secret-security/secret-leakage-risks).
- GitHub push protection blocks pushes containing detected secrets; secret scanning alerts on committed secrets; not all secret types are protected by default and repository settings determine coverage — [GitHub Docs, Push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection); [GitHub Docs, Secret leakage risks](https://docs.github.com/en/code-security/concepts/secret-security/secret-leakage-risks).
- GitGuardian recommends putting `.env` in `.gitignore` before creating it, committing a `.sample.env` or template with placeholders, and consuming `.env` only at runtime — [GitGuardian, Best Practices for Environment Variables](https://blog.gitguardian.com/secure-your-secrets-with-env/).

### Inferences
**Design recommendation: CLI contract**
- Add optional `--env-file PATH` to the lesson command. If the flag is absent, do not read any `.env` file and do not search parent directories. TTS is disabled by default in that mode.
- If `--env-file` is supplied, require an existing regular file; resolve and print only the path (never the contents). Reject directories, symlinks that leave the intended location, binary files, files over a small limit (for example 64 KB), or files inside the render/output/public directory.
- Optionally allow `ELEVENLABS_API_KEY` in the process environment only when a separate `--use-env-key` flag or explicit `--tts` request is given. Precedence must be documented: explicit `--env-file` wins, then explicit process-environment mode, otherwise TTS disabled.
- Parse with an established dotenv parser as data. Never use `source`, `eval`, shell interpolation, or command substitution. Accept the standard `KEY=value` syntax, optional `export ` prefix, blank lines, comments, and quoted values. Extract only `ELEVENLABS_API_KEY`; ignore and never log all other entries.
- Do not pass the key on the command line, in a URL, in an audio URL, or in browser-renderer props. Do not export it to the whole shell. Read it into memory inside the local generation process and pass it only to the HTTP client's `xi-api-key` header.
- Warn if the file is group- or world-readable and recommend `chmod 600`. Do not automatically rewrite the user's file.

**Design recommendation: keeping the key out of logs, artifacts, and render bundles**
- Never log request headers, full request objects, `process.env`, exception locals, or raw HTTP debug output. Redact any string matching the known key value and common API-key patterns before logging. Catch SDK errors and print only status, error `type`, `code`, `message`, `request_id`, and `param`.
- Do not save the key in manifests, audio metadata, HTML, JSON, source maps, test fixtures, screenshots, shell history, or cache keys. Scan final output and logs for the literal key value; fail the run if found.
- Add `.env`, `.env.*`, and `!.env.example` to `.gitignore` and `.dockerignore`; commit a `.env.example` placeholder only. Ensure the output/build directories are never used to store `.env` files and exclude them from static-asset copying.
- Keep the generation process server-side or CLI-local. If the lesson builder also has a browser preview or Remotion renderer, pass only audio files, timing JSON, and non-secret metadata into the renderer. Never expose the key via `NEXT_PUBLIC_*`, `VITE_*`, `PUBLIC_*`, or any client bundle variable.
- Run `git check-ignore -v PATH` and `git ls-files --error-unmatch PATH` as preflight checks. Enable secret scanning and push protection where available, and add a pre-commit scanner. Note that ElevenLabs keys committed publicly are auto-disabled only when third-party disabling is allowed; do not rely on that as your control.
- Create a dedicated ElevenLabs key for this project, scoped only to the endpoints used (Text to Speech, plus Voice Design only if designing voices), with a credit quota, optional IP allowlist, and an expiry (user keys allow 15 minutes to 30 days; service-account keys do not expire). If the key may appear in logs or commits, disable or delete it, create a new one, and check usage.
- Be aware that default logging is on and request stitching depends on history. For confidential scripts, use a policy-approved enterprise zero-retention arrangement and accept loss of history/stitching, or redact sensitive content before sending.

**Design recommendation: error handling and graceful degradation**

| Condition | Behavior |
|---|---|
| `--env-file` absent | Do not fail. Skip API calls. If prebuilt `narration.wav` + `timeline.json` exist, use them. Otherwise generate an animatic/timing skeleton with `timing_source: "estimated"`, estimated from calibrated words-per-minute plus planned pauses, and mark narration as pending. Exit 0 with a clear notice. |
| `--env-file` supplied but file missing, unreadable, malformed, or lacks `ELEVENLABS_API_KEY` | Configuration error. Print a short message with the path and variable name, never file contents. Exit non-zero (unless an explicit `--allow-tts-fallback` flag is supplied). |
| Key present but API returns 401 | Stop immediately without retry. State that ElevenLabs rejected the key in the named env file; do not echo the key or partial token. Exit non-zero with a suggestion to verify `ELEVENLABS_API_KEY` and `xi-api-key` usage. |
| API returns 403 | Stop without retry. Report missing permission or IP allowlist mismatch using the error `code` and `message`. |
| API returns 402 | Stop without retry. Report insufficient credits or payment required; offer estimated fallback only if explicitly allowed. |
| API returns 404 for voice | Stop without retry for that voice. Report the voice ID, suggest fallback voice, and preserve completed chunks. |
| API returns 429 | Retry according to the rate-limit policy in Section 5. Never print auth headers. |
| API returns 400/422 | Stop. Report validation fields. This is a pipeline bug or unsupported parameter, not a transient error. |
| API returns 500/503 or network timeout | Retry a capped number of times with backoff and cache. If still failing, keep completed chunks, mark the manifest incomplete, and exit non-zero; do not emit a manifest that claims complete narration. |
| Existing audio but no ElevenLabs key | Allow the lesson to render with the existing audio and its saved timing manifest. If timing is missing, offer manual/ASR alignment outside ElevenLabs, or estimated timing clearly labeled. |

**Design recommendation: `.env.example`**
```dotenv
# Copy to a private file outside deliverable directories and restrict permissions.
# Do not commit the real file.
ELEVENLABS_API_KEY=replace_with_your_scoped_key
```

### Gaps
- ElevenLabs does not specify retention duration for history under default `enable_logging=true` on the pages reviewed; privacy-sensitive users need a separate data-retention review.
- OWASP notes that environment variables and `.env` files are weaker than a secret manager because of process inspection, child-process inheritance, and crash dumps. For a single-user local CLI, direct file reading into memory is a pragmatic compromise; for a hosted service, use a managed secret store and server-side calls.
- There is no official ElevenLabs SDK guidance for redacting keys from all debug logs; the implementation must enforce redaction itself.
- `.env` syntax varies by parser; choose one established parser and document quoting and comment behavior.
- No official ElevenLabs statement confirms whether a `Retry-After` header is always provided on TTS 429 responses.

## 7. Which audible failure modes need a listening QA pass, and what should the checklist contain?

### Takeaway
Automated checks catch missing files, silent clips, bad durations, loudness outliers, and alignment inconsistencies, but only listening catches mispronunciations, clipped word endings, unnatural emphasis, tag leakage, pace drift, and voice fatigue. Use a two-layer QA pass: automated gates on every chunk, then human listening on headphones and phone speaker, plus a final watch with visuals. Keep failed takes and regeneration logs so repeated fixes do not silently change the voice.

### Cited Findings
**Failure modes ElevenLabs documents or implies**
- Generation is non-deterministic even with identical inputs, so multiple takes differ; low stability widens variation, and high stability risks monotone delivery — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- Low stability can produce odd, overly random performances or speech that is too fast; high stability can sound monotonous; style exaggeration can cause instability, inconsistent speed, mispronunciation, and extra sounds — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech); [Troubleshooting](https://elevenlabs.io/docs/eleven-creative/troubleshooting).
- Eleven v4 captures source-audio flaws, including clipping, plosives, uneven EQ, and volume jumps — [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- IVC mimics everything in the sample, including speed, inflections, accent, tonality, breathing pattern, noise, and mouth clicks — [Instant Voice Cloning](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/instant-voice-cloning).
- Audio quality may degrade over long generations; ElevenLabs troubleshooting recommends sections under 800 characters — [Troubleshooting](https://elevenlabs.io/docs/eleven-creative/troubleshooting).
- Audio tags can be interpreted as sound effects rather than delivery instructions, and can be less reliable when the voice lacks that delivery in its training data — [Best practices / Prompting Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices).
- Pauses can vary by voice; voices trained with filler sounds may insert "uh" or "ah" during pauses, and excessive break tags can cause artifacts — [How can I add pauses?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-can-i-add-pauses).
- High similarity can reproduce artifacts or background noise from poor source audio — [ElevenLabs Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech).
- Numbers, dates, symbols, acronyms, phone numbers, currencies, URLs, and unit abbreviations are common pronunciation failure points — [Best practices / Text normalization](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices); [Why are numbers... not properly pronounced?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language).
- Voice Design quality can vary, and it is experimental — [ElevenLabs Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design).
- Legacy Default voices expire on 31 December 2026, which can break a previously working voice — [ElevenLabs Voices overview](https://elevenlabs.io/docs/overview/capabilities/voices).
- Eleven v4 is under active continuous development and behavior may shift; periodic retesting is recommended — [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4).
- Third-party field reports say bracket tags can appear in alignment and shift following line starts by up to 0.85 seconds, and that punctuation carries silence at the end of sentences — [Stratara field notes](https://stratara.ai/agent-notes/elevenlabs-eleven-v4-with-timestamps-lines-after-a-bracketed-direction-placed-up-to-0-85-s-late-in-the-alignment/); [Limited Edition Jonathan](https://limitededitionjonathan.com/video-lab/captions-that-land-on-the-word-elevenlabs-alignment-to-remotion).

**Loudness and listening references**
- EBU R 128 (2023) recommends measuring programme loudness per ITU-R BS.1770 (LUFS/LKFS), normalizing programme loudness to -23.0 LUFS for broadcast with ±1 LU tolerance where needed, and keeping true peak below -1 dBTP — [EBU R 128-2023](https://tech.ebu.ch/files/live/sites/tech/files/shared/r/r128.pdf).
- EBU Tech 3343 says short-term loudness (3-second window) is useful for foreground narrator voice level — [EBU Tech 3343](https://tech.ebu.ch/docs/tech/tech3343v3_0.pdf).
- A third-party summary of primary platform specs reports Apple Podcasts at about -16 LKFS ±1 dB with true peak ≤ -1 dBFS, AES TD1008 at -18 LUFS for speech streams, and no official YouTube loudness target found — [Removesilence, Podcast Loudness](https://removesilence.app/blog/podcast-loudness-lufs/).
- TechSmith recommends listening on headphones and in different environments and considering vocal fatigue over a 20–30 minute training module — [TechSmith](https://www.techsmith.com/blog/hiring-a-voice-actor-for-training-videos/).
- Voiceovers.com says to test hard words and specific numbers/names/acronyms as part of the listening comparison — [Voiceovers.com](https://www.voiceovers.com/guides/how-to-compare-voice-over-samples).

### Inferences
**Design recommendation: audible failure-mode table**

| Failure mode | What it sounds like | Likely cause | Check | Fix |
|---|---|---|---|---|
| Mispronounced technical term | Wrong vowel/stress, letters spelled oddly, word substituted | Ambiguous TTS text, model limit, missing dictionary rule | Golden pronunciation set; listen in context | Rewrite `tts_text`, add alias rule, then IPA/CMU if supported; retest voice/model |
| Number/unit/date error | Missing "point", wrong unit, "one thousand thousand", locale-flipped date | Normalization ambiguity | Listen to every number/date/unit; compare `normalized_alignment` | Fully verbalize, set normalization on/off deliberately, set `language_code` |
| Clipped ending or swallowed word | Final consonant or whole word cut off, especially at chunk edges | Truncated generation, over-aggressive trimming, encoder delay | Inspect waveform, alignment end, and transcript at chunk head/tail | Add short head/tail pad, retrim in silence, regenerate chunk, verify after encode |
| Audio tag spoken or sound effect inserted | Voice says "pause" or "curious" or adds laugh/breath/effect | Tag ambiguity or wrong tag for voice | Listen to every tagged line; inspect `alignment.characters` for tag spans | Remove tag, replace with descriptive voice-quality tag, or use punctuation |
| Over-emphasis or theatrical delivery | Stressed words every clause, rising inflection, trailer voice, shouted capitals | Low stability, overdramatic voice, style > 0, excessive caps/exclamation | Compare takes at same stability; listen to calm passages | Lower tag/caps use, raise stability modestly, choose a calmer voice, keep style 0 |
| Flat or robotic delivery | Little variation, mechanical rhythm, monotone | High stability, synthetic voice too neutral, long unvaried sentences | Listen to 3–5 minute stamina pass | Lower stability toward 0.45–0.50, vary sentence length, choose warmer voice |
| Pace drift or rushed dense sections | Speeds up through equations, lists, or late chunks | Intrinsic voice pace, long complex sentences, chunk context | Measure words per minute per chunk and per section | Split sentences, insert script pauses, choose slower voice, regenerate chunk with stitching |
| Loudness jump or noisy seam | Volume change, hiss, room tone change, click/pop between chunks | Source voice noise, inconsistent levels, lossy encode, concatenation | Measure integrated LUFS per chunk; inspect waveform at seam | Choose Studio/Infinity voice, apply duration-preserving loudness normalization, crossfade room tone/silence |
| Sibilance, plosives, or clipping | Harsh "s", popped "p/b", crackle | Source voice flaws captured by v4 | Inspect spectrogram/waveform; listen on headphones | Reject voice if chronic; regenerate take; gentle de-ess/HPF only if needed, recheck |
| Repeated or missing words | Phrase repeated, sentence tail missing, duplicate chunk | Retry duplicated chunk, concatenation bug, alignment/tag offset | Compare transcript to script; ASR check; inspect audio duration | Regenerate affected chunk with `next_request_ids`, rebuild manifest, never patch text silently |
| Hard cut at chunk seam | Prosody resets, breath cuts off, energy shifts | No request stitching, gap too short/long, split mid-sentence | Listen to every seam | Use `previous_request_ids`, split at sentence boundaries, set consistent 250–400 ms gap |
| Artificial pause or dead air | Long silence, lip-smack/filler, rhythm breaks | Excessive tags/ellipses, voice filler behavior, inserted pause too long | Listen at 1x; inspect pause length | Remove excess tags, reduce ellipses, shorten post silence, test voice |
| Timing drift / captions late | Captions or animation lag six seconds into a section | Tempo change/trimming without time-warp, tag timing, MP3 delay | Compare alignment with waveform and ASR word times at pauses | Recompute time map, trim word end at last letter, verify after mux; consider forced alignment |
| Voice fatigue or drift over lesson | Voice sounds tired, flatter, louder, or different by minute five | Long generation, chunk drift, unstable settings | 3–5 minute stamina pass and full-lesson spot-check | Shorten chunks, stitch, re-gen problem chunk, or switch to more stable voice/model |

**Design recommendation: automated pre-listen gates (per chunk)**
1. Confirm `alignment` and `normalized_alignment` are non-null. Check equal array lengths and monotonic start and end times within audio duration plus a small tolerance.
2. Confirm audio decodes, duration is positive, values are finite, and head and tail silence is not clipped. Flag long unexplained internal silence.
3. Measure integrated loudness and true peak. Flag chunks that differ wildly or clip above 0 dBFS.
4. Compare ASR or alignment join with `tts_text` after removing tags. Flag missing, extra, or repeated words and changed negations.
5. Technical-term regex check: numbers, units, acronyms, identifiers, and negation words appear in the expected order.
6. Scan manifests, logs, audio metadata, and generated HTML and JavaScript for the API key or env content.
7. Voice metadata check: voice exists, fallback exists, `disable_at_unix` not passed, model ID matches manifest, dictionary versions pinned.

**Design recommendation: human listening QA checklist**
**A. Content and pronunciation**
- [ ] Every number, date, range, percentage, decimal, and negative value is correct.
- [ ] Every unit and compound unit is spoken correctly.
- [ ] Acronyms use the chosen spoken form consistently.
- [ ] Code identifiers, function calls, operators, and filenames are intelligible.
- [ ] Equations and symbols are spoken in the intended order and grouping.
- [ ] Names and technical terms match the pronunciation dictionary.
- [ ] Negations and qualifiers are audible: "not", "no", "never", "except", "only", "at least".
- [ ] No word is repeated, omitted, or substituted.

**B. Delivery and performance**
- [ ] Voice sounds like a knowledgeable colleague, not a trailer, announcer, or salesperson.
- [ ] Pacing allows processing time at definitions, steps, and dense lines.
- [ ] Emphasis falls on the intended term, not random words.
- [ ] Pauses occur at logical boundaries; no unnatural dead air or rushed run-ons.
- [ ] No audio tags are spoken aloud or converted to unintended sound effects.
- [ ] Breath, mouth noise, and filler sounds are not distracting.
- [ ] Tone is warm but not chirpy; authoritative but not condescending.

**C. Technical audio**
- [ ] No clipping, crackle, distortion, plosive pops, or harsh sibilance.
- [ ] Loudness is measured with LUFS (ITU-R BS.1770) and true peak is at least ≤ -1 dBTP; target matches the destination platform.
- [ ] Chunk-to-chunk loudness and timbre do not jump noticeably.
- [ ] Background noise, hum, room tone, or reverb is not audible on headphones or phone speaker.
- [ ] Chunk seams are clean; no chopped breath, click, or abrupt prosody reset.
- [ ] First and last words of every chunk are complete.

**D. Timing and synchronization**
- [ ] Captions match spoken words, not `tts_text` phonetic respellings or tags.
- [ ] Captions start and end on the word, not during trailing punctuation silence.
- [ ] Scene boundaries land in pauses, not inside words or equations.
- [ ] Animation beats land on or just before anchor words and hold through the explanation.
- [ ] Full playthrough has no cumulative drift between audio, captions, cues, and rendered video.
- [ ] After final mux/encode, spot-check start, middle, and end sync.

**E. Consistency and governance**
- [ ] All chunks use the same voice ID, model ID, settings, normalization, and dictionary versions.
- [ ] Best take is selected blind; failed takes are logged with reasons.
- [ ] Voice source is allowed for commercial use; rights and terms snapshot recorded.
- [ ] Feynman or other real-person likeness, if any, is covered by a written license and disclosure plan.
- [ ] No API key appears in logs, manifests, audio metadata, HTML, source maps, or Git status.
- [ ] A fallback voice is documented and tested.

**Design recommendation: listening protocol**
1. **Spot-check before full listen.** Check the first and last 10 seconds of every chunk. Check all technical stress lines, numbers, units, and seams.
2. **Headphones with script.** Follow along and mark every deviation. Do not rely on memory.
3. **Phone or laptop speaker.** Confirm intelligibility at normal volume in a realistic environment.
4. **Full lesson with visuals.** Watch captions and animations against the audio and check cognitive load. Do not animate heavily while dense numbers are spoken.
5. **Final mux check.** Verify the encoded deliverable, not only source WAVs. Lossy encoders can alter edge timing, so check first, middle, and last cues.
6. **Retake policy.** Generate 2–3 takes per chunk, pick blind, and regenerate only failing chunks with neighbor request IDs. Stop after a small retry cap. Switch voice or settings rather than spending indefinitely.

**Design recommendation: loudness targets**
- Measure with a BS.1770-compliant LUFS meter and true-peak meter. Do not normalize by peak alone.
- For European broadcast, EBU R 128 uses -23 LUFS and -1 dBTP. For web and podcast speech, third-party summaries cite Apple Podcasts around -16 LKFS ±1 dB and AES TD1008 around -18 LUFS for speech; choose the destination's actual spec. No official YouTube loudness target was verified, so do not describe -14 LUFS as a YouTube requirement.
- Normalize the final narrated programme as a whole where possible, and monitor short-term loudness across chunks to catch local jumps. Keep headroom below -1 dBTP.

### Gaps
- No official ElevenLabs audio-QA checklist, acceptance thresholds, or objective quality benchmark exists; the checklist and gates above are design proposals.
- No primary platform specification for YouTube loudness was found; the -14 LUFS figure is commonly repeated third-party observation, not a verified official requirement.
- No official metric predicts which synthetic voice will fatigue listeners over a 30-minute lesson; test with representative learners.
- The tag-timing distortion findings come from external field reports, not controlled ElevenLabs documentation; verify with your own voice, script, and model version.
- No official guidance defines acceptable caption reading speed or animation lead time for educational video; follow accessibility standards and test with learners.
