# Rhapsode, Parable, and Mimesis

Rhapsode builds one verified lesson. Parable critiques and refines it. Mimesis turns one verified content scope into a captioned or narrated lesson video built with Remotion.

**v0.2.1**

## Skills

| Skill | Job | Output |
|---|---|---|
| [Rhapsode](skills/rhapsode/SKILL.md) | Build one verified lesson from supplied material or a brief | Lesson, concept ledger, model, and checks |
| [Parable](skills/parable/SKILL.md) | Critique and refine a lesson over low, medium, high, or ultra effort | Versioned lesson and review log |
| [Mimesis](skills/mimesis/SKILL.md) | Plan, script, critique, narrate, and verify one lesson video with Remotion | Video, screenplay, critique log, scene plan, timeline, captions, and verification record |

Clear Guide Writing is bundled as a shared prose dependency.

## Install

```sh
./install.sh --with-dependencies
```

Mimesis also requires the Remotion skill:

```sh
npx skills add remotion-dev/skills --skill remotion-best-practices
```

Mimesis narration is optional. Without narration it produces a captioned explainer. ElevenLabs narration is enabled only when requested with a user-named `.env` file.

## Package

Build `.skill` archives in `dist/`:

```sh
python3 scripts/package_skill.py
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for changes since v0.1.3.
