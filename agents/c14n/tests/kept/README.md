# Kept documents

A document on which this reader ever disagreed with Forge's Python reader is kept here, one file each, named `<what it shows>.in`. Every test run compares each one with Forge's reader at the pinned commit (`src/tests/compare.rs`), so the disagreement can never come back unnoticed.

A failing comparison saves its documents to `agents/target/c14n-differences/`. Move the ones that matter here, fix the reader, and ask Forge for the same document as a vector.
