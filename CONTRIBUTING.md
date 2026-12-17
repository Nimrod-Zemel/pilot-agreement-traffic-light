# Contributing

Thank you for reading this far. The skill is small on purpose, and most useful changes are small too.

## What a good change looks like

- **A check that reads a clause better.** The checks are closed questions in `data/tables.json`. A check has to follow from what the guide says the clause is for. A check that brings in a rule from outside the guide needs the author's approval first: open an issue.
- **A sentence that reads better.** Every sentence is in `data/strings.json`, in Hebrew and in English. Advice is a suggestion, never an order, and a red one leaves the call with the founder. The self-check enforces this, and it will tell you.
- **A bug in the engine.** Add the test that fails first.

## What is out of scope

- Contract wording, clause templates and legal advice. The skill is a business view, and that line does not move.
- A list of clauses to refuse. By the author's decision, what not to accept follows from what should be there.
- Pricing a pilot.

## Before you open a pull request

```bash
python3 tools/build.py     # self-check, examples, tests
python3 tools/mutate.py    # needed when the engine changed
```

The skill folder has a twin inside [bizdev-cbo](https://github.com/Nimrod-Zemel/bizdev-cbo). A change inside `skills/pilot-agreement-traffic-light` is made in both places, and the `twin` workflow fails until it is. Say in the pull request that the twin needs the same change, and the maintainer will carry it over.

## House rules

- Python 3.9 and the standard library only. No packages.
- No em dashes or en dashes anywhere.
- Examples are invented. Never put a real agreement, a real customer or a real founder's file in the repository.
- Commits follow Conventional Commits.
