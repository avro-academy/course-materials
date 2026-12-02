#!/bin/bash
# Usage (from starter/): bash ../src/run.sh <name> <command...>  -> saves "$ command" + output to ../build/run/<name>.txt
name=$1; shift
{ echo "\$ $*"; eval "$@" 2>&1; } | tee ../build/run/$name.txt
