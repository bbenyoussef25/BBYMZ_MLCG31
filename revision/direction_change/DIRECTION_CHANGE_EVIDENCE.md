# Direction-change branch: division (phase) counter

Frozen source: github.com/bbenyoussef25/BBYMZ_MLCG31, commit 5a8c32d7189ce5473216873cb7634625d299726e (16 Dec 2026).
Cell state (7 digits): direction index (1 digit) | persistence counter (2 digits) | phase counter (4 digits).
In the turn branch the new state is written as  dir*1000000 + nwait*10000 + mod(stat,10000) - 1 :
the persistence counter is reset and the phase counter (mod(stat,10000)) is decremented by one.
The stationary outcome of a turn (no free site) writes nwait0*10000 + mod(stat,10000) - 1 (also decremented).
The collision branch subtracts 10001 (persistence and phase counters both decremented).

## Serial/emulated code, ca/serial/moveft3d.f, lines 110-215
```fortran
c     Call the direction change routine if turn is true. Else, the cell 
c     either enters the stationary state, continue to move in the same 
c     direction (if that is allowed), or remains where it is (completely 
c     surrounded by other cells) while decrementing the persistence and 
c     cell phase counters.
c
                     if (turn) then
                        call movdir3d(predir,v,nexdir)
                        if (nexdir.gt.0) nmig(nexdir)=nmig(nexdir)+1
                     else
                        if (predir.eq.0) then
                           nexdir=predir
                        else
                           if (v(predir).eq.0) then
                              nexdir=predir
                           else
                              x(ncol,nrow,nxy)=x(ncol,nrow,nxy)-10001
                              nexdir=0
                              num_coll = num_coll + 1
                              goto 200
                           end if
                        end if
                     end if
c     
c     Make the cell wait 1 hour (2 time steps) if it enters the stationary 
c     state. Else decrement the persistence and cell phase counters by 1.
c
                     if (nexdir.eq.0) then
                        if (turn) then
                           x(ncol,nrow,nxy)=nwait0*10000 + 
     >                          mod(stat,10000)-1         
                        else
                           x(ncol,nrow,nxy)=mod(stat,1000000)-10001
                        end if
c
c     Depending on the next direction of cell motion, we change the 
c     state of the cell accordingly. The directions are: East, North, 
c     West, South, Up, and down respectively.
c
                     else if(nexdir.eq.1.and.ncol.lt.npx) then
                        if (turn) then
                           x(ncol+1,nrow,nxy)=1000000+nwait*10000+
     1                          mod(stat,10000)-1
                           x(ncol,nrow,nxy)=0
                        else
                           x(ncol+1,nrow,nxy) = 1000000 + 
     1                          mod(stat,1000000)-10001          
                           x(ncol,nrow,nxy)=0
                        end if
c
                     else if(nexdir.eq.2.and.nrow.lt.npy) then
                        if (turn) then
                           x(ncol,nrow+1,nxy)=2000000+nwait*10000+
     1                          mod(stat,10000)-1
                           x(ncol,nrow,nxy)=0
                        else
                           x(ncol,nrow+1,nxy) = 2000000 + 
     1                          mod(stat,1000000)-10001
                           x(ncol,nrow,nxy)=0
                        end if
c     
                     else if(nexdir.eq.3.and.ncol.gt.1) then
                        if (turn) then
                           x(ncol-1,nrow,nxy)=3000000+nwait*10000+
     1                          mod(stat,10000)-1
                           x(ncol,nrow,nxy)=0
                        else
                           x(ncol-1,nrow,nxy)=3000000 + 
     1                          mod(stat,1000000)-10001
                           x(ncol,nrow,nxy)=0
                        end if 
c
                     else if(nexdir.eq.4.and.nrow.gt.1) then
                        if (turn) then
                           x(ncol,nrow-1,nxy)=4000000+nwait*10000+
     1                          mod(stat,10000)-1
                           x(ncol,nrow,nxy)=0
                        else
                           x(ncol,nrow-1,nxy)=4000000 + 
     1                          mod(stat,1000000)-10001
                           x(ncol,nrow,nxy)=0
                        end if
c
                     else if(nexdir.eq.5.and.nxy.lt.npz) then
                        if (turn) then
                           x(ncol,nrow,nxy+1)=5000000+nwait*10000+
     1                          mod(stat,10000)-1
                           x(ncol,nrow,nxy)=0
                        else
                           x(ncol,nrow,nxy+1)=5000000 + 
     1                          mod(stat,1000000)-10001
                           x(ncol,nrow,nxy)=0
                        end if
c
                     else if(nexdir.eq.6.and.nxy.gt.1) then
                        if (turn) then
                           x(ncol,nrow,nxy-1)=6000000+nwait*10000+
     1                          mod(stat,10000)-1
                           x(ncol,nrow,nxy)=0
                        else
                           x(ncol,nrow,nxy-1)=6000000 + 
     1                          mod(stat,1000000)-10001
                           x(ncol,nrow,nxy)=0
                        end if
                     end if
c
```

