#!/bin/bash
# personal → memo 1~90 동기화 후 다시 잠가 푸시. 사용: memo_sync.sh 비밀번호
set -e;PW=$1;cd /home/claude
for r in youtube-personal youtube-memo; do (cd $r && git pull -q --ff-only origin main); done
python3 youtube-memo/tools/unlock.py youtube-memo/index.html "$PW" memo_plain.html >/dev/null
OUT=$(python3 youtube-memo/tools/sync.py youtube-personal/index.html memo_plain.html youtube-personal/tools/memo_excluded.txt)
echo "$OUT"
if [ "$OUT" != "차이 없음" ]; then
  python3 youtube-memo/tools/lock.py memo_plain.html "$PW" youtube-memo/index.html >/dev/null
  cd youtube-memo && git -c user.name="boraminfo" -c user.email="boraminfo@users.noreply.github.com" commit -qam "personal과 1~90 동기화" && git -c push.negotiate=true push origin HEAD:main 2>&1 | tail -1
fi
