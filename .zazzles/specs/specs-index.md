# Refactor specification index

Use one row per proposed refactor. Link the ID to its specification and
summarize the behavior or responsibility that needs to change. Read the
[authoring guide](README.md) before adding the first entry.

| ID and specification | Purpose | Finding references | Status | Independent review and reviewed revision | Draft implementation and verification | Owner approval and merge |
|---|---|---|---|---|---|---|
| [RF-001](RF-001-flask.md) | Check Flask and token compatibility | PyPI via pip-audit, see design | Proposed | Independent design review passed, SHA-256 `a85512113968b2554d78670d9b2678f8aa607510bb52ab85e68c37a32e71e210` | [Targeted](https://github.com/zazzcode/ThreatByte-fixed/pulls?q=head%3Aremediation%2Fpython-pins-s4) or [native](https://github.com/zazzcode/ThreatByte-fixed/pulls?q=head%3Atrial%2Fnative-s4), see draft test records | Pending |

Use **Proposed**, **Accepted**, **In progress**, **Verified**, **Deferred**
or **Superseded**. For deferred work, record the owner and retry condition
in the specification. Link a replacement when a design is superseded.
Pin the independently reviewed revision and link each authorized draft to it.
A PR stays in draft through independent agent review, fixes and re-review.
Link the passing review of the final head. Only the owner, once satisfied,
can mark the PR ready.

A draft remains a proposal until approved and merged. Record owner approval,
signed decisions and merge separately. For mutually exclusive drafts from the
same parent, link each draft with its verification evidence and pros and cons.
