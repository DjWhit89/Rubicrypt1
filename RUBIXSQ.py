##for install of module rubix.py require python3.2 or higher 
##when pip-install rubixsq install file is (path/lib/rubixsq/main.py)
#tip also run pydoc, bin2hex, binascii, pymath, b2dbm mods for system optimization 
##for older versions of python reject except IronPy2.7, but requires manual
##manual mod import by pyshell create mod import file rubixsq/main.py
##then layer init.py with main.py info followed by list of module files for tables
##rotations, newTablelayout, and binary print layout

module rubixsq.py:

__build_class__ rubixrota.flat

def rubixrota.flat():[class


def
    tbl_0 = center table (normal Hex table 0-255)
   var.name tbl_X1
    tbl_X1 = first table to right (New Hex Table 256-511)
   var.name tbl_X2
    tbl_X2 = second table to right (New Hex Table 512-767)
   var.name tbl_neg_X1
    tbl_neg_X1 = first table to left (New Hex table 768-1023)
   var.name tbl_Y1
    tbl_Y1 = first table above (New Hex Table 1024-1277)
   var.name tbl_neg_Y1
    tbl_neg_Y1 = first table below (New Hex Table 1278-1534)

list tbl_0
   def tbl_0()= {
      
      'row.1' : 'G0,H0,J0,K0,M0,N0,P0,R0,S0,T0,U0,V0,W0,X0,Y0,Z0',
      'row.2' : 'G1,H1,J1,K1,M1,N1,P1,R1,S1,T1,U1,V1,W1,X1,Y1,Z1',
      'row.3' : 'G2,H2,J2,K2,M2,N2,P2,R2,S2,T2,U2,V2,W2,X2,Y2,Z2',
      'row.4' : 'G3,H3,J3,K3,M3,N3,P3,R3,S3,T3,U3,V3,W3,X3,Y3,Z3',
      'row.5' : 'G4,H4,J4,K4,M4,N4,P4,R4,S4,T4,U4,V4,W4,X4,Y4,Z4',
      'row.6' : 'G5,H5,J5,K5,M5,N5,P5,R5,S5,T5,U5,V5,W5,X5,Y5,Z5',
      'row.7' : 'G6,H6,J6,K6,M6,N6,P6,R6,S6,T6,U6,V6,W6,X6,Y6,Z6',
      'row.8' : 'G7,H7,J7,K7,M7,N7,P7,R7,S7,T7,U7,V7,W7,X7,Y7,Z7',
      'row.9' : 'G8,H8,J8,K8,M8,N8,P8,R8,S8,T8,U8,V8,W8,X8,Y8,Z8',
      'row.10' : 'G9,H9,J9,K9,M9,N9,P9,R9,S9,T9,U9,V9,W9,X9,Y9,Z9',
      'row.11' : 'GA,HA,JA,KA,MA,NA,PA,RA,SA,TA,UA,VA,WA,XA,YA,ZA',
      'row.12' : 'GB,HB,JB,KB,MB,NB,PB,RB,SB,TB,UB,VB,WB,XB,YB,ZB',
      'row.13' : 'GC,HC,JC,KC,MC,NC,PC,RC,SC,TC,UC,VC,WC,XC,YC,ZC',
      'row.14' : 'GD,HD,JD,KD,MD,ND,PD,RD,SD,TD,UD,VD,WD,XD,YD,ZD',
      'row.15' : 'GE,HE,JE,KE,ME,NE,PE,RE,SE,TE,UE,VE,WE,XE,YE,ZE',
      'row.16' : 'GF,HF,JF,KF,MF,NF,PF,RF,SF,TF,UF,VF,WF,XF,YF,ZF'
}

def Flatrot1():{
 tbl_0[row.1(2,8,11)] = [global_var[func[dict(index)]]] #[global_var[func[dict(index)]]] is the next tables 1st row corresponding values
  clear(row.1)
  row.1[:] = row.x2[:]
return row.1
}

## this represents one turn of the cube portrayed on 2 sides the remaining would resemble 
## tbl_x2 replacing tbl_x1, tbl_neg1 replacing tbl_x2, and tbl_0 replacing tbl_neg1
## real life rubix cube would see tbl_y1 rotate the complete array however might be excessive in
## in the crypto, but will rotate with columns move similar to exhibit above. 


Flat rotation 2
Flat rotation 3 
Flat rotation 4

##Using the New hex tables that ive created as a side of the rubix cube we are  set with 6 different tables
##beginning with the original hex table as the starting table. it begins the shift, with each shift either
##a row or column will rotate out in the table. with 16 different rows and 16 different columns the encryption begins,
##the only way to keep track of it will be to label each table with a number such as: table 2, row 1 shifts to table 3 row one
##which creates a new table designated table (x). this new table will replace table 3 as the new table 3 and the other tables value
##will shift as well creating new tables that the row shifted over in the cube.  





Module Rot_Num.py
_init_ /rubex1/main.py

import random.py
import pyclbr.py
import math.py
import array.py
import atexit.py
import code.py
import codeops.py
import secrets.py
import fileinput.py

vars rot_num
vars rot_enc()
vars even_num[]
vars odd_numh[]
vars odd_numl[]
vars user.input()
vars rube.enc()
__import__ /rubix/rubixenc/rot_flat.py

Def rot_num [i] :
User.input.rot_enc[8,10,3,1,16,6,7,
4,2,9,14,1]
even_Num() = rot_enc.print(2)
even_num  list : [2, 4, 6,8, 10, 12, 14)
odd_numh : 3 Rotation [9,11,13,15]
odd_numl : 1 Rotation [1,3,5,7]

If user.rot_enc[:] = even_num
  return Rubix.enc(Row().ROT_num[2])
elif user.rot_enc[:] = Odd_NumL
  return Rubix.enc(Row().ROT_num[3])
elif user.rot_enc[:] = Odd_NumH
  return Rubix.enc(Row().ROT_num[1])










##this will eventually leave a brand new table 1(x), one that will be designated as the hex table for the ascii basis giving each
##system their very own hexidecimal table for encryption. with this new encryption we can still utilize public and private key 
##encryption sytems that would instead of giving a public key for the rsa encryption it can utilize a hidden file to enter in the specific 
##coordination of the hex table both row and column format. By having the public key unlock the tables format by both encryption
##and signature verifications to verify the tables complete format.
]
