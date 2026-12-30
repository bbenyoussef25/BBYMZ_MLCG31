#!/bin/bash
# Bioengineering revision: additional TestU01 runs (reviewer 1, comment 1; reviewer 2, comment 2).
# Runs 3 BigCrush and 3 Crush configurations in parallel; finished runs are skipped on restart.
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
#  stream i = 1 for the three remaining originally tested processor counts (P = 4, 64, 256), seed 123,
#  to complement the archived i = P runs (P = 16, i = 1 was run in the first revision kit)
cat > out/jobs.txt <<'J'
bigcrush 123 4 1 62089911
bigcrush 123 64 1 62089911
bigcrush 123 256 1 62089911
crush 123 4 1 62089911
crush 123 64 1 62089911
crush 123 256 1 62089911
J
xargs -P "$JOBS" -L 1 sh -c '
  b=$0; f=out/${b}_$1_$2_$3_$4.txt
  if grep -q "Total CPU time" "$f" 2>/dev/null; then echo "skip $f" >> out/progress.log; exit 0; fi
  echo "started  $b $1 $2 $3 $4  $(date)" >> out/progress.log
  ./$b $1 $2 $3 $4 > "$f" 2>&1
  echo "finished $b $1 $2 $3 $4  $(date)" >> out/progress.log' < out/jobs.txt
echo "All done $(date)" >> out/progress.log
cd out && tar czf ../BYZ_rev2_testu01_results_$(date +%Y%m%d_%H%M).tar.gz *.txt progress.log && cd ..
f=$(ls -t BYZ_rev2_testu01_results_*.tar.gz | head -1); sha256sum "$f" > "${f%.tar.gz}_SHA256.txt"
echo "Results: $f (checksum in ${f%.tar.gz}_SHA256.txt)"
