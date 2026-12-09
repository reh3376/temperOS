# contracts

FxTS contracts and their conformance suites. Any implementation that passes a contract's suite can replace the default.

The catalog is in [Spec 30, section 2](../docs/temperOS-design-package/specs/30-governance-and-fxts-contracts.md#2-contract-catalog).

The first contracts are a Phase 0, Part B deliverable, after the FxTS work that lets them be signed ([ADR-050](../docs/temperOS-design-package/adr/ADR-050-fxts-work-pulled-forward.md)): core local APIs, time authority, canonical value envelope, storage, edge durable log, transport, command, driver, hardware profile and role layer manifest.

## Forge at one pinned commit

temperOS conforms to Forge at one commit ([ADR-050](../docs/temperOS-design-package/adr/ADR-050-fxts-work-pulled-forward.md)). [forge.pin](forge.pin) names it, with the number of documents there that record a spec hash. [fetch_forge.py](fetch_forge.py) (Python's standard library and `git`) fetches the files the checks read from that commit into `.forge/` at the top of the repository, which git ignores:

```sh
python3 -I contracts/fetch_forge.py
```

Before it moves a fetch into place, it checks four things: the commit, that no fetched file was changed, that every file the checks read is there, and the number of hashed documents. Any difference refuses the fetch, and nothing is moved. A tree already there that fails the same checks is fetched again. The pin moves only at a gate, as its own change, and every check that reads Forge runs again on the new commit.
