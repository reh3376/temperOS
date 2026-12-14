# Shared by the stand-in's scripts (POSIX sh). Every fact goes to the serial console as one line:
#   REPORT v=1 role=standin phase=<facts|keys|crash|agent|step|log> key=value ...
# A value never holds a space.
G=8be4df61-93ca-11d2-aa0d-00e098032b8c   # the firmware's global variables
L=4a67b082-0a4c-41cf-b6c7-440b29bb8c4f   # the boot loader interface: systemd-boot sets these
EV=/sys/firmware/efi/efivars
byte() { od -An -tu1 "$EV/$1-$G" 2>/dev/null | awk '{print $5; exit}'; }
lvar() { if [ -e "$EV/$1-$L" ]; then tail -c +5 "$EV/$1-$L" | tr -d '\0' | sed 's/.*\\//'; else echo none; fi; }
arg() { tr ' ' '\n' < /proc/cmdline | sed -n "s/^standin\.$1=//p" | tail -1; }
say() { echo "REPORT v=1 role=standin $*" > /dev/ttyS0 2>/dev/null; echo "REPORT v=1 role=standin $*"; }
up() { cut -d' ' -f1 /proc/uptime; }
esp() {
  p=$(bootctl --print-esp-path 2>/dev/null)
  if [ -n "$p" ]; then echo "$p"; return; fi
  for d in /efi /boot; do [ -d "$d/EFI" ] && { echo "$d"; return; }; done; echo /efi
}
list() { l=$(ls "$1" 2>/dev/null | tr '\n' ',' | sed 's/,$//'); echo "${l:-none}"; }
count_boot() {   # once per boot, and only when the data partition is mounted
  mkdir -p /run/standin; [ -e /run/standin/counted ] && return
  if mountpoint -q /data; then echo $(( $(cat /data/boots 2>/dev/null || echo 0) + 1 )) > /data/boots; sync; fi
  touch /run/standin/counted
}
boots() { if mountpoint -q /data; then cat /data/boots 2>/dev/null || echo 0; else echo none; fi; }
datastate() {
  if mountpoint -q /data; then echo mounted
  elif [ -e /dev/mapper/data ]; then echo open-not-mounted
  elif [ -e /dev/disk/by-partlabel/data ]; then echo locked
  else echo missing; fi
}
blessed() { /usr/lib/systemd/systemd-bless-boot status 2>/dev/null || echo unknown; }
pcr7() { cut -c1-16 /sys/class/tpm/tpm0/pcr-sha256/7 2>/dev/null || echo none; }
ring() {   # how many keys the kernel holds on one of its key rings
  n=$(awk -v r="$1:" '$8 == "keyring" && $9 == r { print $10; exit }' /proc/keys)
  case $n in empty) echo 0;; "") echo absent;; *) echo "$n";; esac
}
# The version is in this unified kernel image's own signed command line. The scenario is a file
# the host puts on the boot partition before the boot.
VERSION=$(arg version); VERSION=${VERSION:-1}
SCENARIO=$(tr -cd 'a-z' 2>/dev/null < "$(esp)/standin/scenario" | cut -c1-16); SCENARIO=${SCENARIO:-none}
