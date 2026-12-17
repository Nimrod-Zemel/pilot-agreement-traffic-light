# Changelog

## 0.1.0 (2026-12-17)

The first version.

### What is in it

- The fourteen clauses of the traffic-light guide in three tiers, and 22 closed checks about them.
- The evidence gate: an answer about a text is recorded only with a quote that is in the text.
- The color table: tier and state give a color and a suggested action, and the worst color is the overall color.
- Four pages, in Hebrew and in English: the card, the negotiation list, the business page for the lawyer, and the comparison between two rounds.
- The tone rules as data, checked by the self-check: advice is a suggestion, never an order, and a red leaves the call with the founder.
- Fifteen commands, and an agreement file that holds every round.

### The author's decisions this version rests on (17 December 2026)

- The skill may score and recommend. It says that this is a recommendation only, leaves some doubt, and leaves the decision with the founder.
- There is no separate list of what not to accept. It follows from what should be there.
- The skill is a repository of its own, and a copy of it lives inside bizdev-cbo. Every change is made in both.

### What was measured

- Tests: 185, run on Python 3.11, 3.12 and 3.13 on the machine that built this version.
- Mutation run over the six engine files: 295 small changes, and a test noticed every one.
- The package was built twice and gave the same bytes.
- The copy inside bizdev-cbo was compared with this one, file by file, and they are the same.

### What was not checked

- A session with a model. The behavior cases under `evals/` are written and none was run.
- Installing the package in the Claude apps, and installing the plugin in Claude Code.
- A real agreement. Every text in the tests is invented.
- Founders reading a card.
- Python 3.9, 3.10 and 3.14, which CI runs, and Windows, which nothing runs.
- An outside security scan.
