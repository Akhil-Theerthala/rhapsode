---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Turn these service notes into an interactive HTML lesson called `lesson.html`. I need to trace which requests our token bucket rejects and diagnose surprises in the logs.

The bucket starts full with six tokens. The service adds two tokens per second continuously, up to six. Each accepted request spends one token. Each rejection costs nothing. Eight requests arrive at time zero. Three more arrive 1.25 seconds later. Keep fractional tokens between requests.
