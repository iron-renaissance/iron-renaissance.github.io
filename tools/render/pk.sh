cd "$HOME/Desktop/Iron Renaissance/art/blender/scripts"
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P pack.py > /private/tmp/claude-501/s/258409742597/scratchpad/pk.log 2>&1; grep -E "ATLAS|SAME|^MAP|rror|EMPTY" /private/tmp/claude-501/s/258409742597/scratchpad/pk.log | cut -c1-120; echo PACKEND
