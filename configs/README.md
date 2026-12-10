# Configuration policy

The DPC4 fork's baseline JSON is not copied into this repository until it has been inspected from the pinned checkout. `p09_policy_overrides.json` contains only the verified-at-build-time policy names. `scripts/apply_config.py` copies an actual baseline JSON and changes the LLC replacement field; it refuses to guess which cache object is the LLC.

The two required configurations are the DPC4 `1C.fullBW` and `1C.limitBW` files. Their exact paths and their LLC policy must be recorded in `docs/BASELINE_FACTS.md` and `logs/build_log.md` after cloning.
