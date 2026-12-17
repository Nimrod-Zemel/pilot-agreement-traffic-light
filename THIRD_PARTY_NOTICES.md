# Third-Party Notices

Traffic-Light Pilot Agreements is licensed under Apache-2.0. This file records material of other projects that was adapted in this repository, and nothing else. Ideas and patterns learned from reading other projects are in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

`tests/test_repo.py` checks this file against the tree on every build and in CI. A file that carries a `THIRD-PARTY:` line must be listed here. A file listed here must exist and carry that line. The license text of every source is in [`licenses/`](licenses), unmodified.

The adaptation was first made in american-business-playbook, by the same author, and reached this repository from there.

## founder-skills, Copyright 2026 lool ventures, Apache License 2.0

- Source: https://github.com/lool-ventures/founder-skills
- Commit: `9861bb5fcd7349805d787d298435053375e0288b` (v0.28.0)
- License text: `licenses/Apache-2.0-lool-ventures.txt`
- Marker: `THIRD-PARTY: founder-skills`

Derived, modified:

- `README.md` and `README.he.md`: the page structure of founder-skills' `README.md` (a header image and a badge row, one block per part under the same four labels, getting started, what to expect on a first run, how it works, development, contact), and its `<picture>` pattern for a dark and a light image. Every word and every picture was written for this skill.

## Used, not distributed

Nothing in this section is copied into the repository or into the release package.

- **GitHub Actions**: `actions/checkout`, `actions/setup-python` and `actions/attest-build-provenance` (MIT), referenced by commit in `.github/workflows/`.
- **Inter**, the typeface of the README pictures (SIL Open Font License 1.1), and **librsvg**, which renders them. Both are installed on the machine that draws the pictures. Neither is in the repository.

## The guide

The two reading copies under `docs/guide` are the author's own guide. They are not third-party material and they are not open source: `docs/guide/README.md` states their copyright.
