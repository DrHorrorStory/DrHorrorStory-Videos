#!/usr/bin/env bash
# usage: bash host_upload.sh video.mp4 thumbnail.jpg
# Force-pushes the files to the `uploads` branch of DrHorrorStory/drhorrorstory-videos
# and prints commit-pinned raw URLs.
set -euo pipefail
VIDEO=$(realpath "$1"); THUMB=$(realpath "$2")
REPO_URL=${REPO_URL:-https://github.com/DrHorrorStory/drhorrorstory-videos}
SLUG=DrHorrorStory/drhorrorstory-videos
SRC=${SRC_REPO:-/home/claude/drhorrorstory-videos}
WORK=$(mktemp -d)
cd "$WORK"
git init -q
git config user.name "DrHorrorStory bot"; git config user.email "bot@users.noreply.github.com"
# reuse credentials/proxy config from the session checkout if present
if [ -d "$SRC/.git" ]; then git remote add origin "$(git -C "$SRC" remote get-url origin)"; else git remote add origin "$REPO_URL"; fi
git checkout -q --orphan uploads
echo "Temporary hand-off for the nightly YouTube upload. Overwritten every night." > README.md
cp "$VIDEO" video.mp4; cp "$THUMB" thumbnail.jpg
git add README.md video.mp4 thumbnail.jpg
git commit -q -m "nightly upload $(date +%F)"
SHA=$(git rev-parse HEAD)
git push -f origin uploads 2>&1 | grep -v -i "negotiation" || true
REMOTE=$(git ls-remote origin refs/heads/uploads | cut -f1)
[ "$REMOTE" = "$SHA" ] || { echo "push failed (remote=$REMOTE local=$SHA)"; exit 1; }
VURL="https://raw.githubusercontent.com/$SLUG/$SHA/video.mp4"
TURL="https://raw.githubusercontent.com/$SLUG/$SHA/thumbnail.jpg"
for pair in "$VURL:$VIDEO" "$TURL:$THUMB"; do
  url=${pair%:*}; f=${pair##*:}
  for try in 1 2 3 4 5 6; do
    got=$(curl -sL -o /dev/null -w '%{size_download}' "$url" || echo 0)
    [ "$got" = "$(stat -c%s "$f")" ] && break
    sleep 10
  done
  [ "$got" = "$(stat -c%s "$f")" ] || { echo "verify failed for $url ($got bytes)"; exit 1; }
done
echo "VIDEO_URL=$VURL"
echo "THUMB_URL=$TURL"
