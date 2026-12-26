#include "pose.h"

namespace {
#define DIM 18
#define EDIM 18
#define MEDIM 18
typedef void (*Hfun)(double *, double *, double *);
const static double MAHA_THRESH_4 = 7.814727903251177;
const static double MAHA_THRESH_10 = 7.814727903251177;
const static double MAHA_THRESH_13 = 7.814727903251177;
const static double MAHA_THRESH_14 = 7.814727903251177;

/******************************************************************************
 *                      Code generated with SymPy 1.14.0                      *
 *                                                                            *
 *              See http://www.sympy.org/ for more information.               *
 *                                                                            *
 *                         This file is part of 'ekf'                         *
 ******************************************************************************/
void err_fun(double *nom_x, double *delta_x, double *out_7235330630460838500) {
   out_7235330630460838500[0] = delta_x[0] + nom_x[0];
   out_7235330630460838500[1] = delta_x[1] + nom_x[1];
   out_7235330630460838500[2] = delta_x[2] + nom_x[2];
   out_7235330630460838500[3] = delta_x[3] + nom_x[3];
   out_7235330630460838500[4] = delta_x[4] + nom_x[4];
   out_7235330630460838500[5] = delta_x[5] + nom_x[5];
   out_7235330630460838500[6] = delta_x[6] + nom_x[6];
   out_7235330630460838500[7] = delta_x[7] + nom_x[7];
   out_7235330630460838500[8] = delta_x[8] + nom_x[8];
   out_7235330630460838500[9] = delta_x[9] + nom_x[9];
   out_7235330630460838500[10] = delta_x[10] + nom_x[10];
   out_7235330630460838500[11] = delta_x[11] + nom_x[11];
   out_7235330630460838500[12] = delta_x[12] + nom_x[12];
   out_7235330630460838500[13] = delta_x[13] + nom_x[13];
   out_7235330630460838500[14] = delta_x[14] + nom_x[14];
   out_7235330630460838500[15] = delta_x[15] + nom_x[15];
   out_7235330630460838500[16] = delta_x[16] + nom_x[16];
   out_7235330630460838500[17] = delta_x[17] + nom_x[17];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_1117441300184766301) {
   out_1117441300184766301[0] = -nom_x[0] + true_x[0];
   out_1117441300184766301[1] = -nom_x[1] + true_x[1];
   out_1117441300184766301[2] = -nom_x[2] + true_x[2];
   out_1117441300184766301[3] = -nom_x[3] + true_x[3];
   out_1117441300184766301[4] = -nom_x[4] + true_x[4];
   out_1117441300184766301[5] = -nom_x[5] + true_x[5];
   out_1117441300184766301[6] = -nom_x[6] + true_x[6];
   out_1117441300184766301[7] = -nom_x[7] + true_x[7];
   out_1117441300184766301[8] = -nom_x[8] + true_x[8];
   out_1117441300184766301[9] = -nom_x[9] + true_x[9];
   out_1117441300184766301[10] = -nom_x[10] + true_x[10];
   out_1117441300184766301[11] = -nom_x[11] + true_x[11];
   out_1117441300184766301[12] = -nom_x[12] + true_x[12];
   out_1117441300184766301[13] = -nom_x[13] + true_x[13];
   out_1117441300184766301[14] = -nom_x[14] + true_x[14];
   out_1117441300184766301[15] = -nom_x[15] + true_x[15];
   out_1117441300184766301[16] = -nom_x[16] + true_x[16];
   out_1117441300184766301[17] = -nom_x[17] + true_x[17];
}
void H_mod_fun(double *state, double *out_2433170971593733692) {
   out_2433170971593733692[0] = 1.0;
   out_2433170971593733692[1] = 0.0;
   out_2433170971593733692[2] = 0.0;
   out_2433170971593733692[3] = 0.0;
   out_2433170971593733692[4] = 0.0;
   out_2433170971593733692[5] = 0.0;
   out_2433170971593733692[6] = 0.0;
   out_2433170971593733692[7] = 0.0;
   out_2433170971593733692[8] = 0.0;
   out_2433170971593733692[9] = 0.0;
   out_2433170971593733692[10] = 0.0;
   out_2433170971593733692[11] = 0.0;
   out_2433170971593733692[12] = 0.0;
   out_2433170971593733692[13] = 0.0;
   out_2433170971593733692[14] = 0.0;
   out_2433170971593733692[15] = 0.0;
   out_2433170971593733692[16] = 0.0;
   out_2433170971593733692[17] = 0.0;
   out_2433170971593733692[18] = 0.0;
   out_2433170971593733692[19] = 1.0;
   out_2433170971593733692[20] = 0.0;
   out_2433170971593733692[21] = 0.0;
   out_2433170971593733692[22] = 0.0;
   out_2433170971593733692[23] = 0.0;
   out_2433170971593733692[24] = 0.0;
   out_2433170971593733692[25] = 0.0;
   out_2433170971593733692[26] = 0.0;
   out_2433170971593733692[27] = 0.0;
   out_2433170971593733692[28] = 0.0;
   out_2433170971593733692[29] = 0.0;
   out_2433170971593733692[30] = 0.0;
   out_2433170971593733692[31] = 0.0;
   out_2433170971593733692[32] = 0.0;
   out_2433170971593733692[33] = 0.0;
   out_2433170971593733692[34] = 0.0;
   out_2433170971593733692[35] = 0.0;
   out_2433170971593733692[36] = 0.0;
   out_2433170971593733692[37] = 0.0;
   out_2433170971593733692[38] = 1.0;
   out_2433170971593733692[39] = 0.0;
   out_2433170971593733692[40] = 0.0;
   out_2433170971593733692[41] = 0.0;
   out_2433170971593733692[42] = 0.0;
   out_2433170971593733692[43] = 0.0;
   out_2433170971593733692[44] = 0.0;
   out_2433170971593733692[45] = 0.0;
   out_2433170971593733692[46] = 0.0;
   out_2433170971593733692[47] = 0.0;
   out_2433170971593733692[48] = 0.0;
   out_2433170971593733692[49] = 0.0;
   out_2433170971593733692[50] = 0.0;
   out_2433170971593733692[51] = 0.0;
   out_2433170971593733692[52] = 0.0;
   out_2433170971593733692[53] = 0.0;
   out_2433170971593733692[54] = 0.0;
   out_2433170971593733692[55] = 0.0;
   out_2433170971593733692[56] = 0.0;
   out_2433170971593733692[57] = 1.0;
   out_2433170971593733692[58] = 0.0;
   out_2433170971593733692[59] = 0.0;
   out_2433170971593733692[60] = 0.0;
   out_2433170971593733692[61] = 0.0;
   out_2433170971593733692[62] = 0.0;
   out_2433170971593733692[63] = 0.0;
   out_2433170971593733692[64] = 0.0;
   out_2433170971593733692[65] = 0.0;
   out_2433170971593733692[66] = 0.0;
   out_2433170971593733692[67] = 0.0;
   out_2433170971593733692[68] = 0.0;
   out_2433170971593733692[69] = 0.0;
   out_2433170971593733692[70] = 0.0;
   out_2433170971593733692[71] = 0.0;
   out_2433170971593733692[72] = 0.0;
   out_2433170971593733692[73] = 0.0;
   out_2433170971593733692[74] = 0.0;
   out_2433170971593733692[75] = 0.0;
   out_2433170971593733692[76] = 1.0;
   out_2433170971593733692[77] = 0.0;
   out_2433170971593733692[78] = 0.0;
   out_2433170971593733692[79] = 0.0;
   out_2433170971593733692[80] = 0.0;
   out_2433170971593733692[81] = 0.0;
   out_2433170971593733692[82] = 0.0;
   out_2433170971593733692[83] = 0.0;
   out_2433170971593733692[84] = 0.0;
   out_2433170971593733692[85] = 0.0;
   out_2433170971593733692[86] = 0.0;
   out_2433170971593733692[87] = 0.0;
   out_2433170971593733692[88] = 0.0;
   out_2433170971593733692[89] = 0.0;
   out_2433170971593733692[90] = 0.0;
   out_2433170971593733692[91] = 0.0;
   out_2433170971593733692[92] = 0.0;
   out_2433170971593733692[93] = 0.0;
   out_2433170971593733692[94] = 0.0;
   out_2433170971593733692[95] = 1.0;
   out_2433170971593733692[96] = 0.0;
   out_2433170971593733692[97] = 0.0;
   out_2433170971593733692[98] = 0.0;
   out_2433170971593733692[99] = 0.0;
   out_2433170971593733692[100] = 0.0;
   out_2433170971593733692[101] = 0.0;
   out_2433170971593733692[102] = 0.0;
   out_2433170971593733692[103] = 0.0;
   out_2433170971593733692[104] = 0.0;
   out_2433170971593733692[105] = 0.0;
   out_2433170971593733692[106] = 0.0;
   out_2433170971593733692[107] = 0.0;
   out_2433170971593733692[108] = 0.0;
   out_2433170971593733692[109] = 0.0;
   out_2433170971593733692[110] = 0.0;
   out_2433170971593733692[111] = 0.0;
   out_2433170971593733692[112] = 0.0;
   out_2433170971593733692[113] = 0.0;
   out_2433170971593733692[114] = 1.0;
   out_2433170971593733692[115] = 0.0;
   out_2433170971593733692[116] = 0.0;
   out_2433170971593733692[117] = 0.0;
   out_2433170971593733692[118] = 0.0;
   out_2433170971593733692[119] = 0.0;
   out_2433170971593733692[120] = 0.0;
   out_2433170971593733692[121] = 0.0;
   out_2433170971593733692[122] = 0.0;
   out_2433170971593733692[123] = 0.0;
   out_2433170971593733692[124] = 0.0;
   out_2433170971593733692[125] = 0.0;
   out_2433170971593733692[126] = 0.0;
   out_2433170971593733692[127] = 0.0;
   out_2433170971593733692[128] = 0.0;
   out_2433170971593733692[129] = 0.0;
   out_2433170971593733692[130] = 0.0;
   out_2433170971593733692[131] = 0.0;
   out_2433170971593733692[132] = 0.0;
   out_2433170971593733692[133] = 1.0;
   out_2433170971593733692[134] = 0.0;
   out_2433170971593733692[135] = 0.0;
   out_2433170971593733692[136] = 0.0;
   out_2433170971593733692[137] = 0.0;
   out_2433170971593733692[138] = 0.0;
   out_2433170971593733692[139] = 0.0;
   out_2433170971593733692[140] = 0.0;
   out_2433170971593733692[141] = 0.0;
   out_2433170971593733692[142] = 0.0;
   out_2433170971593733692[143] = 0.0;
   out_2433170971593733692[144] = 0.0;
   out_2433170971593733692[145] = 0.0;
   out_2433170971593733692[146] = 0.0;
   out_2433170971593733692[147] = 0.0;
   out_2433170971593733692[148] = 0.0;
   out_2433170971593733692[149] = 0.0;
   out_2433170971593733692[150] = 0.0;
   out_2433170971593733692[151] = 0.0;
   out_2433170971593733692[152] = 1.0;
   out_2433170971593733692[153] = 0.0;
   out_2433170971593733692[154] = 0.0;
   out_2433170971593733692[155] = 0.0;
   out_2433170971593733692[156] = 0.0;
   out_2433170971593733692[157] = 0.0;
   out_2433170971593733692[158] = 0.0;
   out_2433170971593733692[159] = 0.0;
   out_2433170971593733692[160] = 0.0;
   out_2433170971593733692[161] = 0.0;
   out_2433170971593733692[162] = 0.0;
   out_2433170971593733692[163] = 0.0;
   out_2433170971593733692[164] = 0.0;
   out_2433170971593733692[165] = 0.0;
   out_2433170971593733692[166] = 0.0;
   out_2433170971593733692[167] = 0.0;
   out_2433170971593733692[168] = 0.0;
   out_2433170971593733692[169] = 0.0;
   out_2433170971593733692[170] = 0.0;
   out_2433170971593733692[171] = 1.0;
   out_2433170971593733692[172] = 0.0;
   out_2433170971593733692[173] = 0.0;
   out_2433170971593733692[174] = 0.0;
   out_2433170971593733692[175] = 0.0;
   out_2433170971593733692[176] = 0.0;
   out_2433170971593733692[177] = 0.0;
   out_2433170971593733692[178] = 0.0;
   out_2433170971593733692[179] = 0.0;
   out_2433170971593733692[180] = 0.0;
   out_2433170971593733692[181] = 0.0;
   out_2433170971593733692[182] = 0.0;
   out_2433170971593733692[183] = 0.0;
   out_2433170971593733692[184] = 0.0;
   out_2433170971593733692[185] = 0.0;
   out_2433170971593733692[186] = 0.0;
   out_2433170971593733692[187] = 0.0;
   out_2433170971593733692[188] = 0.0;
   out_2433170971593733692[189] = 0.0;
   out_2433170971593733692[190] = 1.0;
   out_2433170971593733692[191] = 0.0;
   out_2433170971593733692[192] = 0.0;
   out_2433170971593733692[193] = 0.0;
   out_2433170971593733692[194] = 0.0;
   out_2433170971593733692[195] = 0.0;
   out_2433170971593733692[196] = 0.0;
   out_2433170971593733692[197] = 0.0;
   out_2433170971593733692[198] = 0.0;
   out_2433170971593733692[199] = 0.0;
   out_2433170971593733692[200] = 0.0;
   out_2433170971593733692[201] = 0.0;
   out_2433170971593733692[202] = 0.0;
   out_2433170971593733692[203] = 0.0;
   out_2433170971593733692[204] = 0.0;
   out_2433170971593733692[205] = 0.0;
   out_2433170971593733692[206] = 0.0;
   out_2433170971593733692[207] = 0.0;
   out_2433170971593733692[208] = 0.0;
   out_2433170971593733692[209] = 1.0;
   out_2433170971593733692[210] = 0.0;
   out_2433170971593733692[211] = 0.0;
   out_2433170971593733692[212] = 0.0;
   out_2433170971593733692[213] = 0.0;
   out_2433170971593733692[214] = 0.0;
   out_2433170971593733692[215] = 0.0;
   out_2433170971593733692[216] = 0.0;
   out_2433170971593733692[217] = 0.0;
   out_2433170971593733692[218] = 0.0;
   out_2433170971593733692[219] = 0.0;
   out_2433170971593733692[220] = 0.0;
   out_2433170971593733692[221] = 0.0;
   out_2433170971593733692[222] = 0.0;
   out_2433170971593733692[223] = 0.0;
   out_2433170971593733692[224] = 0.0;
   out_2433170971593733692[225] = 0.0;
   out_2433170971593733692[226] = 0.0;
   out_2433170971593733692[227] = 0.0;
   out_2433170971593733692[228] = 1.0;
   out_2433170971593733692[229] = 0.0;
   out_2433170971593733692[230] = 0.0;
   out_2433170971593733692[231] = 0.0;
   out_2433170971593733692[232] = 0.0;
   out_2433170971593733692[233] = 0.0;
   out_2433170971593733692[234] = 0.0;
   out_2433170971593733692[235] = 0.0;
   out_2433170971593733692[236] = 0.0;
   out_2433170971593733692[237] = 0.0;
   out_2433170971593733692[238] = 0.0;
   out_2433170971593733692[239] = 0.0;
   out_2433170971593733692[240] = 0.0;
   out_2433170971593733692[241] = 0.0;
   out_2433170971593733692[242] = 0.0;
   out_2433170971593733692[243] = 0.0;
   out_2433170971593733692[244] = 0.0;
   out_2433170971593733692[245] = 0.0;
   out_2433170971593733692[246] = 0.0;
   out_2433170971593733692[247] = 1.0;
   out_2433170971593733692[248] = 0.0;
   out_2433170971593733692[249] = 0.0;
   out_2433170971593733692[250] = 0.0;
   out_2433170971593733692[251] = 0.0;
   out_2433170971593733692[252] = 0.0;
   out_2433170971593733692[253] = 0.0;
   out_2433170971593733692[254] = 0.0;
   out_2433170971593733692[255] = 0.0;
   out_2433170971593733692[256] = 0.0;
   out_2433170971593733692[257] = 0.0;
   out_2433170971593733692[258] = 0.0;
   out_2433170971593733692[259] = 0.0;
   out_2433170971593733692[260] = 0.0;
   out_2433170971593733692[261] = 0.0;
   out_2433170971593733692[262] = 0.0;
   out_2433170971593733692[263] = 0.0;
   out_2433170971593733692[264] = 0.0;
   out_2433170971593733692[265] = 0.0;
   out_2433170971593733692[266] = 1.0;
   out_2433170971593733692[267] = 0.0;
   out_2433170971593733692[268] = 0.0;
   out_2433170971593733692[269] = 0.0;
   out_2433170971593733692[270] = 0.0;
   out_2433170971593733692[271] = 0.0;
   out_2433170971593733692[272] = 0.0;
   out_2433170971593733692[273] = 0.0;
   out_2433170971593733692[274] = 0.0;
   out_2433170971593733692[275] = 0.0;
   out_2433170971593733692[276] = 0.0;
   out_2433170971593733692[277] = 0.0;
   out_2433170971593733692[278] = 0.0;
   out_2433170971593733692[279] = 0.0;
   out_2433170971593733692[280] = 0.0;
   out_2433170971593733692[281] = 0.0;
   out_2433170971593733692[282] = 0.0;
   out_2433170971593733692[283] = 0.0;
   out_2433170971593733692[284] = 0.0;
   out_2433170971593733692[285] = 1.0;
   out_2433170971593733692[286] = 0.0;
   out_2433170971593733692[287] = 0.0;
   out_2433170971593733692[288] = 0.0;
   out_2433170971593733692[289] = 0.0;
   out_2433170971593733692[290] = 0.0;
   out_2433170971593733692[291] = 0.0;
   out_2433170971593733692[292] = 0.0;
   out_2433170971593733692[293] = 0.0;
   out_2433170971593733692[294] = 0.0;
   out_2433170971593733692[295] = 0.0;
   out_2433170971593733692[296] = 0.0;
   out_2433170971593733692[297] = 0.0;
   out_2433170971593733692[298] = 0.0;
   out_2433170971593733692[299] = 0.0;
   out_2433170971593733692[300] = 0.0;
   out_2433170971593733692[301] = 0.0;
   out_2433170971593733692[302] = 0.0;
   out_2433170971593733692[303] = 0.0;
   out_2433170971593733692[304] = 1.0;
   out_2433170971593733692[305] = 0.0;
   out_2433170971593733692[306] = 0.0;
   out_2433170971593733692[307] = 0.0;
   out_2433170971593733692[308] = 0.0;
   out_2433170971593733692[309] = 0.0;
   out_2433170971593733692[310] = 0.0;
   out_2433170971593733692[311] = 0.0;
   out_2433170971593733692[312] = 0.0;
   out_2433170971593733692[313] = 0.0;
   out_2433170971593733692[314] = 0.0;
   out_2433170971593733692[315] = 0.0;
   out_2433170971593733692[316] = 0.0;
   out_2433170971593733692[317] = 0.0;
   out_2433170971593733692[318] = 0.0;
   out_2433170971593733692[319] = 0.0;
   out_2433170971593733692[320] = 0.0;
   out_2433170971593733692[321] = 0.0;
   out_2433170971593733692[322] = 0.0;
   out_2433170971593733692[323] = 1.0;
}
void f_fun(double *state, double dt, double *out_3643169537466585517) {
   out_3643169537466585517[0] = atan2((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), -(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]));
   out_3643169537466585517[1] = asin(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]));
   out_3643169537466585517[2] = atan2(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), -(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]));
   out_3643169537466585517[3] = dt*state[12] + state[3];
   out_3643169537466585517[4] = dt*state[13] + state[4];
   out_3643169537466585517[5] = dt*state[14] + state[5];
   out_3643169537466585517[6] = state[6];
   out_3643169537466585517[7] = state[7];
   out_3643169537466585517[8] = state[8];
   out_3643169537466585517[9] = state[9];
   out_3643169537466585517[10] = state[10];
   out_3643169537466585517[11] = state[11];
   out_3643169537466585517[12] = state[12];
   out_3643169537466585517[13] = state[13];
   out_3643169537466585517[14] = state[14];
   out_3643169537466585517[15] = state[15];
   out_3643169537466585517[16] = state[16];
   out_3643169537466585517[17] = state[17];
}
void F_fun(double *state, double dt, double *out_8311163267308571660) {
   out_8311163267308571660[0] = ((-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*cos(state[0])*cos(state[1]) - sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*cos(state[0])*cos(state[1]) - sin(dt*state[6])*sin(state[0])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8311163267308571660[1] = ((-sin(dt*state[6])*sin(dt*state[8]) - sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*cos(state[1]) - (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*sin(state[1]) - sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(state[0]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*sin(state[1]) + (-sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) + sin(dt*state[8])*cos(dt*state[6]))*cos(state[1]) - sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(state[0]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8311163267308571660[2] = 0;
   out_8311163267308571660[3] = 0;
   out_8311163267308571660[4] = 0;
   out_8311163267308571660[5] = 0;
   out_8311163267308571660[6] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(dt*cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) - dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8311163267308571660[7] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*sin(dt*state[7])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[6])*sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) - dt*sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[7])*cos(dt*state[6])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[8])*sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]) - dt*sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8311163267308571660[8] = ((dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((dt*sin(dt*state[6])*sin(dt*state[8]) + dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_8311163267308571660[9] = 0;
   out_8311163267308571660[10] = 0;
   out_8311163267308571660[11] = 0;
   out_8311163267308571660[12] = 0;
   out_8311163267308571660[13] = 0;
   out_8311163267308571660[14] = 0;
   out_8311163267308571660[15] = 0;
   out_8311163267308571660[16] = 0;
   out_8311163267308571660[17] = 0;
   out_8311163267308571660[18] = (-sin(dt*state[7])*sin(state[0])*cos(state[1]) - sin(dt*state[8])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8311163267308571660[19] = (-sin(dt*state[7])*sin(state[1])*cos(state[0]) + sin(dt*state[8])*sin(state[0])*sin(state[1])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8311163267308571660[20] = 0;
   out_8311163267308571660[21] = 0;
   out_8311163267308571660[22] = 0;
   out_8311163267308571660[23] = 0;
   out_8311163267308571660[24] = 0;
   out_8311163267308571660[25] = (dt*sin(dt*state[7])*sin(dt*state[8])*sin(state[0])*cos(state[1]) - dt*sin(dt*state[7])*sin(state[1])*cos(dt*state[8]) + dt*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8311163267308571660[26] = (-dt*sin(dt*state[8])*sin(state[1])*cos(dt*state[7]) - dt*sin(state[0])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_8311163267308571660[27] = 0;
   out_8311163267308571660[28] = 0;
   out_8311163267308571660[29] = 0;
   out_8311163267308571660[30] = 0;
   out_8311163267308571660[31] = 0;
   out_8311163267308571660[32] = 0;
   out_8311163267308571660[33] = 0;
   out_8311163267308571660[34] = 0;
   out_8311163267308571660[35] = 0;
   out_8311163267308571660[36] = ((sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8311163267308571660[37] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-sin(dt*state[7])*sin(state[2])*cos(state[0])*cos(state[1]) + sin(dt*state[8])*sin(state[0])*sin(state[2])*cos(dt*state[7])*cos(state[1]) - sin(state[1])*sin(state[2])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(-sin(dt*state[7])*cos(state[0])*cos(state[1])*cos(state[2]) + sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1])*cos(state[2]) - sin(state[1])*cos(dt*state[7])*cos(dt*state[8])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8311163267308571660[38] = ((-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (-sin(state[0])*sin(state[1])*sin(state[2]) - cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8311163267308571660[39] = 0;
   out_8311163267308571660[40] = 0;
   out_8311163267308571660[41] = 0;
   out_8311163267308571660[42] = 0;
   out_8311163267308571660[43] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(dt*(sin(state[0])*cos(state[2]) - sin(state[1])*sin(state[2])*cos(state[0]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*sin(state[2])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(dt*(-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8311163267308571660[44] = (dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*sin(state[2])*cos(dt*state[7])*cos(state[1]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + (dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[7])*cos(state[1])*cos(state[2]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_8311163267308571660[45] = 0;
   out_8311163267308571660[46] = 0;
   out_8311163267308571660[47] = 0;
   out_8311163267308571660[48] = 0;
   out_8311163267308571660[49] = 0;
   out_8311163267308571660[50] = 0;
   out_8311163267308571660[51] = 0;
   out_8311163267308571660[52] = 0;
   out_8311163267308571660[53] = 0;
   out_8311163267308571660[54] = 0;
   out_8311163267308571660[55] = 0;
   out_8311163267308571660[56] = 0;
   out_8311163267308571660[57] = 1;
   out_8311163267308571660[58] = 0;
   out_8311163267308571660[59] = 0;
   out_8311163267308571660[60] = 0;
   out_8311163267308571660[61] = 0;
   out_8311163267308571660[62] = 0;
   out_8311163267308571660[63] = 0;
   out_8311163267308571660[64] = 0;
   out_8311163267308571660[65] = 0;
   out_8311163267308571660[66] = dt;
   out_8311163267308571660[67] = 0;
   out_8311163267308571660[68] = 0;
   out_8311163267308571660[69] = 0;
   out_8311163267308571660[70] = 0;
   out_8311163267308571660[71] = 0;
   out_8311163267308571660[72] = 0;
   out_8311163267308571660[73] = 0;
   out_8311163267308571660[74] = 0;
   out_8311163267308571660[75] = 0;
   out_8311163267308571660[76] = 1;
   out_8311163267308571660[77] = 0;
   out_8311163267308571660[78] = 0;
   out_8311163267308571660[79] = 0;
   out_8311163267308571660[80] = 0;
   out_8311163267308571660[81] = 0;
   out_8311163267308571660[82] = 0;
   out_8311163267308571660[83] = 0;
   out_8311163267308571660[84] = 0;
   out_8311163267308571660[85] = dt;
   out_8311163267308571660[86] = 0;
   out_8311163267308571660[87] = 0;
   out_8311163267308571660[88] = 0;
   out_8311163267308571660[89] = 0;
   out_8311163267308571660[90] = 0;
   out_8311163267308571660[91] = 0;
   out_8311163267308571660[92] = 0;
   out_8311163267308571660[93] = 0;
   out_8311163267308571660[94] = 0;
   out_8311163267308571660[95] = 1;
   out_8311163267308571660[96] = 0;
   out_8311163267308571660[97] = 0;
   out_8311163267308571660[98] = 0;
   out_8311163267308571660[99] = 0;
   out_8311163267308571660[100] = 0;
   out_8311163267308571660[101] = 0;
   out_8311163267308571660[102] = 0;
   out_8311163267308571660[103] = 0;
   out_8311163267308571660[104] = dt;
   out_8311163267308571660[105] = 0;
   out_8311163267308571660[106] = 0;
   out_8311163267308571660[107] = 0;
   out_8311163267308571660[108] = 0;
   out_8311163267308571660[109] = 0;
   out_8311163267308571660[110] = 0;
   out_8311163267308571660[111] = 0;
   out_8311163267308571660[112] = 0;
   out_8311163267308571660[113] = 0;
   out_8311163267308571660[114] = 1;
   out_8311163267308571660[115] = 0;
   out_8311163267308571660[116] = 0;
   out_8311163267308571660[117] = 0;
   out_8311163267308571660[118] = 0;
   out_8311163267308571660[119] = 0;
   out_8311163267308571660[120] = 0;
   out_8311163267308571660[121] = 0;
   out_8311163267308571660[122] = 0;
   out_8311163267308571660[123] = 0;
   out_8311163267308571660[124] = 0;
   out_8311163267308571660[125] = 0;
   out_8311163267308571660[126] = 0;
   out_8311163267308571660[127] = 0;
   out_8311163267308571660[128] = 0;
   out_8311163267308571660[129] = 0;
   out_8311163267308571660[130] = 0;
   out_8311163267308571660[131] = 0;
   out_8311163267308571660[132] = 0;
   out_8311163267308571660[133] = 1;
   out_8311163267308571660[134] = 0;
   out_8311163267308571660[135] = 0;
   out_8311163267308571660[136] = 0;
   out_8311163267308571660[137] = 0;
   out_8311163267308571660[138] = 0;
   out_8311163267308571660[139] = 0;
   out_8311163267308571660[140] = 0;
   out_8311163267308571660[141] = 0;
   out_8311163267308571660[142] = 0;
   out_8311163267308571660[143] = 0;
   out_8311163267308571660[144] = 0;
   out_8311163267308571660[145] = 0;
   out_8311163267308571660[146] = 0;
   out_8311163267308571660[147] = 0;
   out_8311163267308571660[148] = 0;
   out_8311163267308571660[149] = 0;
   out_8311163267308571660[150] = 0;
   out_8311163267308571660[151] = 0;
   out_8311163267308571660[152] = 1;
   out_8311163267308571660[153] = 0;
   out_8311163267308571660[154] = 0;
   out_8311163267308571660[155] = 0;
   out_8311163267308571660[156] = 0;
   out_8311163267308571660[157] = 0;
   out_8311163267308571660[158] = 0;
   out_8311163267308571660[159] = 0;
   out_8311163267308571660[160] = 0;
   out_8311163267308571660[161] = 0;
   out_8311163267308571660[162] = 0;
   out_8311163267308571660[163] = 0;
   out_8311163267308571660[164] = 0;
   out_8311163267308571660[165] = 0;
   out_8311163267308571660[166] = 0;
   out_8311163267308571660[167] = 0;
   out_8311163267308571660[168] = 0;
   out_8311163267308571660[169] = 0;
   out_8311163267308571660[170] = 0;
   out_8311163267308571660[171] = 1;
   out_8311163267308571660[172] = 0;
   out_8311163267308571660[173] = 0;
   out_8311163267308571660[174] = 0;
   out_8311163267308571660[175] = 0;
   out_8311163267308571660[176] = 0;
   out_8311163267308571660[177] = 0;
   out_8311163267308571660[178] = 0;
   out_8311163267308571660[179] = 0;
   out_8311163267308571660[180] = 0;
   out_8311163267308571660[181] = 0;
   out_8311163267308571660[182] = 0;
   out_8311163267308571660[183] = 0;
   out_8311163267308571660[184] = 0;
   out_8311163267308571660[185] = 0;
   out_8311163267308571660[186] = 0;
   out_8311163267308571660[187] = 0;
   out_8311163267308571660[188] = 0;
   out_8311163267308571660[189] = 0;
   out_8311163267308571660[190] = 1;
   out_8311163267308571660[191] = 0;
   out_8311163267308571660[192] = 0;
   out_8311163267308571660[193] = 0;
   out_8311163267308571660[194] = 0;
   out_8311163267308571660[195] = 0;
   out_8311163267308571660[196] = 0;
   out_8311163267308571660[197] = 0;
   out_8311163267308571660[198] = 0;
   out_8311163267308571660[199] = 0;
   out_8311163267308571660[200] = 0;
   out_8311163267308571660[201] = 0;
   out_8311163267308571660[202] = 0;
   out_8311163267308571660[203] = 0;
   out_8311163267308571660[204] = 0;
   out_8311163267308571660[205] = 0;
   out_8311163267308571660[206] = 0;
   out_8311163267308571660[207] = 0;
   out_8311163267308571660[208] = 0;
   out_8311163267308571660[209] = 1;
   out_8311163267308571660[210] = 0;
   out_8311163267308571660[211] = 0;
   out_8311163267308571660[212] = 0;
   out_8311163267308571660[213] = 0;
   out_8311163267308571660[214] = 0;
   out_8311163267308571660[215] = 0;
   out_8311163267308571660[216] = 0;
   out_8311163267308571660[217] = 0;
   out_8311163267308571660[218] = 0;
   out_8311163267308571660[219] = 0;
   out_8311163267308571660[220] = 0;
   out_8311163267308571660[221] = 0;
   out_8311163267308571660[222] = 0;
   out_8311163267308571660[223] = 0;
   out_8311163267308571660[224] = 0;
   out_8311163267308571660[225] = 0;
   out_8311163267308571660[226] = 0;
   out_8311163267308571660[227] = 0;
   out_8311163267308571660[228] = 1;
   out_8311163267308571660[229] = 0;
   out_8311163267308571660[230] = 0;
   out_8311163267308571660[231] = 0;
   out_8311163267308571660[232] = 0;
   out_8311163267308571660[233] = 0;
   out_8311163267308571660[234] = 0;
   out_8311163267308571660[235] = 0;
   out_8311163267308571660[236] = 0;
   out_8311163267308571660[237] = 0;
   out_8311163267308571660[238] = 0;
   out_8311163267308571660[239] = 0;
   out_8311163267308571660[240] = 0;
   out_8311163267308571660[241] = 0;
   out_8311163267308571660[242] = 0;
   out_8311163267308571660[243] = 0;
   out_8311163267308571660[244] = 0;
   out_8311163267308571660[245] = 0;
   out_8311163267308571660[246] = 0;
   out_8311163267308571660[247] = 1;
   out_8311163267308571660[248] = 0;
   out_8311163267308571660[249] = 0;
   out_8311163267308571660[250] = 0;
   out_8311163267308571660[251] = 0;
   out_8311163267308571660[252] = 0;
   out_8311163267308571660[253] = 0;
   out_8311163267308571660[254] = 0;
   out_8311163267308571660[255] = 0;
   out_8311163267308571660[256] = 0;
   out_8311163267308571660[257] = 0;
   out_8311163267308571660[258] = 0;
   out_8311163267308571660[259] = 0;
   out_8311163267308571660[260] = 0;
   out_8311163267308571660[261] = 0;
   out_8311163267308571660[262] = 0;
   out_8311163267308571660[263] = 0;
   out_8311163267308571660[264] = 0;
   out_8311163267308571660[265] = 0;
   out_8311163267308571660[266] = 1;
   out_8311163267308571660[267] = 0;
   out_8311163267308571660[268] = 0;
   out_8311163267308571660[269] = 0;
   out_8311163267308571660[270] = 0;
   out_8311163267308571660[271] = 0;
   out_8311163267308571660[272] = 0;
   out_8311163267308571660[273] = 0;
   out_8311163267308571660[274] = 0;
   out_8311163267308571660[275] = 0;
   out_8311163267308571660[276] = 0;
   out_8311163267308571660[277] = 0;
   out_8311163267308571660[278] = 0;
   out_8311163267308571660[279] = 0;
   out_8311163267308571660[280] = 0;
   out_8311163267308571660[281] = 0;
   out_8311163267308571660[282] = 0;
   out_8311163267308571660[283] = 0;
   out_8311163267308571660[284] = 0;
   out_8311163267308571660[285] = 1;
   out_8311163267308571660[286] = 0;
   out_8311163267308571660[287] = 0;
   out_8311163267308571660[288] = 0;
   out_8311163267308571660[289] = 0;
   out_8311163267308571660[290] = 0;
   out_8311163267308571660[291] = 0;
   out_8311163267308571660[292] = 0;
   out_8311163267308571660[293] = 0;
   out_8311163267308571660[294] = 0;
   out_8311163267308571660[295] = 0;
   out_8311163267308571660[296] = 0;
   out_8311163267308571660[297] = 0;
   out_8311163267308571660[298] = 0;
   out_8311163267308571660[299] = 0;
   out_8311163267308571660[300] = 0;
   out_8311163267308571660[301] = 0;
   out_8311163267308571660[302] = 0;
   out_8311163267308571660[303] = 0;
   out_8311163267308571660[304] = 1;
   out_8311163267308571660[305] = 0;
   out_8311163267308571660[306] = 0;
   out_8311163267308571660[307] = 0;
   out_8311163267308571660[308] = 0;
   out_8311163267308571660[309] = 0;
   out_8311163267308571660[310] = 0;
   out_8311163267308571660[311] = 0;
   out_8311163267308571660[312] = 0;
   out_8311163267308571660[313] = 0;
   out_8311163267308571660[314] = 0;
   out_8311163267308571660[315] = 0;
   out_8311163267308571660[316] = 0;
   out_8311163267308571660[317] = 0;
   out_8311163267308571660[318] = 0;
   out_8311163267308571660[319] = 0;
   out_8311163267308571660[320] = 0;
   out_8311163267308571660[321] = 0;
   out_8311163267308571660[322] = 0;
   out_8311163267308571660[323] = 1;
}
void h_4(double *state, double *unused, double *out_219487443698006818) {
   out_219487443698006818[0] = state[6] + state[9];
   out_219487443698006818[1] = state[7] + state[10];
   out_219487443698006818[2] = state[8] + state[11];
}
void H_4(double *state, double *unused, double *out_1679009969539021085) {
   out_1679009969539021085[0] = 0;
   out_1679009969539021085[1] = 0;
   out_1679009969539021085[2] = 0;
   out_1679009969539021085[3] = 0;
   out_1679009969539021085[4] = 0;
   out_1679009969539021085[5] = 0;
   out_1679009969539021085[6] = 1;
   out_1679009969539021085[7] = 0;
   out_1679009969539021085[8] = 0;
   out_1679009969539021085[9] = 1;
   out_1679009969539021085[10] = 0;
   out_1679009969539021085[11] = 0;
   out_1679009969539021085[12] = 0;
   out_1679009969539021085[13] = 0;
   out_1679009969539021085[14] = 0;
   out_1679009969539021085[15] = 0;
   out_1679009969539021085[16] = 0;
   out_1679009969539021085[17] = 0;
   out_1679009969539021085[18] = 0;
   out_1679009969539021085[19] = 0;
   out_1679009969539021085[20] = 0;
   out_1679009969539021085[21] = 0;
   out_1679009969539021085[22] = 0;
   out_1679009969539021085[23] = 0;
   out_1679009969539021085[24] = 0;
   out_1679009969539021085[25] = 1;
   out_1679009969539021085[26] = 0;
   out_1679009969539021085[27] = 0;
   out_1679009969539021085[28] = 1;
   out_1679009969539021085[29] = 0;
   out_1679009969539021085[30] = 0;
   out_1679009969539021085[31] = 0;
   out_1679009969539021085[32] = 0;
   out_1679009969539021085[33] = 0;
   out_1679009969539021085[34] = 0;
   out_1679009969539021085[35] = 0;
   out_1679009969539021085[36] = 0;
   out_1679009969539021085[37] = 0;
   out_1679009969539021085[38] = 0;
   out_1679009969539021085[39] = 0;
   out_1679009969539021085[40] = 0;
   out_1679009969539021085[41] = 0;
   out_1679009969539021085[42] = 0;
   out_1679009969539021085[43] = 0;
   out_1679009969539021085[44] = 1;
   out_1679009969539021085[45] = 0;
   out_1679009969539021085[46] = 0;
   out_1679009969539021085[47] = 1;
   out_1679009969539021085[48] = 0;
   out_1679009969539021085[49] = 0;
   out_1679009969539021085[50] = 0;
   out_1679009969539021085[51] = 0;
   out_1679009969539021085[52] = 0;
   out_1679009969539021085[53] = 0;
}
void h_10(double *state, double *unused, double *out_4816159221483496394) {
   out_4816159221483496394[0] = 9.8100000000000005*sin(state[1]) - state[4]*state[8] + state[5]*state[7] + state[12] + state[15];
   out_4816159221483496394[1] = -9.8100000000000005*sin(state[0])*cos(state[1]) + state[3]*state[8] - state[5]*state[6] + state[13] + state[16];
   out_4816159221483496394[2] = -9.8100000000000005*cos(state[0])*cos(state[1]) - state[3]*state[7] + state[4]*state[6] + state[14] + state[17];
}
void H_10(double *state, double *unused, double *out_8986561101865909367) {
   out_8986561101865909367[0] = 0;
   out_8986561101865909367[1] = 9.8100000000000005*cos(state[1]);
   out_8986561101865909367[2] = 0;
   out_8986561101865909367[3] = 0;
   out_8986561101865909367[4] = -state[8];
   out_8986561101865909367[5] = state[7];
   out_8986561101865909367[6] = 0;
   out_8986561101865909367[7] = state[5];
   out_8986561101865909367[8] = -state[4];
   out_8986561101865909367[9] = 0;
   out_8986561101865909367[10] = 0;
   out_8986561101865909367[11] = 0;
   out_8986561101865909367[12] = 1;
   out_8986561101865909367[13] = 0;
   out_8986561101865909367[14] = 0;
   out_8986561101865909367[15] = 1;
   out_8986561101865909367[16] = 0;
   out_8986561101865909367[17] = 0;
   out_8986561101865909367[18] = -9.8100000000000005*cos(state[0])*cos(state[1]);
   out_8986561101865909367[19] = 9.8100000000000005*sin(state[0])*sin(state[1]);
   out_8986561101865909367[20] = 0;
   out_8986561101865909367[21] = state[8];
   out_8986561101865909367[22] = 0;
   out_8986561101865909367[23] = -state[6];
   out_8986561101865909367[24] = -state[5];
   out_8986561101865909367[25] = 0;
   out_8986561101865909367[26] = state[3];
   out_8986561101865909367[27] = 0;
   out_8986561101865909367[28] = 0;
   out_8986561101865909367[29] = 0;
   out_8986561101865909367[30] = 0;
   out_8986561101865909367[31] = 1;
   out_8986561101865909367[32] = 0;
   out_8986561101865909367[33] = 0;
   out_8986561101865909367[34] = 1;
   out_8986561101865909367[35] = 0;
   out_8986561101865909367[36] = 9.8100000000000005*sin(state[0])*cos(state[1]);
   out_8986561101865909367[37] = 9.8100000000000005*sin(state[1])*cos(state[0]);
   out_8986561101865909367[38] = 0;
   out_8986561101865909367[39] = -state[7];
   out_8986561101865909367[40] = state[6];
   out_8986561101865909367[41] = 0;
   out_8986561101865909367[42] = state[4];
   out_8986561101865909367[43] = -state[3];
   out_8986561101865909367[44] = 0;
   out_8986561101865909367[45] = 0;
   out_8986561101865909367[46] = 0;
   out_8986561101865909367[47] = 0;
   out_8986561101865909367[48] = 0;
   out_8986561101865909367[49] = 0;
   out_8986561101865909367[50] = 1;
   out_8986561101865909367[51] = 0;
   out_8986561101865909367[52] = 0;
   out_8986561101865909367[53] = 1;
}
void h_13(double *state, double *unused, double *out_1351464895098337424) {
   out_1351464895098337424[0] = state[3];
   out_1351464895098337424[1] = state[4];
   out_1351464895098337424[2] = state[5];
}
void H_13(double *state, double *unused, double *out_5931621238777679844) {
   out_5931621238777679844[0] = 0;
   out_5931621238777679844[1] = 0;
   out_5931621238777679844[2] = 0;
   out_5931621238777679844[3] = 1;
   out_5931621238777679844[4] = 0;
   out_5931621238777679844[5] = 0;
   out_5931621238777679844[6] = 0;
   out_5931621238777679844[7] = 0;
   out_5931621238777679844[8] = 0;
   out_5931621238777679844[9] = 0;
   out_5931621238777679844[10] = 0;
   out_5931621238777679844[11] = 0;
   out_5931621238777679844[12] = 0;
   out_5931621238777679844[13] = 0;
   out_5931621238777679844[14] = 0;
   out_5931621238777679844[15] = 0;
   out_5931621238777679844[16] = 0;
   out_5931621238777679844[17] = 0;
   out_5931621238777679844[18] = 0;
   out_5931621238777679844[19] = 0;
   out_5931621238777679844[20] = 0;
   out_5931621238777679844[21] = 0;
   out_5931621238777679844[22] = 1;
   out_5931621238777679844[23] = 0;
   out_5931621238777679844[24] = 0;
   out_5931621238777679844[25] = 0;
   out_5931621238777679844[26] = 0;
   out_5931621238777679844[27] = 0;
   out_5931621238777679844[28] = 0;
   out_5931621238777679844[29] = 0;
   out_5931621238777679844[30] = 0;
   out_5931621238777679844[31] = 0;
   out_5931621238777679844[32] = 0;
   out_5931621238777679844[33] = 0;
   out_5931621238777679844[34] = 0;
   out_5931621238777679844[35] = 0;
   out_5931621238777679844[36] = 0;
   out_5931621238777679844[37] = 0;
   out_5931621238777679844[38] = 0;
   out_5931621238777679844[39] = 0;
   out_5931621238777679844[40] = 0;
   out_5931621238777679844[41] = 1;
   out_5931621238777679844[42] = 0;
   out_5931621238777679844[43] = 0;
   out_5931621238777679844[44] = 0;
   out_5931621238777679844[45] = 0;
   out_5931621238777679844[46] = 0;
   out_5931621238777679844[47] = 0;
   out_5931621238777679844[48] = 0;
   out_5931621238777679844[49] = 0;
   out_5931621238777679844[50] = 0;
   out_5931621238777679844[51] = 0;
   out_5931621238777679844[52] = 0;
   out_5931621238777679844[53] = 0;
}
void h_14(double *state, double *unused, double *out_5955225641132209249) {
   out_5955225641132209249[0] = state[6];
   out_5955225641132209249[1] = state[7];
   out_5955225641132209249[2] = state[8];
}
void H_14(double *state, double *unused, double *out_2284230886800463444) {
   out_2284230886800463444[0] = 0;
   out_2284230886800463444[1] = 0;
   out_2284230886800463444[2] = 0;
   out_2284230886800463444[3] = 0;
   out_2284230886800463444[4] = 0;
   out_2284230886800463444[5] = 0;
   out_2284230886800463444[6] = 1;
   out_2284230886800463444[7] = 0;
   out_2284230886800463444[8] = 0;
   out_2284230886800463444[9] = 0;
   out_2284230886800463444[10] = 0;
   out_2284230886800463444[11] = 0;
   out_2284230886800463444[12] = 0;
   out_2284230886800463444[13] = 0;
   out_2284230886800463444[14] = 0;
   out_2284230886800463444[15] = 0;
   out_2284230886800463444[16] = 0;
   out_2284230886800463444[17] = 0;
   out_2284230886800463444[18] = 0;
   out_2284230886800463444[19] = 0;
   out_2284230886800463444[20] = 0;
   out_2284230886800463444[21] = 0;
   out_2284230886800463444[22] = 0;
   out_2284230886800463444[23] = 0;
   out_2284230886800463444[24] = 0;
   out_2284230886800463444[25] = 1;
   out_2284230886800463444[26] = 0;
   out_2284230886800463444[27] = 0;
   out_2284230886800463444[28] = 0;
   out_2284230886800463444[29] = 0;
   out_2284230886800463444[30] = 0;
   out_2284230886800463444[31] = 0;
   out_2284230886800463444[32] = 0;
   out_2284230886800463444[33] = 0;
   out_2284230886800463444[34] = 0;
   out_2284230886800463444[35] = 0;
   out_2284230886800463444[36] = 0;
   out_2284230886800463444[37] = 0;
   out_2284230886800463444[38] = 0;
   out_2284230886800463444[39] = 0;
   out_2284230886800463444[40] = 0;
   out_2284230886800463444[41] = 0;
   out_2284230886800463444[42] = 0;
   out_2284230886800463444[43] = 0;
   out_2284230886800463444[44] = 1;
   out_2284230886800463444[45] = 0;
   out_2284230886800463444[46] = 0;
   out_2284230886800463444[47] = 0;
   out_2284230886800463444[48] = 0;
   out_2284230886800463444[49] = 0;
   out_2284230886800463444[50] = 0;
   out_2284230886800463444[51] = 0;
   out_2284230886800463444[52] = 0;
   out_2284230886800463444[53] = 0;
}
#include <eigen3/Eigen/Dense>
#include <iostream>

typedef Eigen::Matrix<double, DIM, DIM, Eigen::RowMajor> DDM;
typedef Eigen::Matrix<double, EDIM, EDIM, Eigen::RowMajor> EEM;
typedef Eigen::Matrix<double, DIM, EDIM, Eigen::RowMajor> DEM;

void predict(double *in_x, double *in_P, double *in_Q, double dt) {
  typedef Eigen::Matrix<double, MEDIM, MEDIM, Eigen::RowMajor> RRM;

  double nx[DIM] = {0};
  double in_F[EDIM*EDIM] = {0};

  // functions from sympy
  f_fun(in_x, dt, nx);
  F_fun(in_x, dt, in_F);


  EEM F(in_F);
  EEM P(in_P);
  EEM Q(in_Q);

  RRM F_main = F.topLeftCorner(MEDIM, MEDIM);
  P.topLeftCorner(MEDIM, MEDIM) = (F_main * P.topLeftCorner(MEDIM, MEDIM)) * F_main.transpose();
  P.topRightCorner(MEDIM, EDIM - MEDIM) = F_main * P.topRightCorner(MEDIM, EDIM - MEDIM);
  P.bottomLeftCorner(EDIM - MEDIM, MEDIM) = P.bottomLeftCorner(EDIM - MEDIM, MEDIM) * F_main.transpose();

  P = P + dt*Q;

  // copy out state
  memcpy(in_x, nx, DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
}

// note: extra_args dim only correct when null space projecting
// otherwise 1
template <int ZDIM, int EADIM, bool MAHA_TEST>
void update(double *in_x, double *in_P, Hfun h_fun, Hfun H_fun, Hfun Hea_fun, double *in_z, double *in_R, double *in_ea, double MAHA_THRESHOLD) {
  typedef Eigen::Matrix<double, ZDIM, ZDIM, Eigen::RowMajor> ZZM;
  typedef Eigen::Matrix<double, ZDIM, DIM, Eigen::RowMajor> ZDM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, EDIM, Eigen::RowMajor> XEM;
  //typedef Eigen::Matrix<double, EDIM, ZDIM, Eigen::RowMajor> EZM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, 1> X1M;
  typedef Eigen::Matrix<double, Eigen::Dynamic, Eigen::Dynamic, Eigen::RowMajor> XXM;

  double in_hx[ZDIM] = {0};
  double in_H[ZDIM * DIM] = {0};
  double in_H_mod[EDIM * DIM] = {0};
  double delta_x[EDIM] = {0};
  double x_new[DIM] = {0};


  // state x, P
  Eigen::Matrix<double, ZDIM, 1> z(in_z);
  EEM P(in_P);
  ZZM pre_R(in_R);

  // functions from sympy
  h_fun(in_x, in_ea, in_hx);
  H_fun(in_x, in_ea, in_H);
  ZDM pre_H(in_H);

  // get y (y = z - hx)
  Eigen::Matrix<double, ZDIM, 1> pre_y(in_hx); pre_y = z - pre_y;
  X1M y; XXM H; XXM R;
  if (Hea_fun){
    typedef Eigen::Matrix<double, ZDIM, EADIM, Eigen::RowMajor> ZAM;
    double in_Hea[ZDIM * EADIM] = {0};
    Hea_fun(in_x, in_ea, in_Hea);
    ZAM Hea(in_Hea);
    XXM A = Hea.transpose().fullPivLu().kernel();


    y = A.transpose() * pre_y;
    H = A.transpose() * pre_H;
    R = A.transpose() * pre_R * A;
  } else {
    y = pre_y;
    H = pre_H;
    R = pre_R;
  }
  // get modified H
  H_mod_fun(in_x, in_H_mod);
  DEM H_mod(in_H_mod);
  XEM H_err = H * H_mod;

  // Do mahalobis distance test
  if (MAHA_TEST){
    XXM a = (H_err * P * H_err.transpose() + R).inverse();
    double maha_dist = y.transpose() * a * y;
    if (maha_dist > MAHA_THRESHOLD){
      R = 1.0e16 * R;
    }
  }

  // Outlier resilient weighting
  double weight = 1;//(1.5)/(1 + y.squaredNorm()/R.sum());

  // kalman gains and I_KH
  XXM S = ((H_err * P) * H_err.transpose()) + R/weight;
  XEM KT = S.fullPivLu().solve(H_err * P.transpose());
  //EZM K = KT.transpose(); TODO: WHY DOES THIS NOT COMPILE?
  //EZM K = S.fullPivLu().solve(H_err * P.transpose()).transpose();
  //std::cout << "Here is the matrix rot:\n" << K << std::endl;
  EEM I_KH = Eigen::Matrix<double, EDIM, EDIM>::Identity() - (KT.transpose() * H_err);

  // update state by injecting dx
  Eigen::Matrix<double, EDIM, 1> dx(delta_x);
  dx  = (KT.transpose() * y);
  memcpy(delta_x, dx.data(), EDIM * sizeof(double));
  err_fun(in_x, delta_x, x_new);
  Eigen::Matrix<double, DIM, 1> x(x_new);

  // update cov
  P = ((I_KH * P) * I_KH.transpose()) + ((KT.transpose() * R) * KT);

  // copy out state
  memcpy(in_x, x.data(), DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
  memcpy(in_z, y.data(), y.rows() * sizeof(double));
}




}
extern "C" {

void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_4, H_4, NULL, in_z, in_R, in_ea, MAHA_THRESH_4);
}
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_10, H_10, NULL, in_z, in_R, in_ea, MAHA_THRESH_10);
}
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_13, H_13, NULL, in_z, in_R, in_ea, MAHA_THRESH_13);
}
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_14, H_14, NULL, in_z, in_R, in_ea, MAHA_THRESH_14);
}
void pose_err_fun(double *nom_x, double *delta_x, double *out_7235330630460838500) {
  err_fun(nom_x, delta_x, out_7235330630460838500);
}
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_1117441300184766301) {
  inv_err_fun(nom_x, true_x, out_1117441300184766301);
}
void pose_H_mod_fun(double *state, double *out_2433170971593733692) {
  H_mod_fun(state, out_2433170971593733692);
}
void pose_f_fun(double *state, double dt, double *out_3643169537466585517) {
  f_fun(state,  dt, out_3643169537466585517);
}
void pose_F_fun(double *state, double dt, double *out_8311163267308571660) {
  F_fun(state,  dt, out_8311163267308571660);
}
void pose_h_4(double *state, double *unused, double *out_219487443698006818) {
  h_4(state, unused, out_219487443698006818);
}
void pose_H_4(double *state, double *unused, double *out_1679009969539021085) {
  H_4(state, unused, out_1679009969539021085);
}
void pose_h_10(double *state, double *unused, double *out_4816159221483496394) {
  h_10(state, unused, out_4816159221483496394);
}
void pose_H_10(double *state, double *unused, double *out_8986561101865909367) {
  H_10(state, unused, out_8986561101865909367);
}
void pose_h_13(double *state, double *unused, double *out_1351464895098337424) {
  h_13(state, unused, out_1351464895098337424);
}
void pose_H_13(double *state, double *unused, double *out_5931621238777679844) {
  H_13(state, unused, out_5931621238777679844);
}
void pose_h_14(double *state, double *unused, double *out_5955225641132209249) {
  h_14(state, unused, out_5955225641132209249);
}
void pose_H_14(double *state, double *unused, double *out_2284230886800463444) {
  H_14(state, unused, out_2284230886800463444);
}
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt) {
  predict(in_x, in_P, in_Q, dt);
}
}

const EKF pose = {
  .name = "pose",
  .kinds = { 4, 10, 13, 14 },
  .feature_kinds = {  },
  .f_fun = pose_f_fun,
  .F_fun = pose_F_fun,
  .err_fun = pose_err_fun,
  .inv_err_fun = pose_inv_err_fun,
  .H_mod_fun = pose_H_mod_fun,
  .predict = pose_predict,
  .hs = {
    { 4, pose_h_4 },
    { 10, pose_h_10 },
    { 13, pose_h_13 },
    { 14, pose_h_14 },
  },
  .Hs = {
    { 4, pose_H_4 },
    { 10, pose_H_10 },
    { 13, pose_H_13 },
    { 14, pose_H_14 },
  },
  .updates = {
    { 4, pose_update_4 },
    { 10, pose_update_10 },
    { 13, pose_update_13 },
    { 14, pose_update_14 },
  },
  .Hes = {
  },
  .sets = {
  },
  .extra_routines = {
  },
};

ekf_lib_init(pose)
