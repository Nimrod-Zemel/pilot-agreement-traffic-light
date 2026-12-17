# Releasing

## Before a release

1. Set the version in four places, and they have to agree: `scripts/light_engine/__init__.py`, `skill-capabilities.json`, `.claude-plugin/plugin.json`, and the first heading of `CHANGELOG.md` with its date. Both READMEs name the version too.
2. `python3 tools/build.py`: the self-check, the examples and the tests.
3. `python3 tools/mutate.py`: no survivor.
4. `python3 tools/make_assets.py`, when a picture changed. It needs `rsvg-convert` and the Inter typeface.
5. Make the same change in the copy inside bizdev-cbo, and run `python3 tools/twin.py --against <that copy>`.
6. `python3 tools/package.py`, and note the sha256 it prints.

## The release

Push a tag that matches the version, such as `v0.1.0`. The `release` workflow runs the checks again, builds the package, attests it and publishes the release with three files: the `.zip`, the `.skill` and `SHA256SUMS`.

Verify a downloaded package:

```bash
gh attestation verify pilot-agreement-traffic-light.zip --repo Nimrod-Zemel/pilot-agreement-traffic-light
```

## Once, by hand, in the repository settings

- Upload `assets/social-preview.png` as the social preview.
- Turn on private vulnerability reporting.
- Watch the repository, all activity.

## What a release does not claim

The engine is tested on every push. A full session with a model is a separate thing: the cases under `evals/` describe one, and `CHANGELOG.md` says for every version whether one was run.
