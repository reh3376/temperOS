//! The reader held to Forge at the commit in `contracts/forge.pin`, which
//! `contracts/fetch_forge.py` fetches into `.forge/`. Without it these tests fail; they are never
//! skipped.
//!
//! - `vectors`: Forge's vectors, every spec hash stored in Forge, the governed list of causes,
//!   and the digest against the published SHA-256 examples.
//! - `compare`: the same answer as Forge's own Python reader, for documents the vectors do not
//!   hold.
//! - `faults`: a reader broken in one way is caught.
//! - `model`: the threat model beside this crate names only tests this binary runs and lines
//!   the CI workflow holds, and the CI job and the library's functions are as it says.

mod compare;
mod faults;
mod forge;
mod generate;
mod model;
mod vectors;
