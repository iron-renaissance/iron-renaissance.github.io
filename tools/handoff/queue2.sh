cd /private/tmp/claude-501/s/039755393271/scratchpad
while kill -0 43098 2>/dev/null; do sleep 5; done
go() { env RAW=$PWD/raws RESUME=1 SINCE=$PWD/since "$@" /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P "$HOME/Desktop/Iron Renaissance/art/blender/scripts/sprites.py" -- $JOB 2>&1 | grep --line-buffered -E "SPRITE|Error|JOBFAIL|line "; }
JOB="wall:gate" go SPP=28
JOB="builds extra" go ONLYB=1 SPP=28
JOB="builds extra" go ONLYB=1 SPP=28 FACTION=crimson
JOB="broken" go SPP=20
JOB="phases" go SPP=20
bash pack2.sh people town land works broken ui azure crimson
echo ALL2 DONE