## MPI code, ca/mpi/moveft3d.f, lines 140-250 (first of two identical blocks; second block lines 280-385)
```fortran
c     Call the direction change routine if turn is true. Else, the cell 
c     either enters the stationary state, continue to move in the same 
c     direction (if that is allowed), or remains where it is (completely 
c     surrounded by other cells) while decrementing the persistence and 
c     cell phase counters.
c
                        if (turn) then
                           call movdir3d(predir,v,nexdir)
                           if (nexdir.gt.0) nmig(nexdir)=nmig(nexdir)+1
                        else
                           if (predir.eq.0) then
                              nexdir=predir
                           else
                              if (v(predir).eq.0) then
                                 nexdir=predir
                              else
                                 x(ncol,nrow,nxy)=x(ncol,nrow,nxy)-10001
                                 nexdir=0
                                 goto 200
                              end if
                           end if
                        end if
c     
c     Make the cell wait 1 hour (2 time steps) if it enters the stationary 
c     state. Else decrement the persistence and cell phase counters by 1.
c
                        if (nexdir.eq.0) then
                           if (turn) then
                              x(ncol,nrow,nxy) = nwait0 * 10000 + 
     1                             mod(c_stat,10000) - 1         
                           else
                              x(ncol,nrow,nxy)=mod(c_stat,1000000)-10001
                           end if
c
c     Depending on the next direction of cell motion, we change the 
c     state of the cell accordingly. The directions are: East, North, 
c     West, South, Up, and down respectively.
c
                        else if(nexdir.eq.1.and.ncol.lt.npx) then
                           gmdir(ncol+1,nrow,nxy) = 1
                           if (turn) then
                              x(ncol+1,nrow,nxy)=1000000+nwait*10000+
     1                             mod(c_stat,10000)-1
                              x(ncol,nrow,nxy)=0
                           else
                              x(ncol+1,nrow,nxy) = 1000000 + 
     1                             mod(c_stat,1000000) - 10001          
                              x(ncol,nrow,nxy)=0
                           end if
c
                        else if(nexdir.eq.2.and.nrow.lt.npy) then
                           gmdir(ncol,nrow+1,nxy) = 2
                           if (turn) then
                              x(ncol,nrow+1,nxy)=2000000+nwait*10000+
     1                             mod(c_stat,10000)-1
                              x(ncol,nrow,nxy)=0
                           else
                              x(ncol,nrow+1,nxy) = 2000000 + 
     1                             mod(c_stat,1000000) - 10001
                              x(ncol,nrow,nxy)=0
                           end if
c     
                        else if(nexdir.eq.3.and.ncol.gt.1) then
                           gmdir(ncol-1,nrow,nxy) = 3
                           if (turn) then
                              x(ncol-1,nrow,nxy)=3000000+nwait*10000+
     1                             mod(c_stat,10000)-1
                              x(ncol,nrow,nxy)=0
                           else
                              x(ncol-1,nrow,nxy) = 3000000 + 
     1                             mod(c_stat,1000000) - 10001
                              x(ncol,nrow,nxy)=0
                           end if 
c
                        else if(nexdir.eq.4.and.nrow.gt.1) then
                           gmdir(ncol,nrow-1,nxy) = 4 
                           if (turn) then
                              x(ncol,nrow-1,nxy)=4000000+nwait*10000+
     1                             mod(c_stat,10000)-1
                              x(ncol,nrow,nxy)=0
                           else
                              x(ncol,nrow-1,nxy) = 4000000 + 
     1                             mod(c_stat,1000000) - 10001
                              x(ncol,nrow,nxy)=0
                           end if
c     
                        else if(nexdir.eq.5.and.nxy.lt.npz) then
                           gmdir(ncol,nrow,nxy+1) = 5
c
                           if (turn) then
                              x(ncol,nrow,nxy+1)=5000000+nwait*10000+
     1                             mod(c_stat,10000)-1
                              x(ncol,nrow,nxy)=0
                           else
                              x(ncol,nrow,nxy+1) = 5000000 + 
     1                             mod(c_stat,1000000) - 10001
                              x(ncol,nrow,nxy)=0
                           end if
c     
                        else if(nexdir.eq.6.and.nxy.gt.1) then
                           gmdir(ncol,nrow,nxy-1) = 6
                           if (turn) then
                              x(ncol,nrow,nxy-1)=6000000+nwait*10000+
     1                             mod(c_stat,10000)-1
                              x(ncol,nrow,nxy)=0
                           else
                              x(ncol,nrow,nxy-1) = 6000000 + 
     1                             mod(c_stat,1000000) - 10001
                              x(ncol,nrow,nxy)=0
                           end if
                        end if
```

