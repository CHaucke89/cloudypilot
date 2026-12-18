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
void err_fun(double *nom_x, double *delta_x, double *out_5453172820625395345) {
   out_5453172820625395345[0] = delta_x[0] + nom_x[0];
   out_5453172820625395345[1] = delta_x[1] + nom_x[1];
   out_5453172820625395345[2] = delta_x[2] + nom_x[2];
   out_5453172820625395345[3] = delta_x[3] + nom_x[3];
   out_5453172820625395345[4] = delta_x[4] + nom_x[4];
   out_5453172820625395345[5] = delta_x[5] + nom_x[5];
   out_5453172820625395345[6] = delta_x[6] + nom_x[6];
   out_5453172820625395345[7] = delta_x[7] + nom_x[7];
   out_5453172820625395345[8] = delta_x[8] + nom_x[8];
   out_5453172820625395345[9] = delta_x[9] + nom_x[9];
   out_5453172820625395345[10] = delta_x[10] + nom_x[10];
   out_5453172820625395345[11] = delta_x[11] + nom_x[11];
   out_5453172820625395345[12] = delta_x[12] + nom_x[12];
   out_5453172820625395345[13] = delta_x[13] + nom_x[13];
   out_5453172820625395345[14] = delta_x[14] + nom_x[14];
   out_5453172820625395345[15] = delta_x[15] + nom_x[15];
   out_5453172820625395345[16] = delta_x[16] + nom_x[16];
   out_5453172820625395345[17] = delta_x[17] + nom_x[17];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_6190771475424776070) {
   out_6190771475424776070[0] = -nom_x[0] + true_x[0];
   out_6190771475424776070[1] = -nom_x[1] + true_x[1];
   out_6190771475424776070[2] = -nom_x[2] + true_x[2];
   out_6190771475424776070[3] = -nom_x[3] + true_x[3];
   out_6190771475424776070[4] = -nom_x[4] + true_x[4];
   out_6190771475424776070[5] = -nom_x[5] + true_x[5];
   out_6190771475424776070[6] = -nom_x[6] + true_x[6];
   out_6190771475424776070[7] = -nom_x[7] + true_x[7];
   out_6190771475424776070[8] = -nom_x[8] + true_x[8];
   out_6190771475424776070[9] = -nom_x[9] + true_x[9];
   out_6190771475424776070[10] = -nom_x[10] + true_x[10];
   out_6190771475424776070[11] = -nom_x[11] + true_x[11];
   out_6190771475424776070[12] = -nom_x[12] + true_x[12];
   out_6190771475424776070[13] = -nom_x[13] + true_x[13];
   out_6190771475424776070[14] = -nom_x[14] + true_x[14];
   out_6190771475424776070[15] = -nom_x[15] + true_x[15];
   out_6190771475424776070[16] = -nom_x[16] + true_x[16];
   out_6190771475424776070[17] = -nom_x[17] + true_x[17];
}
void H_mod_fun(double *state, double *out_8964193614631446960) {
   out_8964193614631446960[0] = 1.0;
   out_8964193614631446960[1] = 0.0;
   out_8964193614631446960[2] = 0.0;
   out_8964193614631446960[3] = 0.0;
   out_8964193614631446960[4] = 0.0;
   out_8964193614631446960[5] = 0.0;
   out_8964193614631446960[6] = 0.0;
   out_8964193614631446960[7] = 0.0;
   out_8964193614631446960[8] = 0.0;
   out_8964193614631446960[9] = 0.0;
   out_8964193614631446960[10] = 0.0;
   out_8964193614631446960[11] = 0.0;
   out_8964193614631446960[12] = 0.0;
   out_8964193614631446960[13] = 0.0;
   out_8964193614631446960[14] = 0.0;
   out_8964193614631446960[15] = 0.0;
   out_8964193614631446960[16] = 0.0;
   out_8964193614631446960[17] = 0.0;
   out_8964193614631446960[18] = 0.0;
   out_8964193614631446960[19] = 1.0;
   out_8964193614631446960[20] = 0.0;
   out_8964193614631446960[21] = 0.0;
   out_8964193614631446960[22] = 0.0;
   out_8964193614631446960[23] = 0.0;
   out_8964193614631446960[24] = 0.0;
   out_8964193614631446960[25] = 0.0;
   out_8964193614631446960[26] = 0.0;
   out_8964193614631446960[27] = 0.0;
   out_8964193614631446960[28] = 0.0;
   out_8964193614631446960[29] = 0.0;
   out_8964193614631446960[30] = 0.0;
   out_8964193614631446960[31] = 0.0;
   out_8964193614631446960[32] = 0.0;
   out_8964193614631446960[33] = 0.0;
   out_8964193614631446960[34] = 0.0;
   out_8964193614631446960[35] = 0.0;
   out_8964193614631446960[36] = 0.0;
   out_8964193614631446960[37] = 0.0;
   out_8964193614631446960[38] = 1.0;
   out_8964193614631446960[39] = 0.0;
   out_8964193614631446960[40] = 0.0;
   out_8964193614631446960[41] = 0.0;
   out_8964193614631446960[42] = 0.0;
   out_8964193614631446960[43] = 0.0;
   out_8964193614631446960[44] = 0.0;
   out_8964193614631446960[45] = 0.0;
   out_8964193614631446960[46] = 0.0;
   out_8964193614631446960[47] = 0.0;
   out_8964193614631446960[48] = 0.0;
   out_8964193614631446960[49] = 0.0;
   out_8964193614631446960[50] = 0.0;
   out_8964193614631446960[51] = 0.0;
   out_8964193614631446960[52] = 0.0;
   out_8964193614631446960[53] = 0.0;
   out_8964193614631446960[54] = 0.0;
   out_8964193614631446960[55] = 0.0;
   out_8964193614631446960[56] = 0.0;
   out_8964193614631446960[57] = 1.0;
   out_8964193614631446960[58] = 0.0;
   out_8964193614631446960[59] = 0.0;
   out_8964193614631446960[60] = 0.0;
   out_8964193614631446960[61] = 0.0;
   out_8964193614631446960[62] = 0.0;
   out_8964193614631446960[63] = 0.0;
   out_8964193614631446960[64] = 0.0;
   out_8964193614631446960[65] = 0.0;
   out_8964193614631446960[66] = 0.0;
   out_8964193614631446960[67] = 0.0;
   out_8964193614631446960[68] = 0.0;
   out_8964193614631446960[69] = 0.0;
   out_8964193614631446960[70] = 0.0;
   out_8964193614631446960[71] = 0.0;
   out_8964193614631446960[72] = 0.0;
   out_8964193614631446960[73] = 0.0;
   out_8964193614631446960[74] = 0.0;
   out_8964193614631446960[75] = 0.0;
   out_8964193614631446960[76] = 1.0;
   out_8964193614631446960[77] = 0.0;
   out_8964193614631446960[78] = 0.0;
   out_8964193614631446960[79] = 0.0;
   out_8964193614631446960[80] = 0.0;
   out_8964193614631446960[81] = 0.0;
   out_8964193614631446960[82] = 0.0;
   out_8964193614631446960[83] = 0.0;
   out_8964193614631446960[84] = 0.0;
   out_8964193614631446960[85] = 0.0;
   out_8964193614631446960[86] = 0.0;
   out_8964193614631446960[87] = 0.0;
   out_8964193614631446960[88] = 0.0;
   out_8964193614631446960[89] = 0.0;
   out_8964193614631446960[90] = 0.0;
   out_8964193614631446960[91] = 0.0;
   out_8964193614631446960[92] = 0.0;
   out_8964193614631446960[93] = 0.0;
   out_8964193614631446960[94] = 0.0;
   out_8964193614631446960[95] = 1.0;
   out_8964193614631446960[96] = 0.0;
   out_8964193614631446960[97] = 0.0;
   out_8964193614631446960[98] = 0.0;
   out_8964193614631446960[99] = 0.0;
   out_8964193614631446960[100] = 0.0;
   out_8964193614631446960[101] = 0.0;
   out_8964193614631446960[102] = 0.0;
   out_8964193614631446960[103] = 0.0;
   out_8964193614631446960[104] = 0.0;
   out_8964193614631446960[105] = 0.0;
   out_8964193614631446960[106] = 0.0;
   out_8964193614631446960[107] = 0.0;
   out_8964193614631446960[108] = 0.0;
   out_8964193614631446960[109] = 0.0;
   out_8964193614631446960[110] = 0.0;
   out_8964193614631446960[111] = 0.0;
   out_8964193614631446960[112] = 0.0;
   out_8964193614631446960[113] = 0.0;
   out_8964193614631446960[114] = 1.0;
   out_8964193614631446960[115] = 0.0;
   out_8964193614631446960[116] = 0.0;
   out_8964193614631446960[117] = 0.0;
   out_8964193614631446960[118] = 0.0;
   out_8964193614631446960[119] = 0.0;
   out_8964193614631446960[120] = 0.0;
   out_8964193614631446960[121] = 0.0;
   out_8964193614631446960[122] = 0.0;
   out_8964193614631446960[123] = 0.0;
   out_8964193614631446960[124] = 0.0;
   out_8964193614631446960[125] = 0.0;
   out_8964193614631446960[126] = 0.0;
   out_8964193614631446960[127] = 0.0;
   out_8964193614631446960[128] = 0.0;
   out_8964193614631446960[129] = 0.0;
   out_8964193614631446960[130] = 0.0;
   out_8964193614631446960[131] = 0.0;
   out_8964193614631446960[132] = 0.0;
   out_8964193614631446960[133] = 1.0;
   out_8964193614631446960[134] = 0.0;
   out_8964193614631446960[135] = 0.0;
   out_8964193614631446960[136] = 0.0;
   out_8964193614631446960[137] = 0.0;
   out_8964193614631446960[138] = 0.0;
   out_8964193614631446960[139] = 0.0;
   out_8964193614631446960[140] = 0.0;
   out_8964193614631446960[141] = 0.0;
   out_8964193614631446960[142] = 0.0;
   out_8964193614631446960[143] = 0.0;
   out_8964193614631446960[144] = 0.0;
   out_8964193614631446960[145] = 0.0;
   out_8964193614631446960[146] = 0.0;
   out_8964193614631446960[147] = 0.0;
   out_8964193614631446960[148] = 0.0;
   out_8964193614631446960[149] = 0.0;
   out_8964193614631446960[150] = 0.0;
   out_8964193614631446960[151] = 0.0;
   out_8964193614631446960[152] = 1.0;
   out_8964193614631446960[153] = 0.0;
   out_8964193614631446960[154] = 0.0;
   out_8964193614631446960[155] = 0.0;
   out_8964193614631446960[156] = 0.0;
   out_8964193614631446960[157] = 0.0;
   out_8964193614631446960[158] = 0.0;
   out_8964193614631446960[159] = 0.0;
   out_8964193614631446960[160] = 0.0;
   out_8964193614631446960[161] = 0.0;
   out_8964193614631446960[162] = 0.0;
   out_8964193614631446960[163] = 0.0;
   out_8964193614631446960[164] = 0.0;
   out_8964193614631446960[165] = 0.0;
   out_8964193614631446960[166] = 0.0;
   out_8964193614631446960[167] = 0.0;
   out_8964193614631446960[168] = 0.0;
   out_8964193614631446960[169] = 0.0;
   out_8964193614631446960[170] = 0.0;
   out_8964193614631446960[171] = 1.0;
   out_8964193614631446960[172] = 0.0;
   out_8964193614631446960[173] = 0.0;
   out_8964193614631446960[174] = 0.0;
   out_8964193614631446960[175] = 0.0;
   out_8964193614631446960[176] = 0.0;
   out_8964193614631446960[177] = 0.0;
   out_8964193614631446960[178] = 0.0;
   out_8964193614631446960[179] = 0.0;
   out_8964193614631446960[180] = 0.0;
   out_8964193614631446960[181] = 0.0;
   out_8964193614631446960[182] = 0.0;
   out_8964193614631446960[183] = 0.0;
   out_8964193614631446960[184] = 0.0;
   out_8964193614631446960[185] = 0.0;
   out_8964193614631446960[186] = 0.0;
   out_8964193614631446960[187] = 0.0;
   out_8964193614631446960[188] = 0.0;
   out_8964193614631446960[189] = 0.0;
   out_8964193614631446960[190] = 1.0;
   out_8964193614631446960[191] = 0.0;
   out_8964193614631446960[192] = 0.0;
   out_8964193614631446960[193] = 0.0;
   out_8964193614631446960[194] = 0.0;
   out_8964193614631446960[195] = 0.0;
   out_8964193614631446960[196] = 0.0;
   out_8964193614631446960[197] = 0.0;
   out_8964193614631446960[198] = 0.0;
   out_8964193614631446960[199] = 0.0;
   out_8964193614631446960[200] = 0.0;
   out_8964193614631446960[201] = 0.0;
   out_8964193614631446960[202] = 0.0;
   out_8964193614631446960[203] = 0.0;
   out_8964193614631446960[204] = 0.0;
   out_8964193614631446960[205] = 0.0;
   out_8964193614631446960[206] = 0.0;
   out_8964193614631446960[207] = 0.0;
   out_8964193614631446960[208] = 0.0;
   out_8964193614631446960[209] = 1.0;
   out_8964193614631446960[210] = 0.0;
   out_8964193614631446960[211] = 0.0;
   out_8964193614631446960[212] = 0.0;
   out_8964193614631446960[213] = 0.0;
   out_8964193614631446960[214] = 0.0;
   out_8964193614631446960[215] = 0.0;
   out_8964193614631446960[216] = 0.0;
   out_8964193614631446960[217] = 0.0;
   out_8964193614631446960[218] = 0.0;
   out_8964193614631446960[219] = 0.0;
   out_8964193614631446960[220] = 0.0;
   out_8964193614631446960[221] = 0.0;
   out_8964193614631446960[222] = 0.0;
   out_8964193614631446960[223] = 0.0;
   out_8964193614631446960[224] = 0.0;
   out_8964193614631446960[225] = 0.0;
   out_8964193614631446960[226] = 0.0;
   out_8964193614631446960[227] = 0.0;
   out_8964193614631446960[228] = 1.0;
   out_8964193614631446960[229] = 0.0;
   out_8964193614631446960[230] = 0.0;
   out_8964193614631446960[231] = 0.0;
   out_8964193614631446960[232] = 0.0;
   out_8964193614631446960[233] = 0.0;
   out_8964193614631446960[234] = 0.0;
   out_8964193614631446960[235] = 0.0;
   out_8964193614631446960[236] = 0.0;
   out_8964193614631446960[237] = 0.0;
   out_8964193614631446960[238] = 0.0;
   out_8964193614631446960[239] = 0.0;
   out_8964193614631446960[240] = 0.0;
   out_8964193614631446960[241] = 0.0;
   out_8964193614631446960[242] = 0.0;
   out_8964193614631446960[243] = 0.0;
   out_8964193614631446960[244] = 0.0;
   out_8964193614631446960[245] = 0.0;
   out_8964193614631446960[246] = 0.0;
   out_8964193614631446960[247] = 1.0;
   out_8964193614631446960[248] = 0.0;
   out_8964193614631446960[249] = 0.0;
   out_8964193614631446960[250] = 0.0;
   out_8964193614631446960[251] = 0.0;
   out_8964193614631446960[252] = 0.0;
   out_8964193614631446960[253] = 0.0;
   out_8964193614631446960[254] = 0.0;
   out_8964193614631446960[255] = 0.0;
   out_8964193614631446960[256] = 0.0;
   out_8964193614631446960[257] = 0.0;
   out_8964193614631446960[258] = 0.0;
   out_8964193614631446960[259] = 0.0;
   out_8964193614631446960[260] = 0.0;
   out_8964193614631446960[261] = 0.0;
   out_8964193614631446960[262] = 0.0;
   out_8964193614631446960[263] = 0.0;
   out_8964193614631446960[264] = 0.0;
   out_8964193614631446960[265] = 0.0;
   out_8964193614631446960[266] = 1.0;
   out_8964193614631446960[267] = 0.0;
   out_8964193614631446960[268] = 0.0;
   out_8964193614631446960[269] = 0.0;
   out_8964193614631446960[270] = 0.0;
   out_8964193614631446960[271] = 0.0;
   out_8964193614631446960[272] = 0.0;
   out_8964193614631446960[273] = 0.0;
   out_8964193614631446960[274] = 0.0;
   out_8964193614631446960[275] = 0.0;
   out_8964193614631446960[276] = 0.0;
   out_8964193614631446960[277] = 0.0;
   out_8964193614631446960[278] = 0.0;
   out_8964193614631446960[279] = 0.0;
   out_8964193614631446960[280] = 0.0;
   out_8964193614631446960[281] = 0.0;
   out_8964193614631446960[282] = 0.0;
   out_8964193614631446960[283] = 0.0;
   out_8964193614631446960[284] = 0.0;
   out_8964193614631446960[285] = 1.0;
   out_8964193614631446960[286] = 0.0;
   out_8964193614631446960[287] = 0.0;
   out_8964193614631446960[288] = 0.0;
   out_8964193614631446960[289] = 0.0;
   out_8964193614631446960[290] = 0.0;
   out_8964193614631446960[291] = 0.0;
   out_8964193614631446960[292] = 0.0;
   out_8964193614631446960[293] = 0.0;
   out_8964193614631446960[294] = 0.0;
   out_8964193614631446960[295] = 0.0;
   out_8964193614631446960[296] = 0.0;
   out_8964193614631446960[297] = 0.0;
   out_8964193614631446960[298] = 0.0;
   out_8964193614631446960[299] = 0.0;
   out_8964193614631446960[300] = 0.0;
   out_8964193614631446960[301] = 0.0;
   out_8964193614631446960[302] = 0.0;
   out_8964193614631446960[303] = 0.0;
   out_8964193614631446960[304] = 1.0;
   out_8964193614631446960[305] = 0.0;
   out_8964193614631446960[306] = 0.0;
   out_8964193614631446960[307] = 0.0;
   out_8964193614631446960[308] = 0.0;
   out_8964193614631446960[309] = 0.0;
   out_8964193614631446960[310] = 0.0;
   out_8964193614631446960[311] = 0.0;
   out_8964193614631446960[312] = 0.0;
   out_8964193614631446960[313] = 0.0;
   out_8964193614631446960[314] = 0.0;
   out_8964193614631446960[315] = 0.0;
   out_8964193614631446960[316] = 0.0;
   out_8964193614631446960[317] = 0.0;
   out_8964193614631446960[318] = 0.0;
   out_8964193614631446960[319] = 0.0;
   out_8964193614631446960[320] = 0.0;
   out_8964193614631446960[321] = 0.0;
   out_8964193614631446960[322] = 0.0;
   out_8964193614631446960[323] = 1.0;
}
void f_fun(double *state, double dt, double *out_921221235965803892) {
   out_921221235965803892[0] = atan2((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), -(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]));
   out_921221235965803892[1] = asin(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]));
   out_921221235965803892[2] = atan2(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), -(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]));
   out_921221235965803892[3] = dt*state[12] + state[3];
   out_921221235965803892[4] = dt*state[13] + state[4];
   out_921221235965803892[5] = dt*state[14] + state[5];
   out_921221235965803892[6] = state[6];
   out_921221235965803892[7] = state[7];
   out_921221235965803892[8] = state[8];
   out_921221235965803892[9] = state[9];
   out_921221235965803892[10] = state[10];
   out_921221235965803892[11] = state[11];
   out_921221235965803892[12] = state[12];
   out_921221235965803892[13] = state[13];
   out_921221235965803892[14] = state[14];
   out_921221235965803892[15] = state[15];
   out_921221235965803892[16] = state[16];
   out_921221235965803892[17] = state[17];
}
void F_fun(double *state, double dt, double *out_1703923808686855256) {
   out_1703923808686855256[0] = ((-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*cos(state[0])*cos(state[1]) - sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*cos(state[0])*cos(state[1]) - sin(dt*state[6])*sin(state[0])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_1703923808686855256[1] = ((-sin(dt*state[6])*sin(dt*state[8]) - sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*cos(state[1]) - (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*sin(state[1]) - sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(state[0]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*sin(state[1]) + (-sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) + sin(dt*state[8])*cos(dt*state[6]))*cos(state[1]) - sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(state[0]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_1703923808686855256[2] = 0;
   out_1703923808686855256[3] = 0;
   out_1703923808686855256[4] = 0;
   out_1703923808686855256[5] = 0;
   out_1703923808686855256[6] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(dt*cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) - dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_1703923808686855256[7] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*sin(dt*state[7])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[6])*sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) - dt*sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[7])*cos(dt*state[6])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[8])*sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]) - dt*sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_1703923808686855256[8] = ((dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((dt*sin(dt*state[6])*sin(dt*state[8]) + dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_1703923808686855256[9] = 0;
   out_1703923808686855256[10] = 0;
   out_1703923808686855256[11] = 0;
   out_1703923808686855256[12] = 0;
   out_1703923808686855256[13] = 0;
   out_1703923808686855256[14] = 0;
   out_1703923808686855256[15] = 0;
   out_1703923808686855256[16] = 0;
   out_1703923808686855256[17] = 0;
   out_1703923808686855256[18] = (-sin(dt*state[7])*sin(state[0])*cos(state[1]) - sin(dt*state[8])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_1703923808686855256[19] = (-sin(dt*state[7])*sin(state[1])*cos(state[0]) + sin(dt*state[8])*sin(state[0])*sin(state[1])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_1703923808686855256[20] = 0;
   out_1703923808686855256[21] = 0;
   out_1703923808686855256[22] = 0;
   out_1703923808686855256[23] = 0;
   out_1703923808686855256[24] = 0;
   out_1703923808686855256[25] = (dt*sin(dt*state[7])*sin(dt*state[8])*sin(state[0])*cos(state[1]) - dt*sin(dt*state[7])*sin(state[1])*cos(dt*state[8]) + dt*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_1703923808686855256[26] = (-dt*sin(dt*state[8])*sin(state[1])*cos(dt*state[7]) - dt*sin(state[0])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_1703923808686855256[27] = 0;
   out_1703923808686855256[28] = 0;
   out_1703923808686855256[29] = 0;
   out_1703923808686855256[30] = 0;
   out_1703923808686855256[31] = 0;
   out_1703923808686855256[32] = 0;
   out_1703923808686855256[33] = 0;
   out_1703923808686855256[34] = 0;
   out_1703923808686855256[35] = 0;
   out_1703923808686855256[36] = ((sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_1703923808686855256[37] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-sin(dt*state[7])*sin(state[2])*cos(state[0])*cos(state[1]) + sin(dt*state[8])*sin(state[0])*sin(state[2])*cos(dt*state[7])*cos(state[1]) - sin(state[1])*sin(state[2])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(-sin(dt*state[7])*cos(state[0])*cos(state[1])*cos(state[2]) + sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1])*cos(state[2]) - sin(state[1])*cos(dt*state[7])*cos(dt*state[8])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_1703923808686855256[38] = ((-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (-sin(state[0])*sin(state[1])*sin(state[2]) - cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_1703923808686855256[39] = 0;
   out_1703923808686855256[40] = 0;
   out_1703923808686855256[41] = 0;
   out_1703923808686855256[42] = 0;
   out_1703923808686855256[43] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(dt*(sin(state[0])*cos(state[2]) - sin(state[1])*sin(state[2])*cos(state[0]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*sin(state[2])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(dt*(-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_1703923808686855256[44] = (dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*sin(state[2])*cos(dt*state[7])*cos(state[1]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + (dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[7])*cos(state[1])*cos(state[2]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_1703923808686855256[45] = 0;
   out_1703923808686855256[46] = 0;
   out_1703923808686855256[47] = 0;
   out_1703923808686855256[48] = 0;
   out_1703923808686855256[49] = 0;
   out_1703923808686855256[50] = 0;
   out_1703923808686855256[51] = 0;
   out_1703923808686855256[52] = 0;
   out_1703923808686855256[53] = 0;
   out_1703923808686855256[54] = 0;
   out_1703923808686855256[55] = 0;
   out_1703923808686855256[56] = 0;
   out_1703923808686855256[57] = 1;
   out_1703923808686855256[58] = 0;
   out_1703923808686855256[59] = 0;
   out_1703923808686855256[60] = 0;
   out_1703923808686855256[61] = 0;
   out_1703923808686855256[62] = 0;
   out_1703923808686855256[63] = 0;
   out_1703923808686855256[64] = 0;
   out_1703923808686855256[65] = 0;
   out_1703923808686855256[66] = dt;
   out_1703923808686855256[67] = 0;
   out_1703923808686855256[68] = 0;
   out_1703923808686855256[69] = 0;
   out_1703923808686855256[70] = 0;
   out_1703923808686855256[71] = 0;
   out_1703923808686855256[72] = 0;
   out_1703923808686855256[73] = 0;
   out_1703923808686855256[74] = 0;
   out_1703923808686855256[75] = 0;
   out_1703923808686855256[76] = 1;
   out_1703923808686855256[77] = 0;
   out_1703923808686855256[78] = 0;
   out_1703923808686855256[79] = 0;
   out_1703923808686855256[80] = 0;
   out_1703923808686855256[81] = 0;
   out_1703923808686855256[82] = 0;
   out_1703923808686855256[83] = 0;
   out_1703923808686855256[84] = 0;
   out_1703923808686855256[85] = dt;
   out_1703923808686855256[86] = 0;
   out_1703923808686855256[87] = 0;
   out_1703923808686855256[88] = 0;
   out_1703923808686855256[89] = 0;
   out_1703923808686855256[90] = 0;
   out_1703923808686855256[91] = 0;
   out_1703923808686855256[92] = 0;
   out_1703923808686855256[93] = 0;
   out_1703923808686855256[94] = 0;
   out_1703923808686855256[95] = 1;
   out_1703923808686855256[96] = 0;
   out_1703923808686855256[97] = 0;
   out_1703923808686855256[98] = 0;
   out_1703923808686855256[99] = 0;
   out_1703923808686855256[100] = 0;
   out_1703923808686855256[101] = 0;
   out_1703923808686855256[102] = 0;
   out_1703923808686855256[103] = 0;
   out_1703923808686855256[104] = dt;
   out_1703923808686855256[105] = 0;
   out_1703923808686855256[106] = 0;
   out_1703923808686855256[107] = 0;
   out_1703923808686855256[108] = 0;
   out_1703923808686855256[109] = 0;
   out_1703923808686855256[110] = 0;
   out_1703923808686855256[111] = 0;
   out_1703923808686855256[112] = 0;
   out_1703923808686855256[113] = 0;
   out_1703923808686855256[114] = 1;
   out_1703923808686855256[115] = 0;
   out_1703923808686855256[116] = 0;
   out_1703923808686855256[117] = 0;
   out_1703923808686855256[118] = 0;
   out_1703923808686855256[119] = 0;
   out_1703923808686855256[120] = 0;
   out_1703923808686855256[121] = 0;
   out_1703923808686855256[122] = 0;
   out_1703923808686855256[123] = 0;
   out_1703923808686855256[124] = 0;
   out_1703923808686855256[125] = 0;
   out_1703923808686855256[126] = 0;
   out_1703923808686855256[127] = 0;
   out_1703923808686855256[128] = 0;
   out_1703923808686855256[129] = 0;
   out_1703923808686855256[130] = 0;
   out_1703923808686855256[131] = 0;
   out_1703923808686855256[132] = 0;
   out_1703923808686855256[133] = 1;
   out_1703923808686855256[134] = 0;
   out_1703923808686855256[135] = 0;
   out_1703923808686855256[136] = 0;
   out_1703923808686855256[137] = 0;
   out_1703923808686855256[138] = 0;
   out_1703923808686855256[139] = 0;
   out_1703923808686855256[140] = 0;
   out_1703923808686855256[141] = 0;
   out_1703923808686855256[142] = 0;
   out_1703923808686855256[143] = 0;
   out_1703923808686855256[144] = 0;
   out_1703923808686855256[145] = 0;
   out_1703923808686855256[146] = 0;
   out_1703923808686855256[147] = 0;
   out_1703923808686855256[148] = 0;
   out_1703923808686855256[149] = 0;
   out_1703923808686855256[150] = 0;
   out_1703923808686855256[151] = 0;
   out_1703923808686855256[152] = 1;
   out_1703923808686855256[153] = 0;
   out_1703923808686855256[154] = 0;
   out_1703923808686855256[155] = 0;
   out_1703923808686855256[156] = 0;
   out_1703923808686855256[157] = 0;
   out_1703923808686855256[158] = 0;
   out_1703923808686855256[159] = 0;
   out_1703923808686855256[160] = 0;
   out_1703923808686855256[161] = 0;
   out_1703923808686855256[162] = 0;
   out_1703923808686855256[163] = 0;
   out_1703923808686855256[164] = 0;
   out_1703923808686855256[165] = 0;
   out_1703923808686855256[166] = 0;
   out_1703923808686855256[167] = 0;
   out_1703923808686855256[168] = 0;
   out_1703923808686855256[169] = 0;
   out_1703923808686855256[170] = 0;
   out_1703923808686855256[171] = 1;
   out_1703923808686855256[172] = 0;
   out_1703923808686855256[173] = 0;
   out_1703923808686855256[174] = 0;
   out_1703923808686855256[175] = 0;
   out_1703923808686855256[176] = 0;
   out_1703923808686855256[177] = 0;
   out_1703923808686855256[178] = 0;
   out_1703923808686855256[179] = 0;
   out_1703923808686855256[180] = 0;
   out_1703923808686855256[181] = 0;
   out_1703923808686855256[182] = 0;
   out_1703923808686855256[183] = 0;
   out_1703923808686855256[184] = 0;
   out_1703923808686855256[185] = 0;
   out_1703923808686855256[186] = 0;
   out_1703923808686855256[187] = 0;
   out_1703923808686855256[188] = 0;
   out_1703923808686855256[189] = 0;
   out_1703923808686855256[190] = 1;
   out_1703923808686855256[191] = 0;
   out_1703923808686855256[192] = 0;
   out_1703923808686855256[193] = 0;
   out_1703923808686855256[194] = 0;
   out_1703923808686855256[195] = 0;
   out_1703923808686855256[196] = 0;
   out_1703923808686855256[197] = 0;
   out_1703923808686855256[198] = 0;
   out_1703923808686855256[199] = 0;
   out_1703923808686855256[200] = 0;
   out_1703923808686855256[201] = 0;
   out_1703923808686855256[202] = 0;
   out_1703923808686855256[203] = 0;
   out_1703923808686855256[204] = 0;
   out_1703923808686855256[205] = 0;
   out_1703923808686855256[206] = 0;
   out_1703923808686855256[207] = 0;
   out_1703923808686855256[208] = 0;
   out_1703923808686855256[209] = 1;
   out_1703923808686855256[210] = 0;
   out_1703923808686855256[211] = 0;
   out_1703923808686855256[212] = 0;
   out_1703923808686855256[213] = 0;
   out_1703923808686855256[214] = 0;
   out_1703923808686855256[215] = 0;
   out_1703923808686855256[216] = 0;
   out_1703923808686855256[217] = 0;
   out_1703923808686855256[218] = 0;
   out_1703923808686855256[219] = 0;
   out_1703923808686855256[220] = 0;
   out_1703923808686855256[221] = 0;
   out_1703923808686855256[222] = 0;
   out_1703923808686855256[223] = 0;
   out_1703923808686855256[224] = 0;
   out_1703923808686855256[225] = 0;
   out_1703923808686855256[226] = 0;
   out_1703923808686855256[227] = 0;
   out_1703923808686855256[228] = 1;
   out_1703923808686855256[229] = 0;
   out_1703923808686855256[230] = 0;
   out_1703923808686855256[231] = 0;
   out_1703923808686855256[232] = 0;
   out_1703923808686855256[233] = 0;
   out_1703923808686855256[234] = 0;
   out_1703923808686855256[235] = 0;
   out_1703923808686855256[236] = 0;
   out_1703923808686855256[237] = 0;
   out_1703923808686855256[238] = 0;
   out_1703923808686855256[239] = 0;
   out_1703923808686855256[240] = 0;
   out_1703923808686855256[241] = 0;
   out_1703923808686855256[242] = 0;
   out_1703923808686855256[243] = 0;
   out_1703923808686855256[244] = 0;
   out_1703923808686855256[245] = 0;
   out_1703923808686855256[246] = 0;
   out_1703923808686855256[247] = 1;
   out_1703923808686855256[248] = 0;
   out_1703923808686855256[249] = 0;
   out_1703923808686855256[250] = 0;
   out_1703923808686855256[251] = 0;
   out_1703923808686855256[252] = 0;
   out_1703923808686855256[253] = 0;
   out_1703923808686855256[254] = 0;
   out_1703923808686855256[255] = 0;
   out_1703923808686855256[256] = 0;
   out_1703923808686855256[257] = 0;
   out_1703923808686855256[258] = 0;
   out_1703923808686855256[259] = 0;
   out_1703923808686855256[260] = 0;
   out_1703923808686855256[261] = 0;
   out_1703923808686855256[262] = 0;
   out_1703923808686855256[263] = 0;
   out_1703923808686855256[264] = 0;
   out_1703923808686855256[265] = 0;
   out_1703923808686855256[266] = 1;
   out_1703923808686855256[267] = 0;
   out_1703923808686855256[268] = 0;
   out_1703923808686855256[269] = 0;
   out_1703923808686855256[270] = 0;
   out_1703923808686855256[271] = 0;
   out_1703923808686855256[272] = 0;
   out_1703923808686855256[273] = 0;
   out_1703923808686855256[274] = 0;
   out_1703923808686855256[275] = 0;
   out_1703923808686855256[276] = 0;
   out_1703923808686855256[277] = 0;
   out_1703923808686855256[278] = 0;
   out_1703923808686855256[279] = 0;
   out_1703923808686855256[280] = 0;
   out_1703923808686855256[281] = 0;
   out_1703923808686855256[282] = 0;
   out_1703923808686855256[283] = 0;
   out_1703923808686855256[284] = 0;
   out_1703923808686855256[285] = 1;
   out_1703923808686855256[286] = 0;
   out_1703923808686855256[287] = 0;
   out_1703923808686855256[288] = 0;
   out_1703923808686855256[289] = 0;
   out_1703923808686855256[290] = 0;
   out_1703923808686855256[291] = 0;
   out_1703923808686855256[292] = 0;
   out_1703923808686855256[293] = 0;
   out_1703923808686855256[294] = 0;
   out_1703923808686855256[295] = 0;
   out_1703923808686855256[296] = 0;
   out_1703923808686855256[297] = 0;
   out_1703923808686855256[298] = 0;
   out_1703923808686855256[299] = 0;
   out_1703923808686855256[300] = 0;
   out_1703923808686855256[301] = 0;
   out_1703923808686855256[302] = 0;
   out_1703923808686855256[303] = 0;
   out_1703923808686855256[304] = 1;
   out_1703923808686855256[305] = 0;
   out_1703923808686855256[306] = 0;
   out_1703923808686855256[307] = 0;
   out_1703923808686855256[308] = 0;
   out_1703923808686855256[309] = 0;
   out_1703923808686855256[310] = 0;
   out_1703923808686855256[311] = 0;
   out_1703923808686855256[312] = 0;
   out_1703923808686855256[313] = 0;
   out_1703923808686855256[314] = 0;
   out_1703923808686855256[315] = 0;
   out_1703923808686855256[316] = 0;
   out_1703923808686855256[317] = 0;
   out_1703923808686855256[318] = 0;
   out_1703923808686855256[319] = 0;
   out_1703923808686855256[320] = 0;
   out_1703923808686855256[321] = 0;
   out_1703923808686855256[322] = 0;
   out_1703923808686855256[323] = 1;
}
void h_4(double *state, double *unused, double *out_1002946219587072965) {
   out_1002946219587072965[0] = state[6] + state[9];
   out_1002946219587072965[1] = state[7] + state[10];
   out_1002946219587072965[2] = state[8] + state[11];
}
void H_4(double *state, double *unused, double *out_3860168589964084814) {
   out_3860168589964084814[0] = 0;
   out_3860168589964084814[1] = 0;
   out_3860168589964084814[2] = 0;
   out_3860168589964084814[3] = 0;
   out_3860168589964084814[4] = 0;
   out_3860168589964084814[5] = 0;
   out_3860168589964084814[6] = 1;
   out_3860168589964084814[7] = 0;
   out_3860168589964084814[8] = 0;
   out_3860168589964084814[9] = 1;
   out_3860168589964084814[10] = 0;
   out_3860168589964084814[11] = 0;
   out_3860168589964084814[12] = 0;
   out_3860168589964084814[13] = 0;
   out_3860168589964084814[14] = 0;
   out_3860168589964084814[15] = 0;
   out_3860168589964084814[16] = 0;
   out_3860168589964084814[17] = 0;
   out_3860168589964084814[18] = 0;
   out_3860168589964084814[19] = 0;
   out_3860168589964084814[20] = 0;
   out_3860168589964084814[21] = 0;
   out_3860168589964084814[22] = 0;
   out_3860168589964084814[23] = 0;
   out_3860168589964084814[24] = 0;
   out_3860168589964084814[25] = 1;
   out_3860168589964084814[26] = 0;
   out_3860168589964084814[27] = 0;
   out_3860168589964084814[28] = 1;
   out_3860168589964084814[29] = 0;
   out_3860168589964084814[30] = 0;
   out_3860168589964084814[31] = 0;
   out_3860168589964084814[32] = 0;
   out_3860168589964084814[33] = 0;
   out_3860168589964084814[34] = 0;
   out_3860168589964084814[35] = 0;
   out_3860168589964084814[36] = 0;
   out_3860168589964084814[37] = 0;
   out_3860168589964084814[38] = 0;
   out_3860168589964084814[39] = 0;
   out_3860168589964084814[40] = 0;
   out_3860168589964084814[41] = 0;
   out_3860168589964084814[42] = 0;
   out_3860168589964084814[43] = 0;
   out_3860168589964084814[44] = 1;
   out_3860168589964084814[45] = 0;
   out_3860168589964084814[46] = 0;
   out_3860168589964084814[47] = 1;
   out_3860168589964084814[48] = 0;
   out_3860168589964084814[49] = 0;
   out_3860168589964084814[50] = 0;
   out_3860168589964084814[51] = 0;
   out_3860168589964084814[52] = 0;
   out_3860168589964084814[53] = 0;
}
void h_10(double *state, double *unused, double *out_602936159498375931) {
   out_602936159498375931[0] = 9.8100000000000005*sin(state[1]) - state[4]*state[8] + state[5]*state[7] + state[12] + state[15];
   out_602936159498375931[1] = -9.8100000000000005*sin(state[0])*cos(state[1]) + state[3]*state[8] - state[5]*state[6] + state[13] + state[16];
   out_602936159498375931[2] = -9.8100000000000005*cos(state[0])*cos(state[1]) - state[3]*state[7] + state[4]*state[6] + state[14] + state[17];
}
void H_10(double *state, double *unused, double *out_3074975571173191715) {
   out_3074975571173191715[0] = 0;
   out_3074975571173191715[1] = 9.8100000000000005*cos(state[1]);
   out_3074975571173191715[2] = 0;
   out_3074975571173191715[3] = 0;
   out_3074975571173191715[4] = -state[8];
   out_3074975571173191715[5] = state[7];
   out_3074975571173191715[6] = 0;
   out_3074975571173191715[7] = state[5];
   out_3074975571173191715[8] = -state[4];
   out_3074975571173191715[9] = 0;
   out_3074975571173191715[10] = 0;
   out_3074975571173191715[11] = 0;
   out_3074975571173191715[12] = 1;
   out_3074975571173191715[13] = 0;
   out_3074975571173191715[14] = 0;
   out_3074975571173191715[15] = 1;
   out_3074975571173191715[16] = 0;
   out_3074975571173191715[17] = 0;
   out_3074975571173191715[18] = -9.8100000000000005*cos(state[0])*cos(state[1]);
   out_3074975571173191715[19] = 9.8100000000000005*sin(state[0])*sin(state[1]);
   out_3074975571173191715[20] = 0;
   out_3074975571173191715[21] = state[8];
   out_3074975571173191715[22] = 0;
   out_3074975571173191715[23] = -state[6];
   out_3074975571173191715[24] = -state[5];
   out_3074975571173191715[25] = 0;
   out_3074975571173191715[26] = state[3];
   out_3074975571173191715[27] = 0;
   out_3074975571173191715[28] = 0;
   out_3074975571173191715[29] = 0;
   out_3074975571173191715[30] = 0;
   out_3074975571173191715[31] = 1;
   out_3074975571173191715[32] = 0;
   out_3074975571173191715[33] = 0;
   out_3074975571173191715[34] = 1;
   out_3074975571173191715[35] = 0;
   out_3074975571173191715[36] = 9.8100000000000005*sin(state[0])*cos(state[1]);
   out_3074975571173191715[37] = 9.8100000000000005*sin(state[1])*cos(state[0]);
   out_3074975571173191715[38] = 0;
   out_3074975571173191715[39] = -state[7];
   out_3074975571173191715[40] = state[6];
   out_3074975571173191715[41] = 0;
   out_3074975571173191715[42] = state[4];
   out_3074975571173191715[43] = -state[3];
   out_3074975571173191715[44] = 0;
   out_3074975571173191715[45] = 0;
   out_3074975571173191715[46] = 0;
   out_3074975571173191715[47] = 0;
   out_3074975571173191715[48] = 0;
   out_3074975571173191715[49] = 0;
   out_3074975571173191715[50] = 1;
   out_3074975571173191715[51] = 0;
   out_3074975571173191715[52] = 0;
   out_3074975571173191715[53] = 1;
}
void h_13(double *state, double *unused, double *out_1260307614382430510) {
   out_1260307614382430510[0] = state[3];
   out_1260307614382430510[1] = state[4];
   out_1260307614382430510[2] = state[5];
}
void H_13(double *state, double *unused, double *out_3750462618352616115) {
   out_3750462618352616115[0] = 0;
   out_3750462618352616115[1] = 0;
   out_3750462618352616115[2] = 0;
   out_3750462618352616115[3] = 1;
   out_3750462618352616115[4] = 0;
   out_3750462618352616115[5] = 0;
   out_3750462618352616115[6] = 0;
   out_3750462618352616115[7] = 0;
   out_3750462618352616115[8] = 0;
   out_3750462618352616115[9] = 0;
   out_3750462618352616115[10] = 0;
   out_3750462618352616115[11] = 0;
   out_3750462618352616115[12] = 0;
   out_3750462618352616115[13] = 0;
   out_3750462618352616115[14] = 0;
   out_3750462618352616115[15] = 0;
   out_3750462618352616115[16] = 0;
   out_3750462618352616115[17] = 0;
   out_3750462618352616115[18] = 0;
   out_3750462618352616115[19] = 0;
   out_3750462618352616115[20] = 0;
   out_3750462618352616115[21] = 0;
   out_3750462618352616115[22] = 1;
   out_3750462618352616115[23] = 0;
   out_3750462618352616115[24] = 0;
   out_3750462618352616115[25] = 0;
   out_3750462618352616115[26] = 0;
   out_3750462618352616115[27] = 0;
   out_3750462618352616115[28] = 0;
   out_3750462618352616115[29] = 0;
   out_3750462618352616115[30] = 0;
   out_3750462618352616115[31] = 0;
   out_3750462618352616115[32] = 0;
   out_3750462618352616115[33] = 0;
   out_3750462618352616115[34] = 0;
   out_3750462618352616115[35] = 0;
   out_3750462618352616115[36] = 0;
   out_3750462618352616115[37] = 0;
   out_3750462618352616115[38] = 0;
   out_3750462618352616115[39] = 0;
   out_3750462618352616115[40] = 0;
   out_3750462618352616115[41] = 1;
   out_3750462618352616115[42] = 0;
   out_3750462618352616115[43] = 0;
   out_3750462618352616115[44] = 0;
   out_3750462618352616115[45] = 0;
   out_3750462618352616115[46] = 0;
   out_3750462618352616115[47] = 0;
   out_3750462618352616115[48] = 0;
   out_3750462618352616115[49] = 0;
   out_3750462618352616115[50] = 0;
   out_3750462618352616115[51] = 0;
   out_3750462618352616115[52] = 0;
   out_3750462618352616115[53] = 0;
}
void h_14(double *state, double *unused, double *out_958506443577669168) {
   out_958506443577669168[0] = state[6];
   out_958506443577669168[1] = state[7];
   out_958506443577669168[2] = state[8];
}
void H_14(double *state, double *unused, double *out_103072266375399715) {
   out_103072266375399715[0] = 0;
   out_103072266375399715[1] = 0;
   out_103072266375399715[2] = 0;
   out_103072266375399715[3] = 0;
   out_103072266375399715[4] = 0;
   out_103072266375399715[5] = 0;
   out_103072266375399715[6] = 1;
   out_103072266375399715[7] = 0;
   out_103072266375399715[8] = 0;
   out_103072266375399715[9] = 0;
   out_103072266375399715[10] = 0;
   out_103072266375399715[11] = 0;
   out_103072266375399715[12] = 0;
   out_103072266375399715[13] = 0;
   out_103072266375399715[14] = 0;
   out_103072266375399715[15] = 0;
   out_103072266375399715[16] = 0;
   out_103072266375399715[17] = 0;
   out_103072266375399715[18] = 0;
   out_103072266375399715[19] = 0;
   out_103072266375399715[20] = 0;
   out_103072266375399715[21] = 0;
   out_103072266375399715[22] = 0;
   out_103072266375399715[23] = 0;
   out_103072266375399715[24] = 0;
   out_103072266375399715[25] = 1;
   out_103072266375399715[26] = 0;
   out_103072266375399715[27] = 0;
   out_103072266375399715[28] = 0;
   out_103072266375399715[29] = 0;
   out_103072266375399715[30] = 0;
   out_103072266375399715[31] = 0;
   out_103072266375399715[32] = 0;
   out_103072266375399715[33] = 0;
   out_103072266375399715[34] = 0;
   out_103072266375399715[35] = 0;
   out_103072266375399715[36] = 0;
   out_103072266375399715[37] = 0;
   out_103072266375399715[38] = 0;
   out_103072266375399715[39] = 0;
   out_103072266375399715[40] = 0;
   out_103072266375399715[41] = 0;
   out_103072266375399715[42] = 0;
   out_103072266375399715[43] = 0;
   out_103072266375399715[44] = 1;
   out_103072266375399715[45] = 0;
   out_103072266375399715[46] = 0;
   out_103072266375399715[47] = 0;
   out_103072266375399715[48] = 0;
   out_103072266375399715[49] = 0;
   out_103072266375399715[50] = 0;
   out_103072266375399715[51] = 0;
   out_103072266375399715[52] = 0;
   out_103072266375399715[53] = 0;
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
void pose_err_fun(double *nom_x, double *delta_x, double *out_5453172820625395345) {
  err_fun(nom_x, delta_x, out_5453172820625395345);
}
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_6190771475424776070) {
  inv_err_fun(nom_x, true_x, out_6190771475424776070);
}
void pose_H_mod_fun(double *state, double *out_8964193614631446960) {
  H_mod_fun(state, out_8964193614631446960);
}
void pose_f_fun(double *state, double dt, double *out_921221235965803892) {
  f_fun(state,  dt, out_921221235965803892);
}
void pose_F_fun(double *state, double dt, double *out_1703923808686855256) {
  F_fun(state,  dt, out_1703923808686855256);
}
void pose_h_4(double *state, double *unused, double *out_1002946219587072965) {
  h_4(state, unused, out_1002946219587072965);
}
void pose_H_4(double *state, double *unused, double *out_3860168589964084814) {
  H_4(state, unused, out_3860168589964084814);
}
void pose_h_10(double *state, double *unused, double *out_602936159498375931) {
  h_10(state, unused, out_602936159498375931);
}
void pose_H_10(double *state, double *unused, double *out_3074975571173191715) {
  H_10(state, unused, out_3074975571173191715);
}
void pose_h_13(double *state, double *unused, double *out_1260307614382430510) {
  h_13(state, unused, out_1260307614382430510);
}
void pose_H_13(double *state, double *unused, double *out_3750462618352616115) {
  H_13(state, unused, out_3750462618352616115);
}
void pose_h_14(double *state, double *unused, double *out_958506443577669168) {
  h_14(state, unused, out_958506443577669168);
}
void pose_H_14(double *state, double *unused, double *out_103072266375399715) {
  H_14(state, unused, out_103072266375399715);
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
