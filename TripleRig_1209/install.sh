#!/usr/bin/env bash
# usage: curl -fsSL <raw url of this file> | bash -s <commit>
set -e
C="$1"; [ -n "$C" ] || { echo "need commit"; exit 1; }
U="https://raw.githubusercontent.com/TheBarnyard/ChatGPT-Pendulum-Project/$C/TripleRig_1209"
D="$HOME/Desktop/TripleRig1209"
mkdir -p "$D/ArduinoSlave_Fine" && cd "$D"
curl -fsSL "$U/FILES" -o FILES && curl -fsSL "$U/SHA256SUMS" -o SHA256SUMS
while read -r f; do [ -n "$f" ] && curl -fsSL "$U/$f" -o "$f"; done < FILES
sha256sum -c SHA256SUMS && echo "INSTALLED in $D"
