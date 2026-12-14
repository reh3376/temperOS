"""Signing. Every boot file is signed by `boot_file` and every kernel module by `module`, and no
other code in the test machine starts a signing tool (ADR-066, L5; a test holds it). The keys of
the key ceremony later replace the test keys here and nowhere else.
"""

import shutil
import subprocess


def boot_file(source, target, key, certificate):
    """Signs an EFI program for Secure Boot. A signature already on it is taken off first."""
    shutil.copyfile(source, target)
    subprocess.run(["sbattach", "--remove", str(target)], capture_output=True)
    done = subprocess.run(["sbsign", "--key", str(key), "--cert", str(certificate), "--output", str(target),
                           str(target)], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"sbsign {source}: {done.stderr.strip()}")


def module(source, target, key, certificate_der):
    """Signs a kernel module, as Ubuntu's kernels read it."""
    done = subprocess.run(["kmodsign", "sha256", str(key), str(certificate_der), str(source), str(target)],
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"kmodsign {source}: {done.stderr.strip()}")
