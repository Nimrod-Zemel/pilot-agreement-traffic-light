## What changes

## Checks

- [ ] `python3 tools/build.py` passes: the self-check, the examples and the tests
- [ ] A change to the engine: `python3 tools/mutate.py` leaves no survivor
- [ ] A change inside `skills/pilot-agreement-traffic-light`: the same change is made in the copy inside bizdev-cbo, and `python3 tools/twin.py --against <that copy>` says the two are the same
- [ ] Nothing here words a contract clause or gives legal advice
