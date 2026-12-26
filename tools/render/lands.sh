cd "$HOME/Desktop/Iron Renaissance/art/blender/scripts"; T=/private/tmp/claude-501/s/258409742597/scratchpad; B=/Applications/Blender.app/Contents/MacOS/Blender
for m in arno coast crown canyon lakes pass; do SPP=16 nice -n 5 $B -b --factory-startup -P sprites.py -- map:$m >> $T/lands.log 2>&1; done; grep -E "^MAP|rror" $T/lands.log | cut -c1-140; echo LANDEND
