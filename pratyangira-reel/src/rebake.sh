#!/bin/bash
# rebake.sh file:set:layer,layer ...   re-render chosen layers of a set at full quality
cd "$(dirname "$0")"; S=/tmp/claude-0/s/792872091202/scratchpad
for x in "$@"; do IFS=: read f n l <<<$x; $S/venv/bin/python $f.py $n $l > $S/plates/done/re_$n.log 2>&1 && r=ok || r=FAIL; echo "$n $l $(date +%T) $r"; done
