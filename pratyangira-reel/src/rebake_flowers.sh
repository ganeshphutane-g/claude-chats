#!/bin/bash
# re-render only the layers that hold loose flowers
cd "$(dirname "$0")"; S=/tmp/claude-0/s/792872091202/scratchpad; mkdir -p $S/plates/done
for x in sets3:s7a:pet,room sets3:s6d:idol sets2:s2a:fg,homa sets2:s2b:fg sets2:s3b:shr sets2:s3c:shr sets2:s5a:t,t0 sets2:s5c:shr,boy sets3:s8a:cov; do IFS=: read f n l <<<$x
 [ -e $S/plates/done/fl_$n ] && continue; $S/venv/bin/python $f.py $n $l > $S/plates/done/fl_$n.log 2>&1 && touch $S/plates/done/fl_$n; echo "$n $l $(date +%T) $([ -e $S/plates/done/fl_$n ] && echo ok || echo FAIL)"
done
