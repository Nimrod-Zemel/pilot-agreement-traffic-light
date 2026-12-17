<!-- THIRD-PARTY: founder-skills (page structure, rewritten). See THIRD_PARTY_NOTICES.md. -->
<p align="center">
  <img src="assets/header.png" alt="Traffic-Light Pilot Agreements. What to accept, what to negotiate, and where to walk away. A skill for founders." />
</p>

[![CI](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/ci.yml/badge.svg)](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/ci.yml)
[![Twin](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/twin.yml/badge.svg)](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/actions/workflows/twin.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-3FB27F.svg)](https://agentskills.io)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=fff)](https://code.claude.com/docs/en/plugins)
[![Python packages: none](https://img.shields.io/badge/python_packages-none-3FB27F.svg)](SECURITY.md)
[![Network: none](https://img.shields.io/badge/network-none-3FB27F.svg)](SECURITY.md)

**A skill that helps a founder with a pilot agreement from the business side, not the legal one, and marks it green, yellow or red, so you know what to accept, what to negotiate and where to walk away.** By [Nimrod Zemel](https://github.com/Nimrod-Zemel), built on the traffic-light guide to a pilot agreement with a design partner that [Dan Launchpad](https://www.danlaunchpad.co.il/), Tel Aviv University's venture enhancement program, gives its founders.

A first design partner sends a pilot agreement, and the founder reads it alone, the night before a call. Ask an AI and you get a confident opinion with nothing under it. This skill works the other way around. It reads the text against the fourteen clauses of the guide, and a color counts only with the sentence of the agreement it rests on. The model reads and quotes. The code checks that every quote is in the text, and computes the color from a table you can read.

Every color is a recommendation. The decision stays with the founder, and the wording stays with the lawyer.

Version 0.1.0. [עברית](README.he.md)

## Contents

- [What it does](#what-it-does)
  - [The Card](#the-card)
  - [The Negotiation List](#the-negotiation-list)
  - [The Page for the Lawyer](#the-page-for-the-lawyer)
  - [Draft Over Draft](#draft-over-draft)
  - [The color table](#the-color-table)
- [Getting started](#getting-started)
  - [Claude: desktop, web and mobile](#claude-desktop-web-and-mobile)
  - [Claude Code](#claude-code)
  - [Other agents](#other-agents)
  - [What to expect on your first run](#what-to-expect-on-your-first-run)
- [How it works](#how-it-works)
- [Development](#development)
- [Acknowledgments](#acknowledgments)
- [Contact](#contact)
- [License](#license)

## What it does

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-card.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-card-light.png">
  <img alt="" src="assets/the-card.png">
</picture>

### The Card

Every clause of the guide, with a color, the quote it rests on and a suggested action.

**What it does:**
- Reads the text against fourteen clauses in three tiers: must, wanted and jackpot
- Answers closed questions about each clause, and backs every answer with the words of the text
- Refuses an answer whose quote is not in the text, word for word
- Computes a color for every clause and for the whole agreement, from a table
- Counts how many clauses of each tier are green
- Ends with what was checked and what nobody verified

**What to provide:** The draft the customer sent, a written summary of terms, or what was agreed in conversation, in your own words.

**What you get back:** A card: the overall color as a recommendation, a table of the fourteen clauses, and each clause with its quotes and with what the text does not say.

**Example prompts:**
- "Acme sent us a pilot agreement. What do I accept, what do I negotiate, and where do I stop?"
- "Here is what we agreed on the call yesterday. Is anything missing?"
- "Is this pilot agreement fine to sign, from the business side?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/negotiation-list.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/negotiation-list-light.png">
  <img alt="" src="assets/negotiation-list.png">
</picture>

### The Negotiation List

The same clauses in the guide's order: what to ask for first, what to try for, and what to aim for.

**What it does:**
- Puts the suggested stopping points first, then the must clauses that are missing, then the wanted ones, then the jackpot
- Names, for each clause, exactly what to ask to have written
- Gives the guide's own reason for each clause as the argument
- Works before any text exists: the list to bring to a first conversation with a design partner
- Leaves the negotiation to you. It does not script it, and it does not tell you what to give up

**What to provide:** Nothing, before a first conversation. After that, the text that was read for the card.

**What you get back:** One list, most pressing first, and the clauses that are already in the text at the bottom.

**Example prompts:**
- "We meet a design partner next week. What should a pilot agreement hold?"
- "What do I ask for before I sign this?"
- "Which of these is worth fighting for?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/lawyer-brief.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/lawyer-brief-light.png">
  <img alt="" src="assets/lawyer-brief.png">
</picture>

### The Page for the Lawyer

One page that brings the business side to the venture's lawyer, so the legal hour is spent on law.

**What it does:**
- States what matters to the venture in each clause, in the guide's words
- Shows what the text says, quoted, and what is still open
- Carries your own questions for the lawyer
- Holds no contract wording, and says so at the top

**What to provide:** The text that was read for the card, and any question you want the lawyer to answer.

**What you get back:** A Markdown page to send as it is.

**Example prompts:**
- "Prepare what I bring to our lawyer about this agreement."
- "Add a question for the lawyer: does the license the customer gets limit us with other customers?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/what-moved.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/what-moved-light.png">
  <img alt="" src="assets/what-moved.png">
</picture>

### Draft Over Draft

When the next draft arrives: which clauses moved, and in which direction.

**What it does:**
- Keeps every draft as a round, with its own answers and quotes
- Compares two rounds clause by clause: better, worse or unchanged
- Records where a clause stands with the customer, as you report it: asked, agreed or refused

**What to provide:** The new draft.

**What you get back:** A new card, and one line for every clause that moved.

**Example prompts:**
- "They sent a second draft. What changed?"
- "They refused to cap our liability. Where does that leave us?"

### The color table

The guide sorts clauses into tiers. The skill puts a color on your text. The tier and what the text says give the color:

| What the text says about the clause | Must | Wanted | Jackpot |
|---|---|---|---|
| It is in the text | 🟢 fine to accept | 🟢 fine to accept | 🟢 secured |
| Part of it is there, or none of it | 🟡 to ask for before signing | 🟡 to try for | ⚪ to aim for |
| The opposite, or the customer refused | 🔴 a suggested stopping point | 🟡 to try for | ⚪ to aim for |

The overall color is the worst color on the card. A missing jackpot clause has no color and never lowers it. The table is [data](skills/pilot-agreement-traffic-light/data/tables.json), not code.

> The agent's own instructions are in [`skills/pilot-agreement-traffic-light/SKILL.md`](skills/pilot-agreement-traffic-light/SKILL.md), for whoever is curious.

## Getting started

### Claude: desktop, web and mobile

1. Download **`pilot-agreement-traffic-light.zip`** from the [latest release](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/releases/latest). Not the "Source code" files that GitHub adds on its own.
2. In Claude, open **Customize**, then **Skills**.
3. Press **+**, choose **Create skill**, then **Upload a skill**, and pick the zip.
4. Check that code execution is on, under **Settings**, then **Capabilities**.

> If Claude says a skill with this name already exists, remove the old version first. Menus move from time to time, so [Anthropic's guide to skills](https://support.claude.com/en/articles/12512180) is the reference.

### Claude Code

```text
/plugin marketplace add Nimrod-Zemel/pilot-agreement-traffic-light
/plugin install pilot-agreement-traffic-light@venture-engineer-pilot-light
```

It needs Python 3.9 or newer. There are no packages to install, and the engine never opens a network connection.

### Other agents

The skill follows the open [Agent Skills](https://agentskills.io) format and is one self-contained folder, so an agent that loads skills and runs Python should be able to use it: unzip the release package into that agent's skills folder.

**It is built for Claude and has not been tried in other agents yet, so we make no claim for them.** If you try one, [tell us how it went](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/issues).

The same skill also ships inside [bizdev-cbo](https://github.com/Nimrod-Zemel/bizdev-cbo), the full business development package. Take this repository for this one skill, and that one for all of them.

### What to expect on your first run

- **Give it the text.** Paste the draft or attach the file, in Hebrew or in English. A summary of a call works too, and is marked as your own account.
- **Name it if it stays quiet.** If the agent answers from general knowledge, say "use the pilot-agreement-traffic-light skill".
- **Every color comes with a quote.** If a quote looks wrong to you, say so. The agent reads again, and the card changes.
- **It recommends, you decide.** A red is a suggested stopping point, not an order. You know the customer and what is at stake.
- **It is not a lawyer.** It does not write clauses and does not judge wording. It prepares the page you bring to one.
- **Your agreement stays with you.** The engine works on files in your own folder and opens no network connection.

## How it works

| The model | The code |
|---|---|
| Reads the agreement, in its own language | Holds the fourteen clauses and the closed questions about each |
| Answers each question: yes, the opposite, or not in the text | Refuses an answer whose quote is not in the text, word for word |
| Copies the sentence that decides | Computes the state of every clause from the answers |
| Talks with you about the card | Computes the colors from a table, and the overall color from the colors |
| Asks what you know that the text does not show | Prints the card, the list and the page, in sentences that are data |

The model never states a color, and the code never reads the agreement. Every sentence of advice the code prints is checked by the code's own self-check: it has to read as a suggestion, it may not give an order, and a red one has to leave the call with the founder.

<details>
<summary><b>See a real card</b></summary>

The engine's own output for an invented example: Claimly, a venture, and the first draft of a pilot agreement from Acme Insurance. The full pages are in [docs/examples](docs/examples).

```text
# Traffic-light card: Acme Insurance

Round R1 (draft 1): A draft the customer sent, 2026-12-17.

**Overall: 🔴 Red.** Suggested: pause and think before going on, and the call is yours. Suggested stopping points: 3. To ask for before signing: 2. To try for: 5.

Score: Must 0 of 5 green, Wanted 0 of 5, Jackpot 0 of 4.

### 🔴 License to use feedback and code (IP)

The text says the opposite of what the guide recommends. This is a suggested stopping point: it is worth pausing to weigh whether to go on while it reads this way, and what you get in return. You know the customer, the relationship and what is at stake, and the skill does not, so the call is yours.

- Why it matters: Makes clear in advance that the rights in the outputs, ideas and insights born during the pilot are the venture's, with no limits. The customer may receive a license to use them as needed.
- It says the opposite (the outputs and insights belong to the venture): "shall be owned exclusively by Customer"
- It does not say: the venture's use with no limits
```

One round of negotiation later, [the second card](docs/examples/card-draft-2.en.md) is yellow, and [eight clauses moved for the better](docs/examples/what-moved.en.md).

</details>

The design, and what was deliberately left out: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). The method in one page: [references/method.md](skills/pilot-agreement-traffic-light/references/method.md).

## Development

Nothing to install. Python 3.9 or newer is enough.

```bash
git clone https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light.git
cd pilot-agreement-traffic-light
python3 tools/build.py     # self-check the tables, write the examples, run the tests
python3 tools/mutate.py    # change the engine in small ways, and see that a test notices each
```

Most changes are a change to a table or to a sentence, and both are JSON:

1. Edit `data/tables.json` (clauses, checks, the color table, the tone words) or `data/strings.json` (every sentence, in Hebrew and in English).
2. Run `python3 tools/build.py`. The self-check says what a change broke, and the example pages are written again.
3. Make the same change in the copy inside bizdev-cbo. `python3 tools/twin.py --against <that copy>` says whether the two are the same.

```text
skills/pilot-agreement-traffic-light/
  SKILL.md                  the method, as the model reads it
  data/tables.json          the clauses, the checks, the color table, the tone words
  data/strings.json         every sentence the engine prints, in two languages
  scripts/light.py          the entry script
  scripts/light_engine/     the engine: evidence, verdict, render, store, tables, cli
  references/method.md      the method in one page
docs/                       architecture, assumptions, releasing, the guide, the example pages
tests/                      unittest suite, standard library only
tools/                      build, package, the mutation run, the twin check, the picture generator
evals/                      behavior cases for a run with a model
licenses/                   the license text of every source, unmodified
```

More: [CONTRIBUTING.md](CONTRIBUTING.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/RELEASING.md](docs/RELEASING.md).

## Acknowledgments

Each credit is for what actually came from where. Adapted material, with commits and license texts, is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Ideas are in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

- **[Dan Launchpad](https://www.danlaunchpad.co.il/)**, Tel Aviv University. The traffic-light guide to a pilot agreement with a design partner, which this skill is built on.

## Contact

- **A clause, a check or a sentence that is wrong, and bugs:** [GitHub Issues](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/issues)
- **Security problems:** [report privately](https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light/security/advisories/new), see [SECURITY.md](SECURITY.md)
- **Dan Launchpad:** [danlaunchpad.co.il](https://www.danlaunchpad.co.il/)

## License

[Apache 2.0](LICENSE) for the software and the documentation. The two reading copies of the guide under [docs/guide](docs/guide) are not open source, and [the note next to them](docs/guide/README.md) says so.
