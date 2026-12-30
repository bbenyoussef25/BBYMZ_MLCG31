Bioengineering revision: additional TestU01 runs (overnight, on the laptop under WSL)

If TestU01 is already installed in ~/testu01 (it is, if you ran the BigCrush kit before), skip step 2.

1. In Ubuntu (WSL):
     cd ~ && rm -rf BYZ_rev_testu01
     unzip /mnt/c/Users/<YourName>/Downloads/BYZ_rev_testu01_kit.zip -d ~
     cd ~/BYZ_rev_testu01
2. (only if ~/testu01 does not exist)   ./setup_testu01.sh
3. Quick check (10 s):  ./run_revision.sh  builds the programs first; to check them alone run
     gcc -O2 smallcrush_mlcg.c -I$HOME/testu01/include -L$HOME/testu01/lib -ltestu01 -lprobdist -lmylib -lm -o smallcrush_mlcg
     LD_LIBRARY_PATH=$HOME/testu01/lib ./smallcrush_mlcg 123 1 1      -> fails exactly BirthdaySpacings and Collision
4. Start (inside tmux, so closing the window does not stop it):
     tmux new -s rev
     ./run_revision.sh            (12 runs in parallel on 15 cores; about 4-7 hours)
   Detach: Ctrl-b then d.  Progress: cat out/progress.log
5. Before sleeping: laptop plugged in, Sleep = Never, Windows Update paused, Ubuntu window left open.
6. When progress.log says "All done", copy the results to Windows and upload them:
     cp BYZ_rev_testu01_results_*.tar.gz BYZ_rev_testu01_results_*_SHA256.txt /mnt/c/Users/<YourName>/Downloads/

The 12 runs (BigCrush and Crush each):
  P = 32 (stream 32)  : leaped stream with the same period as P = 4, 16, 64, 256, i.e. (m-1)/2, but a better lattice
  P = 79 (stream 79)  : leaped stream with the full period m-1 but a poor lattice (like P = 4)
  P = 145 (stream 145): full period, the poorest full-period lattice
  serial generator and leaped P = 16 (stream 16) with a second seed 987654321
  leaped P = 16, stream 1 (seed 123)
They separate the effect of the shorter period of the leaped streams from that of their lattice (reviewer 1,
comment 1; reviewer 2, comment 2), and check the seed and stream dependence asked for by reviewer 1.
