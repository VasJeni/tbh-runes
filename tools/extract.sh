#!/bin/bash
# Usage: tools/extract.sh "<TaskbarHero install dir>"   -> fills tools/.data (not committed: game assets)
set -e
G=${1:?game dir}/TaskBarHero_Data; H=$(cd "$(dirname "$0")" && pwd); O=$H/.data; X=$H/extract
mkdir -p $O/page $O/work; cp $X/ser.py $O/work/
cp "$G/sharedassets0.assets" $O/sa0.bin
A="$G/StreamingAssets/aa/StandaloneWindows64"
python3 -I $X/bun.py "$A/localization-string-tables-ukrainian(ukraine)(uk-ua)_assets_all.bundle" $O/uk.bin
python3 -I $X/bun.py "$A/localization-assets-shared_assets_all.bundle" $O/shared.bin
python3 -I $X/tables.py $O
python3 -I $X/loc.py $O
python3 -I $X/pos.py "$G/level0" $O/page/pos.json >/dev/null
python3 -I $X/atlas.py $O "$G/sharedassets0.assets.resS" >/dev/null
python3 -I $X/hic.py $O "$G"
python3 -I $X/items.py $O "$G/sharedassets0.assets.resS"
python3 -I $X/pets.py $O "$G/sharedassets0.assets.resS"
echo done
