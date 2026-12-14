# tests

Tests that span more than one component, including the automated power-cut and network partition harness for the lab rig. Tests for a single component live with that component.

Decisions: [ADR-046](../docs/temperOS-design-package/adr/ADR-046-first-milestone-vertical-slice.md), [ADR-047](../docs/temperOS-design-package/adr/ADR-047-pilot-lab-then-batch-line.md). Exit criteria are in the [roadmap](../docs/temperOS-design-package/90-roadmap.md).

The power-cut and partition harness is a Phase 1 deliverable and does not exist yet.

| Folder | What it is |
|---|---|
| [machine/](machine/) | The test machine: stand-in images are booted in a virtual machine with Secure Boot firmware and a software TPM, and judged from outside. It prepares exit criteria 1 to 4 of Phase 0, Part B, and the bench decides ([ADR-066](../docs/temperOS-design-package/adr/ADR-066-images-tested-in-a-virtual-machine-first.md)) |
