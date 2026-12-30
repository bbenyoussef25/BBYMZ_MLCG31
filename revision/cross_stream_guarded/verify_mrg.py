from pathlib import Path
import numpy as np, subprocess
D=Path(__file__).resolve().parent
m1=4294967087;m2=4294944443
J1=np.array([[2427906178,3580155704,949770784],[226153695,1230515664,3580155704],[1988835001,986791581,1230515664]],dtype=object)
J2=np.array([[1464411153,277697599,1610723613],[32183930,1464411153,1022607788],[2824425944,32183930,2093834863]],dtype=object)
A1=np.array([[0,1,0],[0,0,1],[-810728,1403580,0]],dtype=object)
A2=np.array([[0,1,0],[0,0,1],[-1370589,0,527612]],dtype=object)
def mpow(a,e,m):
 r=np.eye(3,dtype=object)
 while e:
  if e&1:r=r@a%m
  a=a@a%m;e>>=1
 return r
assert np.array_equal(mpow(A1,2**127,m1),J1)
assert np.array_equal(mpow(A2,2**127,m2),J2)
for k in [0,1,9,19]:
 z=np.frombuffer(subprocess.check_output([str(D/'mrg_streams'),str(k),'10']),dtype=np.uint32).reshape(16,10)
 for i in range(16):
  s1=mpow(J1,k*16+i,m1)@np.array([12345]*3,dtype=object)%m1
  s2=mpow(J2,k*16+i,m2)@np.array([12345]*3,dtype=object)%m2
  for j in range(10):
   s1=A1@s1%m1;s2=A2@s2%m2
   w=s1[-1]-s2[-1];u=w if w>0 else w+m1
   assert u==z[i,j]
print('Both 2^127 jump matrices independently rederived; all 640 output words for 64 streams verified.')
