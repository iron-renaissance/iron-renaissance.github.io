#!/bin/bash
# slot.sh <command...>  waits for one of 3 shared browser places, runs the command, frees the place
D=/private/tmp/claude-501/s/039755393271/scratchpad/slots; mkdir -p $D
while :; do for i in 1 2 3; do if mkdir $D/$i 2>/dev/null; then echo $$ > $D/$i/pid; trap "rm -rf $D/$i" EXIT; "$@"; exit $?; fi; p=$(cat $D/$i/pid 2>/dev/null); [ -n "$p" ] && ! kill -0 $p 2>/dev/null && rm -rf $D/$i; done; sleep 2; done
