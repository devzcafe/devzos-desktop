#!/bin/bash
# Puts a package in the signed apt source that every devzOS computer updates from.   packaging/make-repo.sh REPO_DIR stable|testing FILE.deb
# The secret key must be in gpg (GNUPGHOME). It is only used when it belongs to packaging/devzos-archive.asc
set -eo pipefail; export LC_ALL=C; umask 022; die(){ echo "$*" >&2; exit 1; }
H=$(dirname "$(readlink -f "$0")"); K=$H/devzos-archive.asc; R=$(readlink -f "$1"); S=$2; D=$(readlink -f "$3")
case $S in stable|testing) ;; *) die "stable or testing?";; esac; [ -d "$R" ] && [ -f "$D" ] || die "Folder or package not found"; [ -s "$K" ] || die "No packaging/devzos-archive.asc. Run packaging/new-key.sh first"
F=$(gpg --batch --show-keys --with-colons "$K" | awk -F: '$1=="fpr"{print $10; exit}'); gpg --batch --list-secret-keys "$F" >/dev/null 2>&1 || die "The secret key is not the one of packaging/devzos-archive.asc"
N=$(dpkg-deb -f "$D" Package); V=$(dpkg-deb -f "$D" Version); [ "$N" = devzos-desktop ] || die "Only devzos-desktop belongs here"
case $V in *~dev*|*~git*) die "$V is a test build. Set the version in packaging/changelog";; esac
cd "$R"; P=pool/$S; mkdir -p "$P"; T=$P/${N}_${V}_amd64.deb
# a version that is out never changes, and the new one must be higher or nobody gets it
[ ! -e "$T" ] || die "$V is already in $S. Set a higher version in packaging/changelog"
for f in "$P"/*.deb; do [ -e "$f" ] || continue; o=$(dpkg-deb -f "$f" Version); dpkg --compare-versions "$V" gt "$o" || die "$V is not higher than $o, which is already in $S"; done
install -m644 "$D" "$T"; ls -1 "$P"/*.deb | sort -V | head -n -3 | xargs -r rm -f -- # the last three stay
B=dists/$S/main/binary-amd64; mkdir -p "$B/by-hash/SHA256"; apt-ftparchive packages "$P" > "$B/Packages"; gzip -9nkf "$B/Packages"
# by-hash: an old Release and a new Packages from the web cache still fit together
for f in Packages Packages.gz; do cp "$B/$f" "$B/by-hash/SHA256/$(sha256sum "$B/$f" | cut -c1-64)"; done
rm -f "dists/$S/"{InRelease,Release,Release.gpg}; r=$(mktemp); ( cd "dists/$S"; apt-ftparchive -o APT::FTPArchive::Release::Origin=devzOS -o APT::FTPArchive::Release::Label=devzOS -o APT::FTPArchive::Release::Suite="$S" -o APT::FTPArchive::Release::Codename="$S" -o APT::FTPArchive::Release::Architectures=amd64 -o APT::FTPArchive::Release::Components=main -o APT::FTPArchive::Release::Acquire-By-Hash=yes release . ) | grep -v by-hash/ > "$r"
install -m644 "$r" "dists/$S/Release"; rm -f "$r"; g="gpg --batch --yes --digest-algo SHA512 -u $F"; $g --clearsign -o "dists/$S/InRelease" "dists/$S/Release"; $g -abs -o "dists/$S/Release.gpg" "dists/$S/Release"
cp "$K" devzos-archive.asc; touch .nojekyll; [ -f README.md ] || printf '# devzOS packages\n\nThe signed update source of devzOS. It is filled by the Release workflow, do not change files here by hand.\n' > README.md
echo "$N $V is in $S"
