#!/bin/sh
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Downloads a Wikipedia ZIM via Kiwix's metalink: aria2 splits it across many mirrors and checks the piece hashes;
# resumes (-c), so re-running continues a partial download. Field "zim" = file name. Afterwards run
# "Verify the Wikipedia file" (sha256 + kiwix restart).
cd /root/apps/kiwix/data || exit 1
Z="${zim:-wikipedia_en_all_maxi_2026-08.zim}"
[ -s "$Z.sha256" ] || curl -sL "https://download.kiwix.org/zim/wikipedia/$Z.sha256" -o "$Z.sha256"
exec aria2c -c --file-allocation=none --summary-interval=300 --console-log-level=warn \
  --split=16 --max-connection-per-server=4 --min-split-size=20M --uri-selector=adaptive \
  --lowest-speed-limit=500K --max-tries=0 --retry-wait=10 \
  "https://download.kiwix.org/zim/wikipedia/$Z.meta4"
