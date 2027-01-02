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
void err_fun(double *nom_x, double *delta_x, double *out_7579935208380004027) {
   out_7579935208380004027[0] = delta_x[0] + nom_x[0];
   out_7579935208380004027[1] = delta_x[1] + nom_x[1];
   out_7579935208380004027[2] = delta_x[2] + nom_x[2];
   out_7579935208380004027[3] = delta_x[3] + nom_x[3];
   out_7579935208380004027[4] = delta_x[4] + nom_x[4];
   out_7579935208380004027[5] = delta_x[5] + nom_x[5];
   out_7579935208380004027[6] = delta_x[6] + nom_x[6];
   out_7579935208380004027[7] = delta_x[7] + nom_x[7];
   out_7579935208380004027[8] = delta_x[8] + nom_x[8];
   out_7579935208380004027[9] = delta_x[9] + nom_x[9];
   out_7579935208380004027[10] = delta_x[10] + nom_x[10];
   out_7579935208380004027[11] = delta_x[11] + nom_x[11];
   out_7579935208380004027[12] = delta_x[12] + nom_x[12];
   out_7579935208380004027[13] = delta_x[13] + nom_x[13];
   out_7579935208380004027[14] = delta_x[14] + nom_x[14];
   out_7579935208380004027[15] = delta_x[15] + nom_x[15];
   out_7579935208380004027[16] = delta_x[16] + nom_x[16];
   out_7579935208380004027[17] = delta_x[17] + nom_x[17];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_8631908315377645211) {
   out_8631908315377645211[0] = -nom_x[0] + true_x[0];
   out_8631908315377645211[1] = -nom_x[1] + true_x[1];
   out_8631908315377645211[2] = -nom_x[2] + true_x[2];
   out_8631908315377645211[3] = -nom_x[3] + true_x[3];
   out_8631908315377645211[4] = -nom_x[4] + true_x[4];
   out_8631908315377645211[5] = -nom_x[5] + true_x[5];
   out_8631908315377645211[6] = -nom_x[6] + true_x[6];
   out_8631908315377645211[7] = -nom_x[7] + true_x[7];
   out_8631908315377645211[8] = -nom_x[8] + true_x[8];
   out_8631908315377645211[9] = -nom_x[9] + true_x[9];
   out_8631908315377645211[10] = -nom_x[10] + true_x[10];
   out_8631908315377645211[11] = -nom_x[11] + true_x[11];
   out_8631908315377645211[12] = -nom_x[12] + true_x[12];
   out_8631908315377645211[13] = -nom_x[13] + true_x[13];
   out_8631908315377645211[14] = -nom_x[14] + true_x[14];
   out_8631908315377645211[15] = -nom_x[15] + true_x[15];
   out_8631908315377645211[16] = -nom_x[16] + true_x[16];
   out_8631908315377645211[17] = -nom_x[17] + true_x[17];
}
void H_mod_fun(double *state, double *out_285309978218370962) {
   out_285309978218370962[0] = 1.0;
   out_285309978218370962[1] = 0.0;
   out_285309978218370962[2] = 0.0;
   out_285309978218370962[3] = 0.0;
   out_285309978218370962[4] = 0.0;
   out_285309978218370962[5] = 0.0;
   out_285309978218370962[6] = 0.0;
   out_285309978218370962[7] = 0.0;
   out_285309978218370962[8] = 0.0;
   out_285309978218370962[9] = 0.0;
   out_285309978218370962[10] = 0.0;
   out_285309978218370962[11] = 0.0;
   out_285309978218370962[12] = 0.0;
   out_285309978218370962[13] = 0.0;
   out_285309978218370962[14] = 0.0;
   out_285309978218370962[15] = 0.0;
   out_285309978218370962[16] = 0.0;
   out_285309978218370962[17] = 0.0;
   out_285309978218370962[18] = 0.0;
   out_285309978218370962[19] = 1.0;
   out_285309978218370962[20] = 0.0;
   out_285309978218370962[21] = 0.0;
   out_285309978218370962[22] = 0.0;
   out_285309978218370962[23] = 0.0;
   out_285309978218370962[24] = 0.0;
   out_285309978218370962[25] = 0.0;
   out_285309978218370962[26] = 0.0;
   out_285309978218370962[27] = 0.0;
   out_285309978218370962[28] = 0.0;
   out_285309978218370962[29] = 0.0;
   out_285309978218370962[30] = 0.0;
   out_285309978218370962[31] = 0.0;
   out_285309978218370962[32] = 0.0;
   out_285309978218370962[33] = 0.0;
   out_285309978218370962[34] = 0.0;
   out_285309978218370962[35] = 0.0;
   out_285309978218370962[36] = 0.0;
   out_285309978218370962[37] = 0.0;
   out_285309978218370962[38] = 1.0;
   out_285309978218370962[39] = 0.0;
   out_285309978218370962[40] = 0.0;
   out_285309978218370962[41] = 0.0;
   out_285309978218370962[42] = 0.0;
   out_285309978218370962[43] = 0.0;
   out_285309978218370962[44] = 0.0;
   out_285309978218370962[45] = 0.0;
   out_285309978218370962[46] = 0.0;
   out_285309978218370962[47] = 0.0;
   out_285309978218370962[48] = 0.0;
   out_285309978218370962[49] = 0.0;
   out_285309978218370962[50] = 0.0;
   out_285309978218370962[51] = 0.0;
   out_285309978218370962[52] = 0.0;
   out_285309978218370962[53] = 0.0;
   out_285309978218370962[54] = 0.0;
   out_285309978218370962[55] = 0.0;
   out_285309978218370962[56] = 0.0;
   out_285309978218370962[57] = 1.0;
   out_285309978218370962[58] = 0.0;
   out_285309978218370962[59] = 0.0;
   out_285309978218370962[60] = 0.0;
   out_285309978218370962[61] = 0.0;
   out_285309978218370962[62] = 0.0;
   out_285309978218370962[63] = 0.0;
   out_285309978218370962[64] = 0.0;
   out_285309978218370962[65] = 0.0;
   out_285309978218370962[66] = 0.0;
   out_285309978218370962[67] = 0.0;
   out_285309978218370962[68] = 0.0;
   out_285309978218370962[69] = 0.0;
   out_285309978218370962[70] = 0.0;
   out_285309978218370962[71] = 0.0;
   out_285309978218370962[72] = 0.0;
   out_285309978218370962[73] = 0.0;
   out_285309978218370962[74] = 0.0;
   out_285309978218370962[75] = 0.0;
   out_285309978218370962[76] = 1.0;
   out_285309978218370962[77] = 0.0;
   out_285309978218370962[78] = 0.0;
   out_285309978218370962[79] = 0.0;
   out_285309978218370962[80] = 0.0;
   out_285309978218370962[81] = 0.0;
   out_285309978218370962[82] = 0.0;
   out_285309978218370962[83] = 0.0;
   out_285309978218370962[84] = 0.0;
   out_285309978218370962[85] = 0.0;
   out_285309978218370962[86] = 0.0;
   out_285309978218370962[87] = 0.0;
   out_285309978218370962[88] = 0.0;
   out_285309978218370962[89] = 0.0;
   out_285309978218370962[90] = 0.0;
   out_285309978218370962[91] = 0.0;
   out_285309978218370962[92] = 0.0;
   out_285309978218370962[93] = 0.0;
   out_285309978218370962[94] = 0.0;
   out_285309978218370962[95] = 1.0;
   out_285309978218370962[96] = 0.0;
   out_285309978218370962[97] = 0.0;
   out_285309978218370962[98] = 0.0;
   out_285309978218370962[99] = 0.0;
   out_285309978218370962[100] = 0.0;
   out_285309978218370962[101] = 0.0;
   out_285309978218370962[102] = 0.0;
   out_285309978218370962[103] = 0.0;
   out_285309978218370962[104] = 0.0;
   out_285309978218370962[105] = 0.0;
   out_285309978218370962[106] = 0.0;
   out_285309978218370962[107] = 0.0;
   out_285309978218370962[108] = 0.0;
   out_285309978218370962[109] = 0.0;
   out_285309978218370962[110] = 0.0;
   out_285309978218370962[111] = 0.0;
   out_285309978218370962[112] = 0.0;
   out_285309978218370962[113] = 0.0;
   out_285309978218370962[114] = 1.0;
   out_285309978218370962[115] = 0.0;
   out_285309978218370962[116] = 0.0;
   out_285309978218370962[117] = 0.0;
   out_285309978218370962[118] = 0.0;
   out_285309978218370962[119] = 0.0;
   out_285309978218370962[120] = 0.0;
   out_285309978218370962[121] = 0.0;
   out_285309978218370962[122] = 0.0;
   out_285309978218370962[123] = 0.0;
   out_285309978218370962[124] = 0.0;
   out_285309978218370962[125] = 0.0;
   out_285309978218370962[126] = 0.0;
   out_285309978218370962[127] = 0.0;
   out_285309978218370962[128] = 0.0;
   out_285309978218370962[129] = 0.0;
   out_285309978218370962[130] = 0.0;
   out_285309978218370962[131] = 0.0;
   out_285309978218370962[132] = 0.0;
   out_285309978218370962[133] = 1.0;
   out_285309978218370962[134] = 0.0;
   out_285309978218370962[135] = 0.0;
   out_285309978218370962[136] = 0.0;
   out_285309978218370962[137] = 0.0;
   out_285309978218370962[138] = 0.0;
   out_285309978218370962[139] = 0.0;
   out_285309978218370962[140] = 0.0;
   out_285309978218370962[141] = 0.0;
   out_285309978218370962[142] = 0.0;
   out_285309978218370962[143] = 0.0;
   out_285309978218370962[144] = 0.0;
   out_285309978218370962[145] = 0.0;
   out_285309978218370962[146] = 0.0;
   out_285309978218370962[147] = 0.0;
   out_285309978218370962[148] = 0.0;
   out_285309978218370962[149] = 0.0;
   out_285309978218370962[150] = 0.0;
   out_285309978218370962[151] = 0.0;
   out_285309978218370962[152] = 1.0;
   out_285309978218370962[153] = 0.0;
   out_285309978218370962[154] = 0.0;
   out_285309978218370962[155] = 0.0;
   out_285309978218370962[156] = 0.0;
   out_285309978218370962[157] = 0.0;
   out_285309978218370962[158] = 0.0;
   out_285309978218370962[159] = 0.0;
   out_285309978218370962[160] = 0.0;
   out_285309978218370962[161] = 0.0;
   out_285309978218370962[162] = 0.0;
   out_285309978218370962[163] = 0.0;
   out_285309978218370962[164] = 0.0;
   out_285309978218370962[165] = 0.0;
   out_285309978218370962[166] = 0.0;
   out_285309978218370962[167] = 0.0;
   out_285309978218370962[168] = 0.0;
   out_285309978218370962[169] = 0.0;
   out_285309978218370962[170] = 0.0;
   out_285309978218370962[171] = 1.0;
   out_285309978218370962[172] = 0.0;
   out_285309978218370962[173] = 0.0;
   out_285309978218370962[174] = 0.0;
   out_285309978218370962[175] = 0.0;
   out_285309978218370962[176] = 0.0;
   out_285309978218370962[177] = 0.0;
   out_285309978218370962[178] = 0.0;
   out_285309978218370962[179] = 0.0;
   out_285309978218370962[180] = 0.0;
   out_285309978218370962[181] = 0.0;
   out_285309978218370962[182] = 0.0;
   out_285309978218370962[183] = 0.0;
   out_285309978218370962[184] = 0.0;
   out_285309978218370962[185] = 0.0;
   out_285309978218370962[186] = 0.0;
   out_285309978218370962[187] = 0.0;
   out_285309978218370962[188] = 0.0;
   out_285309978218370962[189] = 0.0;
   out_285309978218370962[190] = 1.0;
   out_285309978218370962[191] = 0.0;
   out_285309978218370962[192] = 0.0;
   out_285309978218370962[193] = 0.0;
   out_285309978218370962[194] = 0.0;
   out_285309978218370962[195] = 0.0;
   out_285309978218370962[196] = 0.0;
   out_285309978218370962[197] = 0.0;
   out_285309978218370962[198] = 0.0;
   out_285309978218370962[199] = 0.0;
   out_285309978218370962[200] = 0.0;
   out_285309978218370962[201] = 0.0;
   out_285309978218370962[202] = 0.0;
   out_285309978218370962[203] = 0.0;
   out_285309978218370962[204] = 0.0;
   out_285309978218370962[205] = 0.0;
   out_285309978218370962[206] = 0.0;
   out_285309978218370962[207] = 0.0;
   out_285309978218370962[208] = 0.0;
   out_285309978218370962[209] = 1.0;
   out_285309978218370962[210] = 0.0;
   out_285309978218370962[211] = 0.0;
   out_285309978218370962[212] = 0.0;
   out_285309978218370962[213] = 0.0;
   out_285309978218370962[214] = 0.0;
   out_285309978218370962[215] = 0.0;
   out_285309978218370962[216] = 0.0;
   out_285309978218370962[217] = 0.0;
   out_285309978218370962[218] = 0.0;
   out_285309978218370962[219] = 0.0;
   out_285309978218370962[220] = 0.0;
   out_285309978218370962[221] = 0.0;
   out_285309978218370962[222] = 0.0;
   out_285309978218370962[223] = 0.0;
   out_285309978218370962[224] = 0.0;
   out_285309978218370962[225] = 0.0;
   out_285309978218370962[226] = 0.0;
   out_285309978218370962[227] = 0.0;
   out_285309978218370962[228] = 1.0;
   out_285309978218370962[229] = 0.0;
   out_285309978218370962[230] = 0.0;
   out_285309978218370962[231] = 0.0;
   out_285309978218370962[232] = 0.0;
   out_285309978218370962[233] = 0.0;
   out_285309978218370962[234] = 0.0;
   out_285309978218370962[235] = 0.0;
   out_285309978218370962[236] = 0.0;
   out_285309978218370962[237] = 0.0;
   out_285309978218370962[238] = 0.0;
   out_285309978218370962[239] = 0.0;
   out_285309978218370962[240] = 0.0;
   out_285309978218370962[241] = 0.0;
   out_285309978218370962[242] = 0.0;
   out_285309978218370962[243] = 0.0;
   out_285309978218370962[244] = 0.0;
   out_285309978218370962[245] = 0.0;
   out_285309978218370962[246] = 0.0;
   out_285309978218370962[247] = 1.0;
   out_285309978218370962[248] = 0.0;
   out_285309978218370962[249] = 0.0;
   out_285309978218370962[250] = 0.0;
   out_285309978218370962[251] = 0.0;
   out_285309978218370962[252] = 0.0;
   out_285309978218370962[253] = 0.0;
   out_285309978218370962[254] = 0.0;
   out_285309978218370962[255] = 0.0;
   out_285309978218370962[256] = 0.0;
   out_285309978218370962[257] = 0.0;
   out_285309978218370962[258] = 0.0;
   out_285309978218370962[259] = 0.0;
   out_285309978218370962[260] = 0.0;
   out_285309978218370962[261] = 0.0;
   out_285309978218370962[262] = 0.0;
   out_285309978218370962[263] = 0.0;
   out_285309978218370962[264] = 0.0;
   out_285309978218370962[265] = 0.0;
   out_285309978218370962[266] = 1.0;
   out_285309978218370962[267] = 0.0;
   out_285309978218370962[268] = 0.0;
   out_285309978218370962[269] = 0.0;
   out_285309978218370962[270] = 0.0;
   out_285309978218370962[271] = 0.0;
   out_285309978218370962[272] = 0.0;
   out_285309978218370962[273] = 0.0;
   out_285309978218370962[274] = 0.0;
   out_285309978218370962[275] = 0.0;
   out_285309978218370962[276] = 0.0;
   out_285309978218370962[277] = 0.0;
   out_285309978218370962[278] = 0.0;
   out_285309978218370962[279] = 0.0;
   out_285309978218370962[280] = 0.0;
   out_285309978218370962[281] = 0.0;
   out_285309978218370962[282] = 0.0;
   out_285309978218370962[283] = 0.0;
   out_285309978218370962[284] = 0.0;
   out_285309978218370962[285] = 1.0;
   out_285309978218370962[286] = 0.0;
   out_285309978218370962[287] = 0.0;
   out_285309978218370962[288] = 0.0;
   out_285309978218370962[289] = 0.0;
   out_285309978218370962[290] = 0.0;
   out_285309978218370962[291] = 0.0;
   out_285309978218370962[292] = 0.0;
   out_285309978218370962[293] = 0.0;
   out_285309978218370962[294] = 0.0;
   out_285309978218370962[295] = 0.0;
   out_285309978218370962[296] = 0.0;
   out_285309978218370962[297] = 0.0;
   out_285309978218370962[298] = 0.0;
   out_285309978218370962[299] = 0.0;
   out_285309978218370962[300] = 0.0;
   out_285309978218370962[301] = 0.0;
   out_285309978218370962[302] = 0.0;
   out_285309978218370962[303] = 0.0;
   out_285309978218370962[304] = 1.0;
   out_285309978218370962[305] = 0.0;
   out_285309978218370962[306] = 0.0;
   out_285309978218370962[307] = 0.0;
   out_285309978218370962[308] = 0.0;
   out_285309978218370962[309] = 0.0;
   out_285309978218370962[310] = 0.0;
   out_285309978218370962[311] = 0.0;
   out_285309978218370962[312] = 0.0;
   out_285309978218370962[313] = 0.0;
   out_285309978218370962[314] = 0.0;
   out_285309978218370962[315] = 0.0;
   out_285309978218370962[316] = 0.0;
   out_285309978218370962[317] = 0.0;
   out_285309978218370962[318] = 0.0;
   out_285309978218370962[319] = 0.0;
   out_285309978218370962[320] = 0.0;
   out_285309978218370962[321] = 0.0;
   out_285309978218370962[322] = 0.0;
   out_285309978218370962[323] = 1.0;
}
void f_fun(double *state, double dt, double *out_1867157520530755304) {
   out_1867157520530755304[0] = atan2((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), -(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]));
   out_1867157520530755304[1] = asin(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]));
   out_1867157520530755304[2] = atan2(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), -(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]));
   out_1867157520530755304[3] = dt*state[12] + state[3];
   out_1867157520530755304[4] = dt*state[13] + state[4];
   out_1867157520530755304[5] = dt*state[14] + state[5];
   out_1867157520530755304[6] = state[6];
   out_1867157520530755304[7] = state[7];
   out_1867157520530755304[8] = state[8];
   out_1867157520530755304[9] = state[9];
   out_1867157520530755304[10] = state[10];
   out_1867157520530755304[11] = state[11];
   out_1867157520530755304[12] = state[12];
   out_1867157520530755304[13] = state[13];
   out_1867157520530755304[14] = state[14];
   out_1867157520530755304[15] = state[15];
   out_1867157520530755304[16] = state[16];
   out_1867157520530755304[17] = state[17];
}
void F_fun(double *state, double dt, double *out_6892552213515728852) {
   out_6892552213515728852[0] = ((-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*cos(state[0])*cos(state[1]) - sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*cos(state[0])*cos(state[1]) - sin(dt*state[6])*sin(state[0])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_6892552213515728852[1] = ((-sin(dt*state[6])*sin(dt*state[8]) - sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*cos(state[1]) - (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*sin(state[1]) - sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(state[0]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*sin(state[1]) + (-sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) + sin(dt*state[8])*cos(dt*state[6]))*cos(state[1]) - sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(state[0]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_6892552213515728852[2] = 0;
   out_6892552213515728852[3] = 0;
   out_6892552213515728852[4] = 0;
   out_6892552213515728852[5] = 0;
   out_6892552213515728852[6] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(dt*cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) - dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_6892552213515728852[7] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*sin(dt*state[7])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[6])*sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) - dt*sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[7])*cos(dt*state[6])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[8])*sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]) - dt*sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_6892552213515728852[8] = ((dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((dt*sin(dt*state[6])*sin(dt*state[8]) + dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_6892552213515728852[9] = 0;
   out_6892552213515728852[10] = 0;
   out_6892552213515728852[11] = 0;
   out_6892552213515728852[12] = 0;
   out_6892552213515728852[13] = 0;
   out_6892552213515728852[14] = 0;
   out_6892552213515728852[15] = 0;
   out_6892552213515728852[16] = 0;
   out_6892552213515728852[17] = 0;
   out_6892552213515728852[18] = (-sin(dt*state[7])*sin(state[0])*cos(state[1]) - sin(dt*state[8])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_6892552213515728852[19] = (-sin(dt*state[7])*sin(state[1])*cos(state[0]) + sin(dt*state[8])*sin(state[0])*sin(state[1])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_6892552213515728852[20] = 0;
   out_6892552213515728852[21] = 0;
   out_6892552213515728852[22] = 0;
   out_6892552213515728852[23] = 0;
   out_6892552213515728852[24] = 0;
   out_6892552213515728852[25] = (dt*sin(dt*state[7])*sin(dt*state[8])*sin(state[0])*cos(state[1]) - dt*sin(dt*state[7])*sin(state[1])*cos(dt*state[8]) + dt*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_6892552213515728852[26] = (-dt*sin(dt*state[8])*sin(state[1])*cos(dt*state[7]) - dt*sin(state[0])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_6892552213515728852[27] = 0;
   out_6892552213515728852[28] = 0;
   out_6892552213515728852[29] = 0;
   out_6892552213515728852[30] = 0;
   out_6892552213515728852[31] = 0;
   out_6892552213515728852[32] = 0;
   out_6892552213515728852[33] = 0;
   out_6892552213515728852[34] = 0;
   out_6892552213515728852[35] = 0;
   out_6892552213515728852[36] = ((sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_6892552213515728852[37] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-sin(dt*state[7])*sin(state[2])*cos(state[0])*cos(state[1]) + sin(dt*state[8])*sin(state[0])*sin(state[2])*cos(dt*state[7])*cos(state[1]) - sin(state[1])*sin(state[2])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(-sin(dt*state[7])*cos(state[0])*cos(state[1])*cos(state[2]) + sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1])*cos(state[2]) - sin(state[1])*cos(dt*state[7])*cos(dt*state[8])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_6892552213515728852[38] = ((-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (-sin(state[0])*sin(state[1])*sin(state[2]) - cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_6892552213515728852[39] = 0;
   out_6892552213515728852[40] = 0;
   out_6892552213515728852[41] = 0;
   out_6892552213515728852[42] = 0;
   out_6892552213515728852[43] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(dt*(sin(state[0])*cos(state[2]) - sin(state[1])*sin(state[2])*cos(state[0]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*sin(state[2])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(dt*(-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_6892552213515728852[44] = (dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*sin(state[2])*cos(dt*state[7])*cos(state[1]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + (dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[7])*cos(state[1])*cos(state[2]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_6892552213515728852[45] = 0;
   out_6892552213515728852[46] = 0;
   out_6892552213515728852[47] = 0;
   out_6892552213515728852[48] = 0;
   out_6892552213515728852[49] = 0;
   out_6892552213515728852[50] = 0;
   out_6892552213515728852[51] = 0;
   out_6892552213515728852[52] = 0;
   out_6892552213515728852[53] = 0;
   out_6892552213515728852[54] = 0;
   out_6892552213515728852[55] = 0;
   out_6892552213515728852[56] = 0;
   out_6892552213515728852[57] = 1;
   out_6892552213515728852[58] = 0;
   out_6892552213515728852[59] = 0;
   out_6892552213515728852[60] = 0;
   out_6892552213515728852[61] = 0;
   out_6892552213515728852[62] = 0;
   out_6892552213515728852[63] = 0;
   out_6892552213515728852[64] = 0;
   out_6892552213515728852[65] = 0;
   out_6892552213515728852[66] = dt;
   out_6892552213515728852[67] = 0;
   out_6892552213515728852[68] = 0;
   out_6892552213515728852[69] = 0;
   out_6892552213515728852[70] = 0;
   out_6892552213515728852[71] = 0;
   out_6892552213515728852[72] = 0;
   out_6892552213515728852[73] = 0;
   out_6892552213515728852[74] = 0;
   out_6892552213515728852[75] = 0;
   out_6892552213515728852[76] = 1;
   out_6892552213515728852[77] = 0;
   out_6892552213515728852[78] = 0;
   out_6892552213515728852[79] = 0;
   out_6892552213515728852[80] = 0;
   out_6892552213515728852[81] = 0;
   out_6892552213515728852[82] = 0;
   out_6892552213515728852[83] = 0;
   out_6892552213515728852[84] = 0;
   out_6892552213515728852[85] = dt;
   out_6892552213515728852[86] = 0;
   out_6892552213515728852[87] = 0;
   out_6892552213515728852[88] = 0;
   out_6892552213515728852[89] = 0;
   out_6892552213515728852[90] = 0;
   out_6892552213515728852[91] = 0;
   out_6892552213515728852[92] = 0;
   out_6892552213515728852[93] = 0;
   out_6892552213515728852[94] = 0;
   out_6892552213515728852[95] = 1;
   out_6892552213515728852[96] = 0;
   out_6892552213515728852[97] = 0;
   out_6892552213515728852[98] = 0;
   out_6892552213515728852[99] = 0;
   out_6892552213515728852[100] = 0;
   out_6892552213515728852[101] = 0;
   out_6892552213515728852[102] = 0;
   out_6892552213515728852[103] = 0;
   out_6892552213515728852[104] = dt;
   out_6892552213515728852[105] = 0;
   out_6892552213515728852[106] = 0;
   out_6892552213515728852[107] = 0;
   out_6892552213515728852[108] = 0;
   out_6892552213515728852[109] = 0;
   out_6892552213515728852[110] = 0;
   out_6892552213515728852[111] = 0;
   out_6892552213515728852[112] = 0;
   out_6892552213515728852[113] = 0;
   out_6892552213515728852[114] = 1;
   out_6892552213515728852[115] = 0;
   out_6892552213515728852[116] = 0;
   out_6892552213515728852[117] = 0;
   out_6892552213515728852[118] = 0;
   out_6892552213515728852[119] = 0;
   out_6892552213515728852[120] = 0;
   out_6892552213515728852[121] = 0;
   out_6892552213515728852[122] = 0;
   out_6892552213515728852[123] = 0;
   out_6892552213515728852[124] = 0;
   out_6892552213515728852[125] = 0;
   out_6892552213515728852[126] = 0;
   out_6892552213515728852[127] = 0;
   out_6892552213515728852[128] = 0;
   out_6892552213515728852[129] = 0;
   out_6892552213515728852[130] = 0;
   out_6892552213515728852[131] = 0;
   out_6892552213515728852[132] = 0;
   out_6892552213515728852[133] = 1;
   out_6892552213515728852[134] = 0;
   out_6892552213515728852[135] = 0;
   out_6892552213515728852[136] = 0;
   out_6892552213515728852[137] = 0;
   out_6892552213515728852[138] = 0;
   out_6892552213515728852[139] = 0;
   out_6892552213515728852[140] = 0;
   out_6892552213515728852[141] = 0;
   out_6892552213515728852[142] = 0;
   out_6892552213515728852[143] = 0;
   out_6892552213515728852[144] = 0;
   out_6892552213515728852[145] = 0;
   out_6892552213515728852[146] = 0;
   out_6892552213515728852[147] = 0;
   out_6892552213515728852[148] = 0;
   out_6892552213515728852[149] = 0;
   out_6892552213515728852[150] = 0;
   out_6892552213515728852[151] = 0;
   out_6892552213515728852[152] = 1;
   out_6892552213515728852[153] = 0;
   out_6892552213515728852[154] = 0;
   out_6892552213515728852[155] = 0;
   out_6892552213515728852[156] = 0;
   out_6892552213515728852[157] = 0;
   out_6892552213515728852[158] = 0;
   out_6892552213515728852[159] = 0;
   out_6892552213515728852[160] = 0;
   out_6892552213515728852[161] = 0;
   out_6892552213515728852[162] = 0;
   out_6892552213515728852[163] = 0;
   out_6892552213515728852[164] = 0;
   out_6892552213515728852[165] = 0;
   out_6892552213515728852[166] = 0;
   out_6892552213515728852[167] = 0;
   out_6892552213515728852[168] = 0;
   out_6892552213515728852[169] = 0;
   out_6892552213515728852[170] = 0;
   out_6892552213515728852[171] = 1;
   out_6892552213515728852[172] = 0;
   out_6892552213515728852[173] = 0;
   out_6892552213515728852[174] = 0;
   out_6892552213515728852[175] = 0;
   out_6892552213515728852[176] = 0;
   out_6892552213515728852[177] = 0;
   out_6892552213515728852[178] = 0;
   out_6892552213515728852[179] = 0;
   out_6892552213515728852[180] = 0;
   out_6892552213515728852[181] = 0;
   out_6892552213515728852[182] = 0;
   out_6892552213515728852[183] = 0;
   out_6892552213515728852[184] = 0;
   out_6892552213515728852[185] = 0;
   out_6892552213515728852[186] = 0;
   out_6892552213515728852[187] = 0;
   out_6892552213515728852[188] = 0;
   out_6892552213515728852[189] = 0;
   out_6892552213515728852[190] = 1;
   out_6892552213515728852[191] = 0;
   out_6892552213515728852[192] = 0;
   out_6892552213515728852[193] = 0;
   out_6892552213515728852[194] = 0;
   out_6892552213515728852[195] = 0;
   out_6892552213515728852[196] = 0;
   out_6892552213515728852[197] = 0;
   out_6892552213515728852[198] = 0;
   out_6892552213515728852[199] = 0;
   out_6892552213515728852[200] = 0;
   out_6892552213515728852[201] = 0;
   out_6892552213515728852[202] = 0;
   out_6892552213515728852[203] = 0;
   out_6892552213515728852[204] = 0;
   out_6892552213515728852[205] = 0;
   out_6892552213515728852[206] = 0;
   out_6892552213515728852[207] = 0;
   out_6892552213515728852[208] = 0;
   out_6892552213515728852[209] = 1;
   out_6892552213515728852[210] = 0;
   out_6892552213515728852[211] = 0;
   out_6892552213515728852[212] = 0;
   out_6892552213515728852[213] = 0;
   out_6892552213515728852[214] = 0;
   out_6892552213515728852[215] = 0;
   out_6892552213515728852[216] = 0;
   out_6892552213515728852[217] = 0;
   out_6892552213515728852[218] = 0;
   out_6892552213515728852[219] = 0;
   out_6892552213515728852[220] = 0;
   out_6892552213515728852[221] = 0;
   out_6892552213515728852[222] = 0;
   out_6892552213515728852[223] = 0;
   out_6892552213515728852[224] = 0;
   out_6892552213515728852[225] = 0;
   out_6892552213515728852[226] = 0;
   out_6892552213515728852[227] = 0;
   out_6892552213515728852[228] = 1;
   out_6892552213515728852[229] = 0;
   out_6892552213515728852[230] = 0;
   out_6892552213515728852[231] = 0;
   out_6892552213515728852[232] = 0;
   out_6892552213515728852[233] = 0;
   out_6892552213515728852[234] = 0;
   out_6892552213515728852[235] = 0;
   out_6892552213515728852[236] = 0;
   out_6892552213515728852[237] = 0;
   out_6892552213515728852[238] = 0;
   out_6892552213515728852[239] = 0;
   out_6892552213515728852[240] = 0;
   out_6892552213515728852[241] = 0;
   out_6892552213515728852[242] = 0;
   out_6892552213515728852[243] = 0;
   out_6892552213515728852[244] = 0;
   out_6892552213515728852[245] = 0;
   out_6892552213515728852[246] = 0;
   out_6892552213515728852[247] = 1;
   out_6892552213515728852[248] = 0;
   out_6892552213515728852[249] = 0;
   out_6892552213515728852[250] = 0;
   out_6892552213515728852[251] = 0;
   out_6892552213515728852[252] = 0;
   out_6892552213515728852[253] = 0;
   out_6892552213515728852[254] = 0;
   out_6892552213515728852[255] = 0;
   out_6892552213515728852[256] = 0;
   out_6892552213515728852[257] = 0;
   out_6892552213515728852[258] = 0;
   out_6892552213515728852[259] = 0;
   out_6892552213515728852[260] = 0;
   out_6892552213515728852[261] = 0;
   out_6892552213515728852[262] = 0;
   out_6892552213515728852[263] = 0;
   out_6892552213515728852[264] = 0;
   out_6892552213515728852[265] = 0;
   out_6892552213515728852[266] = 1;
   out_6892552213515728852[267] = 0;
   out_6892552213515728852[268] = 0;
   out_6892552213515728852[269] = 0;
   out_6892552213515728852[270] = 0;
   out_6892552213515728852[271] = 0;
   out_6892552213515728852[272] = 0;
   out_6892552213515728852[273] = 0;
   out_6892552213515728852[274] = 0;
   out_6892552213515728852[275] = 0;
   out_6892552213515728852[276] = 0;
   out_6892552213515728852[277] = 0;
   out_6892552213515728852[278] = 0;
   out_6892552213515728852[279] = 0;
   out_6892552213515728852[280] = 0;
   out_6892552213515728852[281] = 0;
   out_6892552213515728852[282] = 0;
   out_6892552213515728852[283] = 0;
   out_6892552213515728852[284] = 0;
   out_6892552213515728852[285] = 1;
   out_6892552213515728852[286] = 0;
   out_6892552213515728852[287] = 0;
   out_6892552213515728852[288] = 0;
   out_6892552213515728852[289] = 0;
   out_6892552213515728852[290] = 0;
   out_6892552213515728852[291] = 0;
   out_6892552213515728852[292] = 0;
   out_6892552213515728852[293] = 0;
   out_6892552213515728852[294] = 0;
   out_6892552213515728852[295] = 0;
   out_6892552213515728852[296] = 0;
   out_6892552213515728852[297] = 0;
   out_6892552213515728852[298] = 0;
   out_6892552213515728852[299] = 0;
   out_6892552213515728852[300] = 0;
   out_6892552213515728852[301] = 0;
   out_6892552213515728852[302] = 0;
   out_6892552213515728852[303] = 0;
   out_6892552213515728852[304] = 1;
   out_6892552213515728852[305] = 0;
   out_6892552213515728852[306] = 0;
   out_6892552213515728852[307] = 0;
   out_6892552213515728852[308] = 0;
   out_6892552213515728852[309] = 0;
   out_6892552213515728852[310] = 0;
   out_6892552213515728852[311] = 0;
   out_6892552213515728852[312] = 0;
   out_6892552213515728852[313] = 0;
   out_6892552213515728852[314] = 0;
   out_6892552213515728852[315] = 0;
   out_6892552213515728852[316] = 0;
   out_6892552213515728852[317] = 0;
   out_6892552213515728852[318] = 0;
   out_6892552213515728852[319] = 0;
   out_6892552213515728852[320] = 0;
   out_6892552213515728852[321] = 0;
   out_6892552213515728852[322] = 0;
   out_6892552213515728852[323] = 1;
}
void h_4(double *state, double *unused, double *out_2129150644917368432) {
   out_2129150644917368432[0] = state[6] + state[9];
   out_2129150644917368432[1] = state[7] + state[10];
   out_2129150644917368432[2] = state[8] + state[11];
}
void H_4(double *state, double *unused, double *out_5562771828533587759) {
   out_5562771828533587759[0] = 0;
   out_5562771828533587759[1] = 0;
   out_5562771828533587759[2] = 0;
   out_5562771828533587759[3] = 0;
   out_5562771828533587759[4] = 0;
   out_5562771828533587759[5] = 0;
   out_5562771828533587759[6] = 1;
   out_5562771828533587759[7] = 0;
   out_5562771828533587759[8] = 0;
   out_5562771828533587759[9] = 1;
   out_5562771828533587759[10] = 0;
   out_5562771828533587759[11] = 0;
   out_5562771828533587759[12] = 0;
   out_5562771828533587759[13] = 0;
   out_5562771828533587759[14] = 0;
   out_5562771828533587759[15] = 0;
   out_5562771828533587759[16] = 0;
   out_5562771828533587759[17] = 0;
   out_5562771828533587759[18] = 0;
   out_5562771828533587759[19] = 0;
   out_5562771828533587759[20] = 0;
   out_5562771828533587759[21] = 0;
   out_5562771828533587759[22] = 0;
   out_5562771828533587759[23] = 0;
   out_5562771828533587759[24] = 0;
   out_5562771828533587759[25] = 1;
   out_5562771828533587759[26] = 0;
   out_5562771828533587759[27] = 0;
   out_5562771828533587759[28] = 1;
   out_5562771828533587759[29] = 0;
   out_5562771828533587759[30] = 0;
   out_5562771828533587759[31] = 0;
   out_5562771828533587759[32] = 0;
   out_5562771828533587759[33] = 0;
   out_5562771828533587759[34] = 0;
   out_5562771828533587759[35] = 0;
   out_5562771828533587759[36] = 0;
   out_5562771828533587759[37] = 0;
   out_5562771828533587759[38] = 0;
   out_5562771828533587759[39] = 0;
   out_5562771828533587759[40] = 0;
   out_5562771828533587759[41] = 0;
   out_5562771828533587759[42] = 0;
   out_5562771828533587759[43] = 0;
   out_5562771828533587759[44] = 1;
   out_5562771828533587759[45] = 0;
   out_5562771828533587759[46] = 0;
   out_5562771828533587759[47] = 1;
   out_5562771828533587759[48] = 0;
   out_5562771828533587759[49] = 0;
   out_5562771828533587759[50] = 0;
   out_5562771828533587759[51] = 0;
   out_5562771828533587759[52] = 0;
   out_5562771828533587759[53] = 0;
}
void h_10(double *state, double *unused, double *out_6019065604888753173) {
   out_6019065604888753173[0] = 9.8100000000000005*sin(state[1]) - state[4]*state[8] + state[5]*state[7] + state[12] + state[15];
   out_6019065604888753173[1] = -9.8100000000000005*sin(state[0])*cos(state[1]) + state[3]*state[8] - state[5]*state[6] + state[13] + state[16];
   out_6019065604888753173[2] = -9.8100000000000005*cos(state[0])*cos(state[1]) - state[3]*state[7] + state[4]*state[6] + state[14] + state[17];
}
void H_10(double *state, double *unused, double *out_4301787441557957743) {
   out_4301787441557957743[0] = 0;
   out_4301787441557957743[1] = 9.8100000000000005*cos(state[1]);
   out_4301787441557957743[2] = 0;
   out_4301787441557957743[3] = 0;
   out_4301787441557957743[4] = -state[8];
   out_4301787441557957743[5] = state[7];
   out_4301787441557957743[6] = 0;
   out_4301787441557957743[7] = state[5];
   out_4301787441557957743[8] = -state[4];
   out_4301787441557957743[9] = 0;
   out_4301787441557957743[10] = 0;
   out_4301787441557957743[11] = 0;
   out_4301787441557957743[12] = 1;
   out_4301787441557957743[13] = 0;
   out_4301787441557957743[14] = 0;
   out_4301787441557957743[15] = 1;
   out_4301787441557957743[16] = 0;
   out_4301787441557957743[17] = 0;
   out_4301787441557957743[18] = -9.8100000000000005*cos(state[0])*cos(state[1]);
   out_4301787441557957743[19] = 9.8100000000000005*sin(state[0])*sin(state[1]);
   out_4301787441557957743[20] = 0;
   out_4301787441557957743[21] = state[8];
   out_4301787441557957743[22] = 0;
   out_4301787441557957743[23] = -state[6];
   out_4301787441557957743[24] = -state[5];
   out_4301787441557957743[25] = 0;
   out_4301787441557957743[26] = state[3];
   out_4301787441557957743[27] = 0;
   out_4301787441557957743[28] = 0;
   out_4301787441557957743[29] = 0;
   out_4301787441557957743[30] = 0;
   out_4301787441557957743[31] = 1;
   out_4301787441557957743[32] = 0;
   out_4301787441557957743[33] = 0;
   out_4301787441557957743[34] = 1;
   out_4301787441557957743[35] = 0;
   out_4301787441557957743[36] = 9.8100000000000005*sin(state[0])*cos(state[1]);
   out_4301787441557957743[37] = 9.8100000000000005*sin(state[1])*cos(state[0]);
   out_4301787441557957743[38] = 0;
   out_4301787441557957743[39] = -state[7];
   out_4301787441557957743[40] = state[6];
   out_4301787441557957743[41] = 0;
   out_4301787441557957743[42] = state[4];
   out_4301787441557957743[43] = -state[3];
   out_4301787441557957743[44] = 0;
   out_4301787441557957743[45] = 0;
   out_4301787441557957743[46] = 0;
   out_4301787441557957743[47] = 0;
   out_4301787441557957743[48] = 0;
   out_4301787441557957743[49] = 0;
   out_4301787441557957743[50] = 1;
   out_4301787441557957743[51] = 0;
   out_4301787441557957743[52] = 0;
   out_4301787441557957743[53] = 1;
}
void h_13(double *state, double *unused, double *out_8259204310798265769) {
   out_8259204310798265769[0] = state[3];
   out_8259204310798265769[1] = state[4];
   out_8259204310798265769[2] = state[5];
}
void H_13(double *state, double *unused, double *out_2350498003201254958) {
   out_2350498003201254958[0] = 0;
   out_2350498003201254958[1] = 0;
   out_2350498003201254958[2] = 0;
   out_2350498003201254958[3] = 1;
   out_2350498003201254958[4] = 0;
   out_2350498003201254958[5] = 0;
   out_2350498003201254958[6] = 0;
   out_2350498003201254958[7] = 0;
   out_2350498003201254958[8] = 0;
   out_2350498003201254958[9] = 0;
   out_2350498003201254958[10] = 0;
   out_2350498003201254958[11] = 0;
   out_2350498003201254958[12] = 0;
   out_2350498003201254958[13] = 0;
   out_2350498003201254958[14] = 0;
   out_2350498003201254958[15] = 0;
   out_2350498003201254958[16] = 0;
   out_2350498003201254958[17] = 0;
   out_2350498003201254958[18] = 0;
   out_2350498003201254958[19] = 0;
   out_2350498003201254958[20] = 0;
   out_2350498003201254958[21] = 0;
   out_2350498003201254958[22] = 1;
   out_2350498003201254958[23] = 0;
   out_2350498003201254958[24] = 0;
   out_2350498003201254958[25] = 0;
   out_2350498003201254958[26] = 0;
   out_2350498003201254958[27] = 0;
   out_2350498003201254958[28] = 0;
   out_2350498003201254958[29] = 0;
   out_2350498003201254958[30] = 0;
   out_2350498003201254958[31] = 0;
   out_2350498003201254958[32] = 0;
   out_2350498003201254958[33] = 0;
   out_2350498003201254958[34] = 0;
   out_2350498003201254958[35] = 0;
   out_2350498003201254958[36] = 0;
   out_2350498003201254958[37] = 0;
   out_2350498003201254958[38] = 0;
   out_2350498003201254958[39] = 0;
   out_2350498003201254958[40] = 0;
   out_2350498003201254958[41] = 1;
   out_2350498003201254958[42] = 0;
   out_2350498003201254958[43] = 0;
   out_2350498003201254958[44] = 0;
   out_2350498003201254958[45] = 0;
   out_2350498003201254958[46] = 0;
   out_2350498003201254958[47] = 0;
   out_2350498003201254958[48] = 0;
   out_2350498003201254958[49] = 0;
   out_2350498003201254958[50] = 0;
   out_2350498003201254958[51] = 0;
   out_2350498003201254958[52] = 0;
   out_2350498003201254958[53] = 0;
}
void h_14(double *state, double *unused, double *out_6645559502072361184) {
   out_6645559502072361184[0] = state[6];
   out_6645559502072361184[1] = state[7];
   out_6645559502072361184[2] = state[8];
}
void H_14(double *state, double *unused, double *out_1599530972194103230) {
   out_1599530972194103230[0] = 0;
   out_1599530972194103230[1] = 0;
   out_1599530972194103230[2] = 0;
   out_1599530972194103230[3] = 0;
   out_1599530972194103230[4] = 0;
   out_1599530972194103230[5] = 0;
   out_1599530972194103230[6] = 1;
   out_1599530972194103230[7] = 0;
   out_1599530972194103230[8] = 0;
   out_1599530972194103230[9] = 0;
   out_1599530972194103230[10] = 0;
   out_1599530972194103230[11] = 0;
   out_1599530972194103230[12] = 0;
   out_1599530972194103230[13] = 0;
   out_1599530972194103230[14] = 0;
   out_1599530972194103230[15] = 0;
   out_1599530972194103230[16] = 0;
   out_1599530972194103230[17] = 0;
   out_1599530972194103230[18] = 0;
   out_1599530972194103230[19] = 0;
   out_1599530972194103230[20] = 0;
   out_1599530972194103230[21] = 0;
   out_1599530972194103230[22] = 0;
   out_1599530972194103230[23] = 0;
   out_1599530972194103230[24] = 0;
   out_1599530972194103230[25] = 1;
   out_1599530972194103230[26] = 0;
   out_1599530972194103230[27] = 0;
   out_1599530972194103230[28] = 0;
   out_1599530972194103230[29] = 0;
   out_1599530972194103230[30] = 0;
   out_1599530972194103230[31] = 0;
   out_1599530972194103230[32] = 0;
   out_1599530972194103230[33] = 0;
   out_1599530972194103230[34] = 0;
   out_1599530972194103230[35] = 0;
   out_1599530972194103230[36] = 0;
   out_1599530972194103230[37] = 0;
   out_1599530972194103230[38] = 0;
   out_1599530972194103230[39] = 0;
   out_1599530972194103230[40] = 0;
   out_1599530972194103230[41] = 0;
   out_1599530972194103230[42] = 0;
   out_1599530972194103230[43] = 0;
   out_1599530972194103230[44] = 1;
   out_1599530972194103230[45] = 0;
   out_1599530972194103230[46] = 0;
   out_1599530972194103230[47] = 0;
   out_1599530972194103230[48] = 0;
   out_1599530972194103230[49] = 0;
   out_1599530972194103230[50] = 0;
   out_1599530972194103230[51] = 0;
   out_1599530972194103230[52] = 0;
   out_1599530972194103230[53] = 0;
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
void pose_err_fun(double *nom_x, double *delta_x, double *out_7579935208380004027) {
  err_fun(nom_x, delta_x, out_7579935208380004027);
}
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_8631908315377645211) {
  inv_err_fun(nom_x, true_x, out_8631908315377645211);
}
void pose_H_mod_fun(double *state, double *out_285309978218370962) {
  H_mod_fun(state, out_285309978218370962);
}
void pose_f_fun(double *state, double dt, double *out_1867157520530755304) {
  f_fun(state,  dt, out_1867157520530755304);
}
void pose_F_fun(double *state, double dt, double *out_6892552213515728852) {
  F_fun(state,  dt, out_6892552213515728852);
}
void pose_h_4(double *state, double *unused, double *out_2129150644917368432) {
  h_4(state, unused, out_2129150644917368432);
}
void pose_H_4(double *state, double *unused, double *out_5562771828533587759) {
  H_4(state, unused, out_5562771828533587759);
}
void pose_h_10(double *state, double *unused, double *out_6019065604888753173) {
  h_10(state, unused, out_6019065604888753173);
}
void pose_H_10(double *state, double *unused, double *out_4301787441557957743) {
  H_10(state, unused, out_4301787441557957743);
}
void pose_h_13(double *state, double *unused, double *out_8259204310798265769) {
  h_13(state, unused, out_8259204310798265769);
}
void pose_H_13(double *state, double *unused, double *out_2350498003201254958) {
  H_13(state, unused, out_2350498003201254958);
}
void pose_h_14(double *state, double *unused, double *out_6645559502072361184) {
  h_14(state, unused, out_6645559502072361184);
}
void pose_H_14(double *state, double *unused, double *out_1599530972194103230) {
  H_14(state, unused, out_1599530972194103230);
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
