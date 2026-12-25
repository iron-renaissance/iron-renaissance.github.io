#!/bin/zsh
# Fire, smoke and explosion sprites -> game/public/art/fx.webp + fx.json
# zsh fx.sh        relight and pack      SIM=1 zsh fx.sh   also redo the fire simulation (about 5 minutes)
cd "${0:A:h}"; RAW=../sprites_raw/fire; OUT=../../../game/public/art; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p $RAW
[[ -n $SIM ]] && RES=.66 $B -b --factory-startup -P fire.py -- $PWD/$RAW blaze0 blaze1 inferno 2>&1 | grep -E "^FIRE|rror"
$B -b --factory-startup -P fx.py -- $PWD/$RAW 2>&1 | grep -E "^FX|rror|line "
H=$(python3 -c "import json;print(json.load(open('$RAW/fx.json'))['h'])"); ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s 2048x$H -i $RAW/fx.rgba -frames:v 1 $RAW/fx.png && cwebp -quiet -q 84 -alpha_q 85 $RAW/fx.png -o $OUT/fx.webp && cp $RAW/fx.json $OUT/fx.json && ls -la $OUT/fx.webp; rm -f $RAW/fx.rgba
