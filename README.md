# Rhapsode, Parable, and Mimesis

Rhapsode builds one verified lesson. Parable critiques and refines it. Mimesis turns one verified content scope into a captioned or narrated lesson video built with Remotion.

**v0.2.2**

## Skills

| Skill | Job | Output |
|---|---|---|
| [Rhapsode](skills/rhapsode/SKILL.md) | Build one verified lesson from supplied material or a brief | Lesson, concept ledger, model, and checks |
| [Parable](skills/parable/SKILL.md) | Critique and refine a lesson over low, medium, high, or ultra effort | Versioned lesson and review log |
| [Mimesis](skills/mimesis/SKILL.md) | Plan, script, critique, narrate, sound-design, and verify one clean-frame lesson video with Remotion | Video, presenter screenplay, critique log, v3 scene plan, timeline, sidecar/burned captions, and verification record |

Clear Guide Writing is bundled as a shared prose dependency for written lessons.

## Install

```sh
./install.sh --with-dependencies
```

Mimesis also uses the Remotion skill and, when ElevenLabs narration or sound design is enabled, the official ElevenLabs `text-to-speech` and `sound-effects` skills:

```sh
npx skills add remotion-dev/skills --skill remotion-best-practices
```

Mimesis narration is optional. Without narration it produces a clean-frame captioned explainer (`captionsMode: "burned"` + SRT). With ElevenLabs enabled (`--narrate elevenlabs --env-file /path/to/.env`), it discovers or designs expressive voices, generates stitched `eleven_v4` speech plus restrained `eleven_text_to_sound_v3` micro-SFX/room tone, and defaults to clean video pixels with `sidecar` SRT captions.

## Package

Build `.skill` archives in `dist/`:

```sh
python3 scripts/package_skill.py
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for changes since v0.1.3.
