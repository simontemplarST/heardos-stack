#!/bin/sh
# Lives only in xyOps (moved out of the CronMaster script library 2026-11-27). Runs on the CT 109 host (server group "hearth").
# Checks the ZIM (field "zim") against Kiwix's sha256, then restarts kiwix. Run it after "Wikipedia - download" finished.
cd /root/apps/kiwix/data || exit 1
Z="${zim:-wikipedia_en_all_maxi_2026-08.zim}"
pgrep -x aria2c >/dev/null && { echo "a download is still running (Wikipedia - download); run this afterwards"; exit 1; }
[ -f "$Z.aria2" ] && { echo "download incomplete: run Wikipedia - download again (it resumes)"; exit 1; }
if [ "$(sha256sum "$Z" | cut -d' ' -f1)" = "$(cut -d' ' -f1 "$Z.sha256")" ]; then rm -f "$Z.part"; echo VERIFIED; docker restart kiwix
else echo "CHECKSUM MISMATCH"; exit 1; fi
