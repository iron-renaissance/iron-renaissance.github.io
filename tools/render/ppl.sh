cd "$HOME/Desktop/Iron Renaissance/art/blender/scripts"; T=/private/tmp/claude-501/s/258409742597/scratchpad; B=/Applications/Blender.app/Contents/MacOS/Blender; rm -f $T/ppl.log
while pgrep -f "fire.py --" >/dev/null; do sleep 3; done
SPP=12 FACTION=azure nice -n 3 $B -b --factory-startup -P sprites.py -- broken torn >> $T/ppl.log 2>&1
for f in azure crimson; do SPP=14 FACTION=$f nice -n 3 $B -b --factory-startup -P sprites.py -- icons units >> $T/ppl.log 2>&1; done
grep -E "SPRITE|rror|JOBFAIL" $T/ppl.log | cut -c1-110; echo PPLEND
