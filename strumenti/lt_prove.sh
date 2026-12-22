#!/bin/bash
# Rigenera le regole di Sense da LanguageTool e toglie quelle che sbagliano i propri esempi o segnalano frasi giuste.
set -e
L=en-US,en-GB,de,de-CH,fr,es,pt-BR,pt-PT,nl,pl,ru,el,ro,sv,da,ar,ja,zh,it,ca,sk,sl,gl,fa
S=/home/claude/AstrariaSense
export ASTRARIA_SENSE_DATI=$S/dati
rm -f $S/dati/lt/escluse.txt
python3 /home/claude/strumenti/lt_regole.py > /dev/null 2>&1
(cd $S && cargo build --release 2>&1 | grep -E "^error" -A5 || true)
$S/target/release/astraria-sense --esempi $L escludi 2> $S/dati/lt/escluse.txt > /dev/null
python3 /home/claude/strumenti/lt_regole.py > /dev/null 2>&1
(cd $S && cargo build --release 2>&1 | grep -E "^error" -A5 || true)
for l in ${L//,/ }; do $S/target/release/astraria-sense --esempi $l corpus 80 | awk -v l=$l -v s=$(case $l in en-*|de*|fr|pt-*|nl|es|ca|pl|ru|ro|sv|da|sk) echo 2;; *) echo 3;; esac) '$1+0>=s {sub(":","",$2); print l"\t"$2}'; done >> $S/dati/lt/escluse.txt
python3 /home/claude/strumenti/lt_regole.py 2>&1 | grep -v XML | sed -E 's/ escluse dalle prove.*//'
(cd $S && cargo build --release 2>&1 | grep -E "^error" -A5 || true)
