#!/bin/bash
# Per-proof licence maps for the LWM and STP lanes from the 1 Jan custody archive (Drive), streamed into $TMPDIR.
# LANES = space-separated lane:corpus pairs (default 'lwm:lwm stp2:stp'; STP v2 ids are stp2:<n>).
# Writes $R/work/v07/<corpus>/lane_licence.jsonl (id, source_licence, code_sha256). Private scratch only.
set -euo pipefail
module load eth_proxy
A=gdrive:proto-lean-corpus/formalmath-02/custody-archive/fm02-custody-20270101.tar.zst
cd $TMPDIR
LANES=${LANES:-lwm:lwm stp2:stp}; M=''; for x in $LANES; do M="$M work/lanes/${x%%:*}/items.jsonl"; done
rclone cat $A | zstd -dc | tar -x $M
ls -la work/lanes/*/items.jsonl
for x in $LANES; do
  l=${x%%:*}; n=${x##*:}; mkdir -p $R/work/v07/$n
  $PY -c "
import json, hashlib, collections, sys
C = collections.Counter()
with open('work/lanes/$l/items.jsonl') as f, open('$R/work/v07/$n/lane_licence.jsonl.tmp', 'w') as o:
    for l in f:
        j = json.loads(l); C[j['source_licence']] += 1
        o.write(json.dumps(dict(id=j['id'], source_licence=j['source_licence'], code_sha256=hashlib.sha256(j['code'].encode()).hexdigest())) + '\n')
print('$l->$n', sum(C.values()), dict(C))
"
  mv $R/work/v07/$n/lane_licence.jsonl.tmp $R/work/v07/$n/lane_licence.jsonl
done
