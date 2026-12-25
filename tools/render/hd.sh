# usage: hd.sh name=keys
T=/private/tmp/claude-501/s/258409742597/scratchpad; N=${1%%=*}
RAW=$T/heads FACTION=${2:-azure} ROWS="$1" /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $T/heads.py 2>&1 | grep -E "SPRITE|rror|line" | tail -8; ffmpeg -v error -y -i $T/heads/$N.png -filter_complex "color=0x4a3826:s=1648x236[b];[b][0]overlay=shortest=1,crop=min(iw\,1648):236" -frames:v 1 $T/heads/v_$N.png
