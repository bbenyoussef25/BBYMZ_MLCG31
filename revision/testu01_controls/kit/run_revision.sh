#!/bin/bash
# Bioengineering revision: additional TestU01 runs (reviewer 1, comment 1; reviewer 2, comment 2).
# Runs 6 BigCrush and 6 Crush configurations in parallel; finished runs are skipped on restart.
#   ./run_revision.sh [JOBS]      default: physical cores - 1
set -u
cd "$(dirname "$0")"
T=${TESTU01:-$HOME/testu01}; export LD_LIBRARY_PATH=$T/lib
[ -x bigcrush ] || gcc -O2 bigcrush.c -I$T/include -L$T/lib -ltestu01 -lprobdist -lmylib -lm -o bigcrush
[ -x crush ]    || gcc -O2 crush.c    -I$T/include -L$T/lib -ltestu01 -lprobdist -lmylib -lm -o crush
[ -x smallcrush_mlcg ] || gcc -O2 smallcrush_mlcg.c -I$T/include -L$T/lib -ltestu01 -lprobdist -lmylib -lm -o smallcrush_mlcg
PHYS=$(lscpu -p=Core,Socket | grep -v '^#' | sort -u | wc -l)
JOBS=${1:-$(( PHYS > 1 ? PHYS - 1 : 1 ))}
mkdir -p out
echo "start $(date)  jobs=$JOBS  host=$(hostname)  gcc=$(gcc -dumpfullversion)" >> out/progress.log
# battery seed P i multiplier   (P = 1: serial; else stream i of the leaped decomposition)
#  P=32 : same leaped-stream period as P=4,16,64,256 ((m-1)/2) but better lattice (min S = 0.64)
#  P=79 : full period (gcd(79, m-1) = 1) but poor lattice (min S = 0.39, as P = 4)
#  P=145: full period, poorest full-period lattice (min S = 0.13)
#  second seed 987654321 for the serial generator and for P=16; stream i=1 for P=16
cat > out/jobs.txt <<'J'
bigcrush 123 32 32 62089911
bigcrush 123 79 79 62089911
bigcrush 987654321 1 1 62089911
bigcrush 123 16 1 62089911
bigcrush 987654321 16 16 62089911
bigcrush 123 145 145 62089911
crush 123 32 32 62089911
crush 123 79 79 62089911
crush 987654321 1 1 62089911
crush 123 16 1 62089911
crush 987654321 16 16 62089911
crush 123 145 145 62089911
J
xargs -P "$JOBS" -L 1 sh -c '
  b=$0; f=out/${b}_$1_$2_$3_$4.txt
  if grep -q "Total CPU time" "$f" 2>/dev/null; then echo "skip $f" >> out/progress.log; exit 0; fi
  echo "started  $b $1 $2 $3 $4  $(date)" >> out/progress.log
  ./$b $1 $2 $3 $4 > "$f" 2>&1
  echo "finished $b $1 $2 $3 $4  $(date)" >> out/progress.log' < out/jobs.txt
echo "All done $(date)" >> out/progress.log
cd out && tar czf ../BYZ_rev_testu01_results_$(date +%Y%m%d_%H%M).tar.gz *.txt progress.log && cd ..
f=$(ls -t BYZ_rev_testu01_results_*.tar.gz | head -1); sha256sum "$f" > "${f%.tar.gz}_SHA256.txt"
echo "Results: $f (checksum in ${f%.tar.gz}_SHA256.txt)"
