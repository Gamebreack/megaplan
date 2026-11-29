# Security policy

## Contents

| Question | Answer |
|---|---|
| Which versions get fixes? | [Supported versions](#supported-versions) |
| Where do I report? | [How to report](#how-to-report) |
| When will I hear back, and how is it fixed? | [What to expect](#what-to-expect) |

## Supported versions

Only the latest minor release gets fixes.

| Version | Supported |
|---|---|
| 2.0.x | yes |
| < 2.0 | no |

## How to report

1. Open a private report on [Gamebreack/megaplan](https://github.com/Gamebreack/megaplan/security/advisories/new): **Security → Report a vulnerability**.
2. Include the skill version, the host you ran it in, the inputs that trigger the problem (with secrets and private paths redacted), and what happened.

> Do not describe a security problem in a public issue or pull request.

## What to expect

1. An acknowledgement within 7 days.
2. A patch release with the fix.
3. Credit in the changelog, unless you ask otherwise.

## What counts

Megaplan (the `megaplan` skill) is instructions, not code. It runs only through the agent and harness that load it, so a security issue is wording that leads a compliant agent to an unsafe action.

| Counts: report privately | Does not count: use the normal channel |
|---|---|
| Guidance that makes the agent print secrets or private paths | An ordinary bug with no security effect: use the [bug issue](https://github.com/Gamebreack/megaplan/issues/new?template=bug.md) |
| Guidance that makes the agent act beyond its approved scope | A suggestion: use the [idea issue](https://github.com/Gamebreack/megaplan/issues/new?template=idea.md) |
| Guidance that makes the agent skip approval steps | A host, harness or model behaving badly: see [Out of scope](#out-of-scope) |
| Guidance that makes the agent claim results without evidence | |

`scripts/validate.py` runs `git ls-files` read-only in the repository and reads Markdown; it executes no content from the skill.

## Out of scope

Vulnerabilities in a host, harness or model. Report those to the relevant vendor.
