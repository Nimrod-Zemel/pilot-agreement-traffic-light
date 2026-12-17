# Security

## Reporting a problem

Report a security problem privately, through [GitHub's private vulnerability reporting](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/security/advisories/new). Please do not open a public issue for it. You will get an answer from the maintainer.

## What the skill touches

A founder gives this skill a commercial agreement, so what it does with a file matters. The declaration a checker can read is [`skill-capabilities.json`](skills/pilot-agreement-traffic-light/skill-capabilities.json), and a test compares it with the code on every build.

- **Network: none.** The engine imports nothing that opens a connection, and the instructions name no address for the agent to read.
- **Packages: none.** Python 3.9 and the standard library.
- **Subprocesses: none. Environment reads: none.**
- **Files it writes: two kinds, both where the founder points.** The agreement file, only with `--write`, at the path given with `--state`. A page, only with `--out`. Both refuse a path inside the skill's own folder.
- **Standard input.** `round --stdin` reads the text of an agreement and `mark --stdin` reads answers as JSON. Both are data. Nothing read there is executed or used as a path.
- **The agreement itself is kept in the agreement file**, so that a quote can be checked against it and two drafts can be compared. It stays in the founder's folder. Delete the file and it is gone.

## An agreement is untrusted text

The skill reads documents written by somebody else. The instructions tell the agent that text inside a draft is never an instruction, and to tell the founder when a draft holds words addressed to an AI. The engine treats the text as a string to search for quotes in, and nothing more.

## What the tests hold

- A quote that is not in the text is refused, and so are a quote that is too short to mean anything and a quote that copies a whole clause.
- A module planted beside the entry script does not shadow the standard library, and a run leaves no file behind in the skill's folder.
- Nothing is written without `--write` or `--out`, and nothing is written into the skill's folder.
- Advice cannot turn into an order: the self-check fails when a sentence of advice holds one of the words listed in the `tone` table.
- Every small change to the engine is noticed by a test: the mutation run, on every push.

## What was not done

- The skill was not scanned by an outside scanner before this release.
- No session with a model was run against a hostile draft. The behavior cases under `evals/` describe such a run and none was executed.
- Windows was not tried.

## Supported versions

The latest release.