## Direction-change routine called in the branch: ca/serial/movdir3d.f (selects nexdir only; no counter update)
```fortran
c
c     The purpose of this procedure is to describe the direction change 
c     routine of a cell in 3 dimensions. The routine is invoked when the
c     persistence counter of a cell is equal to zero (checked in the
c     motion routine) (it accommodates a 7-digit state):
c
      subroutine movdir3d(predir,v,nexdir)
c
      implicit  none
c
      integer*4 i,predir,counter
      integer*4 v(6),indbin(6),nexdir
      integer*8 iseed
      real*8    aw(6),weight(6),cutoff(7),aw7,dice1
      real*8    dice2,sumwei,sumwn,randmlc
c
      common /list10/ aw7
      common /list13/ iseed
c
c     Set aw(i) = 1. Then, set aw(i) equal to zero for all i=predir.
c
c     The following allows for the transition probability of a cell out
c     of the stationary state to all 6 directional states,i.e. p(i|0),
c     to be uniform (=1/6).
c
      if (predir.eq.0) then
         do 10 i=1,6
            aw(i)=1.0
 10      continue
         goto 30
      end if 
c
      do 20 i=1,6
         if (i.eq.predir) then
            aw(i)=0.0
         else
            aw(i)=1.0
         end if
 20   continue
c
 30   continue
c	
c     Randomly, determine the next direction: Start by counting the number
c     of free sites and computing the sum of their weights
c
      counter=0
      sumwei=0.0
      do 70 i=1,6
         if (v(i).eq.0) then
            counter=counter+1
            indbin(counter)=i
            weight(counter)=aw(i)
            sumwei=sumwei+weight(counter)
         end if
 70   continue
      sumwn=1.0-aw7
c
c     Then, use the random number generator function to determine the
c     next direction.
c
      if (counter.eq.0) then
         nexdir=0
      else
         dice1 = randmlc(iseed)
         if (dice1.le.sumwn) then
            if(counter.eq.1.and.indbin(counter).eq.predir)then
               nexdir=0
            else
               dice2 = randmlc(iseed)
               cutoff(1)=0.0
               do 80 i=2,counter
                  cutoff(i)=cutoff(i-1)+weight(i-1)/sumwei
 80            continue
               cutoff(counter+1)=1.0
               do 90 i=1,counter
                  if(dice2.ge.cutoff(i).and.dice2.lt.cutoff(i+1))then
                     nexdir=indbin(i)
                     return
                  end if
 90            continue
            end if
         else
            nexdir=0
         end if
      end if  
c
      return
      end




```

## Reproduction check (27 Dec 2026, sandbox: gfortran 13.3, -O2 -std=legacy)
Rebuilt ca/serial at 128^3 and reran arm serialb, replicate 0: run_summary.dat identical to data/emul210/runs/serialb/rep0 in every field except wall-clock time, and growth.dat byte-identical.
