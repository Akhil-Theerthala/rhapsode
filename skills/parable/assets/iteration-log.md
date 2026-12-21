# Parable run log: {{Title}}

## Run

- **Request:** {{Topic, learner, purpose, and delivery format}}
- **Sources:** {{Source files or materials}}
- **Author model:** {{Model identifier}}
- **Mode:** {{self-critique, advisor, or council}}
- **Reviewer models:** {{Exact model identifiers, or the author model for self-critique}}
- **Round budget:** {{Default: 3 refinement rounds}}
- **Quality gate:** {{Default: no unresolved hard fault, every dimension at least 3, mean at least 4.0 out of 5}}
- **Run folder:** {{Path to hidden .parable/<slug>/ folder that holds versions, critiques, and the final selection}}
- **Rhapsode working files:** {{Path to hidden .rhapsode/<slug>/ folder for plans, models, exports, and verification}}

## Version history

| Version | Created after | Change summary | Rhapsode verification | Gate | Mean | Lowest dimension | Unresolved hard faults |
|---|---|---|---|---|---|---|---|
| v0 | Initial generation | {{Summary}} | {{Gate results}} | {{Pass or fail}} | {{0.00}} | {{Dimension and score}} | {{Count}} |

## Score record

| Version | Round | Reviewer | A | B | C | D | E | F | G | H | I | J | Mean | Hard faults |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v0 | 1 | {{Model}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0}} | {{0.00}} | {{0}} |

## Findings and decisions

### Round {{N}} on v{{N}}

- **Reviewer report:** {{Path}}
- **Hard faults:** {{None, or each finding ID with its resolution and evidence}}
- **Findings:**
  - {{ID, source reviewer, severity, dimension, location, evidence, consequence}} → {{accepted, rejected, or deferred}} because {{reason}}
- **Refinement:** {{What changed in the next version, or "No refinement needed"}}
- **Remaining gaps:** {{What could not be resolved}}

## Final decision

- **Selected version:** {{Path in lessons/ or requested path}}
- **Status:** {{Gate passed, or threshold not met}}
- **Reason:** {{Gate result or best-version ranking}}
- **Remaining findings:** {{List}}
- **Verification evidence:** {{Model, claim, prose, and browser checks}}
- **Limitations:** {{Self-critique bias, same context, missing reviewer, or missed browser check}}
