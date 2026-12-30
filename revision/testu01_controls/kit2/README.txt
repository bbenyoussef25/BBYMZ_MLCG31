Bioengineering revision: stream i = 1 for P = 4, 64, 256 (Crush and BigCrush, 6 runs, on the laptop under WSL)

TestU01 is already installed in ~/testu01 from the first revision kit.

1. In Ubuntu (WSL):
     cd ~ && rm -rf BYZ_rev2_testu01
     unzip /mnt/c/Users/<YourName>/Downloads/BYZ_rev2_testu01_kit.zip -d ~
     cd ~/BYZ_rev2_testu01 && chmod +x *.sh
2. Quick check (10 s):
     gcc -O2 smallcrush_mlcg.c -I$HOME/testu01/include -L$HOME/testu01/lib -ltestu01 -lprobdist -lmylib -lm -o smallcrush_mlcg
     LD_LIBRARY_PATH=$HOME/testu01/lib ./smallcrush_mlcg 123 4 1      -> fails exactly BirthdaySpacings and Collision
3. Start inside tmux:
     tmux new -s rev2
     ./run_revision2.sh           (6 runs in parallel, about 3.5-4 hours; the 3 Crush runs finish after about 35 min)
   Detach: Ctrl-b then d.  Progress: cat out/progress.log
4. Laptop plugged in, Sleep = Never, Windows Update paused, Ubuntu window left open.
5. When progress.log says "All done":
     cp BYZ_rev2_testu01_results_*.tar.gz BYZ_rev2_testu01_results_*_SHA256.txt /mnt/c/Users/<YourName>/Downloads/

The 6 runs: Crush and BigCrush for stream i = 1 (seed 123) of P = 4, 64, and 256. With the archived i = P runs and the
P = 16 stream i = 1 run of the first revision kit, every originally tested processor count is then covered at both
ends of the stream range (reviewer 1, comment 1).
