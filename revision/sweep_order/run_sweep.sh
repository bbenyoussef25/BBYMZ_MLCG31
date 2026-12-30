#!/bin/bash
# Sweep-order experiment: innermost loop index y or z instead of x (baseline archived).
H=${H:-$(pwd)}
one(){ v=$1; arm=$2; k=$3; d=$H/sweep/$v/$arm/rep$k; [ -s $d/run_summary.dat ] && return
  mkdir -p $d; cp $H/src/cell3d.data $d/; printf '%s\n16\n123\n%s\n6500000\n' $arm $k > $d/rng.data
  (cd $d && $H/src/product_$v > stdout.txt 2>&1); }
export -f one; export H
for v in y z; do for arm in serialb mrg; do for k in $(seq 0 9); do echo $v $arm $k; done; done; done | xargs -P 2 -n 3 bash -c 'one "$0" "$1" "$2"'
echo SWEEPDONE > $H/sweep/DONE
