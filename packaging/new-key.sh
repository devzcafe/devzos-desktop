#!/bin/bash
# Run ONCE, by the owner: makes the key that signs devzOS updates, and the key that lets the Release workflow write to the packages repository.
# The secret halves go to ~/devzos-keys, never into this folder. Whoever has them can send software to every devzOS computer.
set -eo pipefail; H=$(dirname "$(readlink -f "$0")"); O=${1:-$HOME/devzos-keys}; P=$H/devzos-archive.asc; umask 077
[ ! -e "$P" ] || { echo "There is a key already ($P). A new one would cut off every installed devzOS."; exit 1; }
[ ! -e "$O" ] || { echo "$O is there already. Look inside before you move it away."; exit 1; }
for c in gpg ssh-keygen; do command -v $c >/dev/null || { echo "$c is missing"; exit 1; }; done
mkdir -p "$O"; GNUPGHOME=$(mktemp -d); export GNUPGHOME; trap 'gpgconf --kill all 2>/dev/null; rm -rf "${GNUPGHOME:?}"' EXIT
gpg --batch --quiet --passphrase '' --quick-generate-key 'devzOS packages <devzcafe@users.noreply.github.com>' ed25519 sign never
gpg --batch --armor --export-secret-keys > "$O/APT_SIGNING_KEY.txt"; gpg --batch --armor --export > "$O/public.asc"
ssh-keygen -q -t ed25519 -N '' -C 'devzos release workflow' -f "$O/deploy"; mv "$O/deploy" "$O/PACKAGES_DEPLOY_KEY.txt"; mv "$O/deploy.pub" "$O/deploy-key-public.txt"
install -m644 "$O/public.asc" "$P"; rm "$O/public.asc"
echo "Done. Fingerprint of the update key:"; gpg --batch --with-colons --list-keys | awk -F: '$1=="fpr"{print "  "$10; exit}'
echo "Secret files are in $O. Next steps: packaging/RELEASE.md"
