c     Visualization hook (not part of the released code): write the
c     occupancy of the cellular array (1 = cell, 0 = empty) as raw bytes,
c     x fastest, to snap_<n>.raw, plus one line in snaps.txt.
      subroutine snapocc(x, nx, ny, nz, n, iter, d_ay, cover)
      integer*4 nx, ny, nz, n, iter, i, j, k
      integer*4 x(nx,ny,nz)
      integer*1 b(nx,ny,nz)
      real*4 d_ay
      real*8 cover
      character*16 fn
      do k=1,nz
         do j=1,ny
            do i=1,nx
               b(i,j,k)=0
               if (x(i,j,k).ne.0.and.x(i,j,k).ne.9999) b(i,j,k)=1
            end do
         end do
      end do
      write(fn,'(a,i1,a)') 'snap_', n, '.raw'
      open(unit=91,file=fn,access='stream',form='unformatted',
     >     status='replace')
      write(91) b
      close(91)
      open(unit=92,file='snaps.txt',position='append')
      write(92,'(i2,1x,i7,1x,f10.4,1x,f10.7)') n, iter, d_ay, cover
      close(92)
      end
