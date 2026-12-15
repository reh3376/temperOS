#!/usr/bin/env bash
# Builds the workshop inside the pinned container image: the tools from Ubuntu's archive snapshot
# of one date, and the guest's kernels unpacked beside them. Run by the Dockerfile, as root.
#   setup.sh <snapshot date>
# A failed fetch is an error here and in every later use of apt (ADR-066, "The pins").
set -euo pipefail
SNAPSHOT=$1
here=$(cd "$(dirname "$0")" && pwd)
# shellcheck disable=SC1091
. "$here/ubuntu.conf"
fail() { echo "PROBLEM $*" >&2; exit 1; }
# When every fetch that failed is one the archive refused or never answered, one line says so. apt
# asks once for such a file, so the run passes only by running again (the model, sections 9 and 10).
unanswered() { local all some first; all=$(grep -cE '^[EW]: Failed to fetch ' "$1") || return 0; some=$(grep -cE "$APT_NO_ANSWER" "$1") || return 0; [ "$some" -eq "$all" ] || return 0; first=$(grep -m1 -E "$APT_NO_ANSWER" "$1" | sed -E 's/^[EW]: Failed to fetch [^ ]+  //; s/ \[IP: [^]]*\]$//; s/:$//; s/  +/ /g'); echo "PROBLEM the archive did not answer. Fetches that failed: $some. The first: $first. Run again once it answers" >&2; }
quiet() { local log=/tmp/apt-$1.log; shift; "$@" > "$log" 2>&1 || { tail -20 "$log" >&2; unanswered "$log"; fail "$*"; }; }
# Each step says how long it took, so the log of a build shows where a slow archive cost its time.
since=$SECONDS
took() { echo "  $1: $((SECONDS - since)) s"; since=$SECONDS; }

# The snapshot service serves a date in the future as today, so the date must be one, and past.
[[ $SNAPSHOT =~ ^[0-9]{8}T[0-9]{6}Z$ ]] || fail "the snapshot date '$SNAPSHOT' is not written as 20261212T000000Z"
now=$(date -u +%Y%m%dT%H%M%SZ)
[[ $now > $SNAPSHOT ]] || fail "the snapshot date $SNAPSHOT is not in the past (now $now)"

# apt's settings for the workshop. A failed fetch is an error. An update Ubuntu is still phasing in
# is taken like any other: without this, apt takes it on some machines and not on others, by the
# machine's id, and two builds from one snapshot differ.
cat > /etc/apt/apt.conf.d/99-test-machine <<'CONF'
APT::Update::Error-Mode "any";
APT::Get::Always-Include-Phased-Updates "true";
APT::Install-Recommends "false";
CONF
dpkg-query -W -f '${binary:Package} ${Version}\n' | sort > /opt/workshop/base.list

# 1. The base image has no CA certificates and the snapshot service is HTTPS only, so
#    ca-certificates and what it needs come from the live archive, once.
quiet live apt-get update
quiet ca apt-get install -y ca-certificates
dpkg-query -W -f '${binary:Package} ${Version}\n' | sort > /tmp/after-live.list
live=$(comm -13 /opt/workshop/base.list /tmp/after-live.list | cut -d' ' -f1 | tr '\n' ' ')
echo "from the live archive, to be replaced by the snapshot's versions: $live"
took "ca-certificates, from the live archive"

# 2. Only the snapshot remains. amd64 is added so that the guest's packages can be fetched and
#    unpacked on an arm64 machine. They are never installed.
rm -f /etc/apt/sources.list.d/*.sources /etc/apt/sources.list.d/*.list
: > /etc/apt/sources.list
# shellcheck disable=SC2059
cat > /etc/apt/sources.list.d/snapshot.sources <<SOURCES
Types: deb
URIs: $(printf "$ARCHIVE_URL" "$SNAPSHOT")
Suites: $ARCHIVE_SUITES
Components: $ARCHIVE_COMPONENTS
Signed-By: $ARCHIVE_KEYRING
SOURCES
[ "$(dpkg --print-architecture)" = amd64 ] || dpkg --add-architecture amd64
rm -rf /var/lib/apt/lists/*
quiet snapshot apt-get update
took "the snapshot's index"

# 3. What came from the live archive is put at the snapshot's version, up or down. apt never
#    names a version older than the installed one as its candidate, and the live archive moves on
#    while the snapshot does not. So these two commands, and no other, read a preferences file
#    that puts the snapshot above what is installed. Everything else is brought up to the
#    snapshot. A base image newer than the snapshot is not put back: tm.pins fails on it, and the
#    two pins are moved together.
# shellcheck disable=SC2059
origin=$(printf "$ARCHIVE_URL" "$SNAPSHOT"); origin=${origin#*://}; origin=${origin%%/*}
printf 'Package: *\nPin: origin "%s"\nPin-Priority: 1001\n' "$origin" > /opt/workshop/snapshot-first.pref
snapshot_first="-o Dir::Etc::Preferences=/opt/workshop/snapshot-first.pref"
want=()
for p in $live; do
  # shellcheck disable=SC2086
  v=$(apt-cache $snapshot_first policy "$p" | sed -n 's/^  Candidate: //p')
  [ -n "$v" ] && [ "$v" != "(none)" ] || fail "the snapshot has no $p"
  want+=("$p=$v")
done
# shellcheck disable=SC2086
quiet pin-live apt-get $snapshot_first install -y --allow-downgrades "${want[@]}"
quiet upgrade apt-get dist-upgrade -y
took "the base image, brought to the snapshot"

# 4. The tools.
# shellcheck disable=SC2086
quiet tools apt-get install -y $WORKSHOP_PACKAGES
took "the tools"

# 5. The guest's packages for x86-64: fetched, unpacked under /opt/guest and never run here.
mkdir -p /opt/guest/debs /opt/guest/x
# apt names a package of the machine's own architecture without ":amd64", and a foreign one with it.
kernel_packages() { apt-cache depends "$1:amd64" | sed -nE 's/^ *Depends: (linux-(image|modules)-[0-9][^:]*)(:amd64)?$/\1/p'; }
generic=$(kernel_packages "$GUEST_KERNEL_GENERIC" | tr '\n' ' ')
realtime=$(kernel_packages "$GUEST_KERNEL_REALTIME" | tr '\n' ' ')
[ "$(echo $generic | wc -w)" = 2 ] && [ "$(echo $realtime | wc -w)" = 2 ] || fail "the kernel packages were not found: [$generic] [$realtime]"
( cd /opt/guest/debs
  for p in $generic $realtime $GUEST_PACKAGES; do quiet "dl-$p" apt-get download "$p:amd64"; done
  took "the guest's packages, fetched"
  for d in *.deb; do dpkg-deb -x "$d" /opt/guest/x; done
  took "the guest's packages, unpacked" )
for f in "$GUEST_STUB" "$GUEST_LOADER" "$GUEST_SHELL"; do test -s "/opt/guest/x/$f" || fail "the guest lacks $f"; done
for f in "$FIRMWARE_CODE" "$FIRMWARE_VARS"; do test -s "$f" || fail "the firmware file $f is missing"; done
ls /opt/guest/x/boot/vmlinuz-* > /dev/null

apt-get clean
echo "workshop set up from the snapshot of $SNAPSHOT"
