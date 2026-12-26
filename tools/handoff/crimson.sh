cd /private/tmp/claude-501/s/039755393271/scratchpad
RAW=$PWD/raws RESUME=1 SINCE=$PWD/since_u SPP=20 FACTION=crimson caffeinate -i nice -n 3 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P "$HOME/Desktop/Iron Renaissance/art/blender/scripts/sprites.py" -- units 2>&1 | grep --line-buffered -E "SPRITE|Error|JOBFAIL|line " | tee crimson.log
find raws -name "u_crimson_*.json" ! -newer since_u | wc -l; echo CRIMSON DONE
