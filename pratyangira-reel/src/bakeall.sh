#!/bin/bash
# resumable full-quality bake of every set
cd "$(dirname "$0")"; D=/tmp/claude-0/s/792872091202/scratchpad/plates; mkdir -p $D/done
for x in ${@:-sets:s1a sets:s1b sets2:s2a sets2:s2b sets2:s3a sets2:s3b sets2:s3c sets2:s4a sets2:s4b sets2:s4c sets2:s5a sets2:s5b sets2:s5c sets3:s6a sets3:s6b sets3:s6c sets3:s6d sets3:s7a0 sets3:s7a sets3:s7b sets3:s7c sets3:s7d sets3:s8a sets3:s8b sets3:s8d sets3:s9a sets3:s9b sets3:s9g sets3:s9c sets3:s9f sets3:s9w sets3:s9e sets3:s10a sets3:s10c sets3:s11a sets2:s11 sets2:s11f}; do
 f=${x%%:*}; n=${x##*:}; [ -e $D/done/$n ] && continue; s=$(date +%s)
 /tmp/claude-0/s/792872091202/scratchpad/venv/bin/python $f.py $n > $D/done/$n.log 2>&1 && touch $D/done/$n; echo "$n $(( $(date +%s)-s ))s $( [ -e $D/done/$n ] && echo ok || echo FAIL)"
done
[ -z "$1" ] && $(dirname "$(pwd)" >/dev/null; echo) /tmp/claude-0/s/792872091202/scratchpad/venv/bin/python sets4.py bake > $D/done/cs.log 2>&1
