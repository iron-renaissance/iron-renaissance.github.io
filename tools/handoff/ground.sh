cd /private/tmp/claude-501/s/039755393271/scratchpad

B=/Applications/Blender.app/Contents/MacOS/Blender; S="$HOME/Desktop/Iron Renaissance/art/blender/scripts/sprites.py"
for m in arno coast lakes crown canyon pass; do RESUME=1 SPP=16 RAW=$PWD/rawm $B -b --factory-startup -P "$S" -- map:$m 2>&1 | grep --line-buffered -E "GROUND|Error|JOBFAIL|line "; bash pack.sh map:$m; done; echo ALL DONE
