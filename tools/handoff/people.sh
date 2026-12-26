cd /private/tmp/claude-501/s/039755393271/scratchpad
S="$HOME/Desktop/Iron Renaissance/art/blender/scripts/sprites.py"; B=/Applications/Blender.app/Contents/MacOS/Blender
F1="unit:villager unit:villagerf unit:king unit:farmer unit:woodcutter unit:miner unit:builder unit:c_wood unit:c_food unit:c_stone unit:c_gold unit:militia unit:spearman unit:swordsman unit:archer"
R() { RAW=$PWD/raws RESUME=1 SINCE=$PWD/since_u SPP=20 FACTION=$1 $B -b --factory-startup -P "$S" -- $2 2>&1 | tee -a raw.log | grep --line-buffered -E "SPRITE|Error|JOBFAIL|line "; }
R azure "$F1"; R crimson "$F1"; R azure units; R crimson units; echo PEOPLE DONE
