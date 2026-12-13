#!/bin/zsh
# Takes one iPhone screenshot of every KeepSharp game, in English and Turkish, for the keepsharp.app
# game pages, and pushes them to the keepsharp-site branch "game-shots". Leaves the app repo as it was.
set -eo pipefail
RAW=https://raw.githubusercontent.com/thsngnr/keepsharp-site/game-shots-tool
OUT=$HOME/ai/keepsharp-game-shots
LANGS=(en tr)

echo "Looking for the KeepSharp app project…"
proj=$(mdfind "kMDItemFSName == 'project.yml'" 2>/dev/null | while read f; do grep -q "KeepSharpUITests" "$f" 2>/dev/null && dirname "$f" && break; done)
if [[ -z $proj ]]; then
  proj=$(find $HOME -maxdepth 5 -name KeepSharp.xcodeproj -not -path "*/DerivedData/*" 2>/dev/null | head -1 | xargs -I{} dirname {})
fi
[[ -n $proj && -d $proj/KeepSharpUITests ]] || { echo "!! Couldn't find the KeepSharp project folder."; exit 1; }
echo "   $proj"
command -v xcodegen >/dev/null || { echo "!! xcodegen is needed (brew install xcodegen)."; exit 1; }

sim=$(xcrun simctl list devices available -j | python3 -c '
import json,sys
devs=[d for rt,ds in json.load(sys.stdin)["devices"].items() if "iOS" in rt for d in ds]
for want in ("KS Store 17 Pro Max","iPhone 17 Pro Max","iPhone 16 Pro Max","iPhone 17 Pro","iPhone 16 Pro"):
    for d in devs:
        if d["name"]==want: print(d["udid"]); sys.exit()
ip=[d for d in devs if d["name"].startswith("iPhone")]
print(ip[-1]["udid"] if ip else "")')
[[ -n $sim ]] || { echo "!! No iPhone simulator found."; exit 1; }

test_file=$proj/KeepSharpUITests/GameShotsTests.swift
cleanup() { rm -f "$test_file"; (cd "$proj" && xcodegen generate -q) || true; xcrun simctl status_bar "$sim" clear 2>/dev/null || true; }
trap cleanup EXIT
curl -fsSL "$RAW/GameShotsTests.swift" -o "$test_file"
cd "$proj"
xcodegen generate -q
DERIVED=${TMPDIR:-/tmp}/keepsharp-game-shots-dd
echo "Building (a few minutes)…"
xcodebuild build-for-testing -project KeepSharp.xcodeproj -scheme KeepSharp -destination "id=$sim" -derivedDataPath "$DERIVED" -quiet

xcrun simctl boot "$sim" 2>/dev/null || true
xcrun simctl bootstatus "$sim" -b >/dev/null
xcrun simctl ui "$sim" appearance light
xcrun simctl status_bar "$sim" override --time 9:41 --batteryState charged --batteryLevel 100 --cellularMode active --cellularBars 4 --wifiBars 3 --operatorName ""
for lang in $LANGS; do
  rm -rf "$OUT/$lang"; mkdir -p "$OUT/$lang"
  echo "Taking $lang shots…"
  TEST_RUNNER_KS_GAME_SHOT_DIR="$OUT/$lang" TEST_RUNNER_KS_LANG=$lang \
    xcodebuild test-without-building -project KeepSharp.xcodeproj -scheme KeepSharp -destination "id=$sim" \
    -derivedDataPath "$DERIVED" -only-testing:KeepSharpUITests/GameShotsTests -quiet || echo "!! some $lang shots failed"
  echo "   $(ls "$OUT/$lang"/*.png 2>/dev/null | wc -l | tr -d ' ') shots in $OUT/$lang"
done

echo "Sending the shots to GitHub…"
tmp=$(mktemp -d)
git clone -q --depth 1 --branch game-shots-tool https://github.com/thsngnr/keepsharp-site.git "$tmp/site"
cd "$tmp/site"
git checkout -q -b game-shots
git rm -q -r --cached . >/dev/null; rm -f *.sh *.swift
mkdir -p shots && cp -R "$OUT"/* shots/
git add shots
git -c user.name="KeepSharp shots" -c user.email="shots@keepsharp.app" commit -qm "Game screenshots for the site"
if git push -q -f origin game-shots; then
  echo "Done. Tell Claude the shots are up."
else
  echo "!! Push failed. The shots are in $OUT; tell Claude."
fi
