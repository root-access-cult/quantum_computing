OPENQASM 3.0;
include "stdgates.inc";
qubit[16] q;
bit[16] c;

for int i in [0:15] { h q[i]; }

cx q[0], q[1];  cx q[2], q[3];  cx q[4], q[5];  cx q[6], q[7];
cx q[8], q[9];  cx q[10], q[11]; cx q[12], q[13]; cx q[14], q[15];

for int i in [0:15] { rz(pi/8) q[i]; }
for int i in [0:15] { rx(pi/4) q[i]; }

cz q[1], q[2];  cz q[3], q[4];  cz q[5], q[6];  cz q[7], q[8];
cz q[9], q[10]; cz q[11], q[12]; cz q[13], q[14];

c = measure q;
