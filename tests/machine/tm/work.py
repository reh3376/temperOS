"""Where things are in the work folder, which is a Docker volume and never a folder of the repository."""

import dataclasses
import pathlib


@dataclasses.dataclass(frozen=True)
class Work:
    root: pathlib.Path

    @property
    def keys(self):
        """Private test keys. The build stage makes them and deletes them before it ends."""
        return self.root / "keys"

    @property
    def public(self):
        """Certificates and the key store's owner id: what the boot stage may know."""
        return self.root / "public"

    @property
    def small(self):
        return self.root / "small"

    @property
    def stores(self):
        return self.root / "stores"

    @property
    def standin(self):
        return self.root / "standin"

    @property
    def core(self):
        """The core image: a signed disk for each variant built, and what the build said of it."""
        return self.root / "core"

    @property
    def runs(self):
        return self.root / "run"

    @property
    def out(self):
        """What a person reads after a run: consoles, what the host read, the verdicts."""
        return self.root / "out"

    def owner(self):
        return (self.public / "owner").read_text().strip()
