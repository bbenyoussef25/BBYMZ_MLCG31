#!/bin/bash
# P = 54 study (poorest leap lattice in 2..256: min S_k = 0.034): 128x128x108, 177 seed cells, L = 1.95e6
H=${H:-$(pwd)}
one(){ arm=$1; k=$2; d=$H/p54/$arm/rep$k; [ -s $d/run_summary.dat ] && return
  mkdir -p $d; cp $H/src54/cell3d.data $d/; printf '%s\n54\n123\n%s\n1950000\n' $arm $k > $d/rng.data
  (cd $d && $H/src54/product > stdout.txt 2>&1); }
export -f one; export H
for arm in leap block serialb mrg; do for k in $(seq 0 19); do echo $arm $k; done; done | xargs -P 2 -n 2 bash -c 'one "$0" "$1"'
cat $H/p54/*/rep*/run_summary.dat > $H/p54/summary_all.dat; echo P54DONE > $H/p54/DONE
